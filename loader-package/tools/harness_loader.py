#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import time
from pathlib import Path

BOUNDARY = Path(os.environ.get("HARNESS_LOADER_BOUNDARY", Path.cwd())).resolve()
PRESERVE_PREFIXES = ("evidence/runs", "records/mr", "archive/retro.md")
LOADER_VERSION = "0.1.0"
INSTALLED_SCHEMA = "installed-manifest-v1"
LEGACY_INSTALLED_SCHEMAS = {"real-loader-v1"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def inside_boundary(path: Path) -> bool:
    path = path.resolve()
    return path == BOUNDARY or BOUNDARY in path.parents


def block_if_outside(target: Path) -> None:
    if not inside_boundary(target):
        raise SystemExit(f"blocked: target outside allowed loader boundary: {target}")


def package_manifest(package: Path) -> dict:
    return read_json(package / "package-manifest.json")


def semver_tuple(version: str) -> tuple[int, int, int]:
    parts = version.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise SystemExit(f"blocked: unsupported loader compat version: {version}")
    return int(parts[0]), int(parts[1]), int(parts[2])


def loader_satisfies_min(min_loader: str | None) -> bool:
    if not min_loader:
        return True
    return semver_tuple(LOADER_VERSION) >= semver_tuple(min_loader)


def package_compat(pkg: dict) -> dict:
    compat = pkg.get("compat", {})
    if not isinstance(compat, dict):
        raise SystemExit("blocked: package compat must be an object")
    for key in ("breaking", "migration_required"):
        if key in compat and not isinstance(compat[key], bool):
            raise SystemExit(f"blocked: package compat {key} must be a boolean")
    min_loader = compat.get("min_loader")
    if min_loader is not None and not isinstance(min_loader, str):
        raise SystemExit("blocked: package compat min_loader must be a string")
    if not loader_satisfies_min(min_loader):
        raise SystemExit(f"blocked: loader {LOADER_VERSION} is older than required {min_loader}")
    return compat


def package_identity_allowed(pkg_package: str | None, state_package: str | None) -> bool:
    if not pkg_package or not state_package:
        return True
    return state_package == pkg_package


def validate_update_compat(state: dict, pkg: dict) -> dict:
    compat = package_compat(pkg)
    schema = state.get("schema_version")
    allowed_schemas = {INSTALLED_SCHEMA, *LEGACY_INSTALLED_SCHEMAS}
    if schema not in allowed_schemas:
        raise SystemExit(f"blocked: unsupported installed manifest schema: {schema}")
    if not package_identity_allowed(pkg.get("package"), state.get("package")):
        raise SystemExit(f"blocked: package identity mismatch: {state.get('package')} != {pkg.get('package')}")
    if compat.get("breaking") or compat.get("migration_required"):
        raise SystemExit(
            "blocked: package update requires migration; "
            f"breaking={compat.get('breaking', False)} "
            f"migration_required={compat.get('migration_required', False)}"
        )
    return compat


def safe_package_item(target: Path, package: Path, item: dict) -> tuple[str, Path, Path, str]:
    rel = item.get("path", "")
    rel_path = Path(rel)
    if not rel or rel_path.is_absolute() or "~" in rel_path.parts or ".." in rel_path.parts:
        raise SystemExit(f"blocked: unsafe package path: {rel}")
    files_root = (package / "files").resolve()
    source = (files_root / rel).resolve()
    if source != files_root and files_root not in source.parents:
        raise SystemExit(f"blocked: package source outside files root: {rel}")
    dest = (target / rel).resolve()
    if dest != target and target not in dest.parents:
        raise SystemExit(f"blocked: destination outside target: {rel}")
    if not source.exists() or not source.is_file():
        raise SystemExit(f"blocked: missing package source: {rel}")
    expected = item.get("sha256")
    actual = sha(source)
    if not expected or actual != expected:
        raise SystemExit(f"blocked: package source hash mismatch: {rel}")
    return rel, source, dest, expected


def manifest_path(target: Path) -> Path:
    return target / ".harness" / "manifest.json"


def manifest_hash_path(target: Path) -> Path:
    return target / ".harness" / "manifest.sha256"


def manifest_hash(data: dict) -> str:
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def save_manifest(target: Path, data: dict) -> None:
    path = manifest_path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json(path, data)
    manifest_hash_path(target).write_text(manifest_hash(data) + "\n", encoding="utf-8")


def load_manifest(target: Path) -> dict:
    path = manifest_path(target)
    hash_path = manifest_hash_path(target)
    if not path.exists():
        raise SystemExit("blocked: missing .harness/manifest.json")
    if not hash_path.exists():
        raise SystemExit("blocked: missing .harness/manifest.sha256")
    data = read_json(path)
    expected = hash_path.read_text(encoding="utf-8").strip()
    actual = manifest_hash(data)
    if expected != actual:
        raise SystemExit("blocked: manifest hash mismatch; possible tampering")
    return data


def current_state_or_new(target: Path) -> dict:
    manifest_exists = manifest_path(target).exists()
    hash_exists = manifest_hash_path(target).exists()
    if manifest_exists or hash_exists:
        if not manifest_exists:
            raise SystemExit("blocked: missing .harness/manifest.json")
        if not hash_exists:
            raise SystemExit("blocked: missing .harness/manifest.sha256")
        return load_manifest(target)
    return {
        "schema_version": INSTALLED_SCHEMA,
        "loader": "PathRelay",
        "package_version": None,
        "managed_files": {},
        "unresolved_conflicts": {},
        "generated_files": [],
    }


def scan(target: Path, manifest: dict) -> dict:
    existing = []
    probe_paths = [
        "README.md",
        "AGENTS.md",
        "scripts/verify.sh",
        "pyproject.toml",
        "package.json",
        "src",
        "docs",
        "openspec",
        ".trellis",
        "HARNESS_INDEX.md",
        "PROJECT_STATE.md",
    ]
    for rel in probe_paths:
        path = target / rel
        if path.is_file():
            existing.append({"path": rel, "kind": "file", "sha256": sha(path)})
        elif path.is_dir():
            existing.append({"path": rel, "kind": "directory"})
    return {
        "target": str(target),
        "existing": existing,
        "managed_count": len(manifest.get("managed_files", {})),
        "unresolved_conflict_count": len(manifest.get("unresolved_conflicts", {})),
    }


def conflict_path(target: Path, rel: str, kind: str) -> Path:
    safe = rel.replace("/", "__")
    return target / ".harness-conflicts" / kind / f"{safe}.incoming"


def add_conflict(target: Path, state: dict, rel: str, existing_sha: str, incoming_sha: str, source: Path, kind: str, blocking: bool = True) -> bool:
    conflicts = state.setdefault("unresolved_conflicts" if blocking else "preserved_install_conflicts", {})
    old = conflicts.get(rel)
    incoming = conflict_path(target, rel, kind)
    if old and old.get("existing_sha") == existing_sha and old.get("incoming_sha") == incoming_sha and incoming.exists():
        return False
    incoming.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, incoming)
    conflicts[rel] = {
        "kind": kind,
        "status": "unresolved" if blocking else "preserved-non-blocking",
        "blocking": blocking,
        "existing_sha": existing_sha,
        "incoming_sha": incoming_sha,
        "incoming_path": str(incoming.relative_to(target)),
        "created_at": int(time.time()),
    }
    return True


def install(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    package = Path(args.package).resolve()
    block_if_outside(target)
    pkg = package_manifest(package)
    package_compat(pkg)
    state = current_state_or_new(target)
    pkg_package = pkg.get("package")
    if pkg_package:
        existing_pkg = state.get("package")
        if existing_pkg and not package_identity_allowed(pkg_package, existing_pkg):
            raise SystemExit(f"blocked: package identity mismatch: {existing_pkg} != {pkg_package}")
        state["package"] = pkg_package
    pre_scan = scan(target, state)
    changed = False
    report = {
        "operation": "install",
        "package_version": pkg["version"],
        "target": str(target),
        "installed": [],
        "skipped": [],
        "conflicts": [],
        "pre_install_scan": pre_scan,
    }
    for item in pkg["files"]:
        rel, source, dest, incoming_sha = safe_package_item(target, package, item)
        managed = state["managed_files"].get(rel)
        if dest.exists():
            dest_sha = sha(dest)
            if managed and dest_sha == managed["sha256"]:
                if dest_sha == incoming_sha:
                    report["skipped"].append({"path": rel, "reason": "already managed"})
                    continue
                dest.write_bytes(source.read_bytes())
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["installed"].append({"path": rel, "action": "updated-managed"})
                changed = True
                continue
            if dest_sha == incoming_sha:
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["skipped"].append({"path": rel, "reason": "same-content-now-managed"})
                changed = True
                continue
            conflict_changed = add_conflict(target, state, rel, dest_sha, incoming_sha, source, "install", blocking=False)
            report["conflicts"].append({"path": rel, "existing_sha": dest_sha, "incoming_sha": incoming_sha})
            changed = changed or conflict_changed
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
        report["installed"].append({"path": rel, "action": "created"})
        changed = True
    state["package_version"] = pkg["version"]
    if changed or not manifest_path(target).exists():
        save_manifest(target, state)
        report_path = target / "records" / "loader" / "install-report.json"
        scan_path = target / "records" / "loader" / "pre-install-scan.json"
        write_json(scan_path, pre_scan)
        write_json(report_path, report)
        for generated in [str(scan_path.relative_to(target)), str(report_path.relative_to(target))]:
            if generated not in state["generated_files"]:
                state["generated_files"].append(generated)
        save_manifest(target, state)
    print(json.dumps(report, ensure_ascii=False))
    return 0


def sync(args: argparse.Namespace, operation: str = "sync", state: dict | None = None, pkg: dict | None = None) -> int:
    target = Path(args.target).resolve()
    package = Path(args.package).resolve()
    block_if_outside(target)
    state = state or load_manifest(target)
    pkg = pkg or package_manifest(package)
    compat = package_compat(pkg)
    pkg_package = pkg.get("package")
    state_package = state.get("package")
    if not package_identity_allowed(pkg_package, state_package):
        raise SystemExit(f"blocked: package identity mismatch: {state_package} != {pkg_package}")
    if pkg_package:
        state["package"] = pkg_package
    report = {"operation": operation, "from": state.get("package_version"), "to": pkg["version"], "target": str(target), "updated": [], "created": [], "conflicts": [], "skipped": []}
    changed = False
    for item in pkg["files"]:
        rel, source, dest, incoming_sha = safe_package_item(target, package, item)
        managed = state["managed_files"].get(rel)
        if managed:
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["created"].append({"path": rel, "reason": "managed-missing-restored"})
                changed = True
                continue
            dest_sha = sha(dest)
            if dest_sha == incoming_sha:
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["skipped"].append({"path": rel, "reason": "already-current"})
                continue
            if dest_sha == managed["sha256"]:
                dest.write_bytes(source.read_bytes())
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["updated"].append({"path": rel})
                changed = True
                continue
            conflict_changed = add_conflict(target, state, rel, dest_sha, incoming_sha, source, "sync")
            report["conflicts"].append({"path": rel, "existing_sha": dest_sha, "incoming_sha": incoming_sha})
            changed = changed or conflict_changed
            continue
        if dest.exists():
            dest_sha = sha(dest)
            if dest_sha == incoming_sha:
                state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
                report["skipped"].append({"path": rel, "reason": "same-content-now-managed"})
                changed = True
                continue
            preserved = rel in state.get("preserved_install_conflicts", {})
            conflict_changed = add_conflict(target, state, rel, dest_sha, incoming_sha, source, "sync", blocking=not preserved)
            report["conflicts"].append({"path": rel, "existing_sha": dest_sha, "incoming_sha": incoming_sha, "blocking": not preserved})
            changed = changed or conflict_changed
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        state["managed_files"][rel] = {"sha256": incoming_sha, "preserve_on_uninstall": item.get("preserve_on_uninstall", False)}
        report["created"].append({"path": rel})
        changed = True
    state["package_version"] = pkg["version"]
    if changed:
        save_manifest(target, state)
        report_path = target / "records" / "loader" / f"{operation}-report.json"
        drift_path = target / "evidence" / "drift-report.json"
        write_json(report_path, report)
        write_json(drift_path, {"status": "conflict" if report["conflicts"] else "clean", "conflicts": report["conflicts"], "updated": report["updated"], "created": report["created"]})
        for generated in [str(report_path.relative_to(target)), str(drift_path.relative_to(target))]:
            if generated not in state["generated_files"]:
                state["generated_files"].append(generated)
        save_manifest(target, state)
    print(json.dumps(report, ensure_ascii=False))
    return 0


def update(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    package = Path(args.package).resolve()
    block_if_outside(target)
    state = load_manifest(target)
    pkg = package_manifest(package)
    validate_update_compat(state, pkg)
    return sync(args, operation="update", state=state, pkg=pkg)


def resolve(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    block_if_outside(target)
    state = load_manifest(target)
    resolved = []
    conflicts = state.get("unresolved_conflicts", {})
    for rel, conflict in list(conflicts.items()):
        if args.path and rel != args.path:
            continue
        incoming_rel = Path(conflict["incoming_path"])
        if incoming_rel.is_absolute() or ".." in incoming_rel.parts:
            raise SystemExit(f"blocked: unsafe conflict incoming path: {conflict['incoming_path']}")
        incoming = (target / incoming_rel).resolve()
        if incoming != target and target not in incoming.parents:
            raise SystemExit(f"blocked: conflict incoming path outside target: {conflict['incoming_path']}")
        if args.strategy == "incoming":
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(incoming, dest)
            state["managed_files"][rel] = {"sha256": sha(dest), "preserve_on_uninstall": False}
        elif args.strategy == "keep-local":
            if (target / rel).exists():
                state["managed_files"][rel] = {"sha256": sha(target / rel), "preserve_on_uninstall": False}
        conflicts.pop(rel)
        resolved.append(rel)
    save_manifest(target, state)
    report = {"operation": "resolve", "strategy": args.strategy, "resolved": resolved}
    write_json(target / "records" / "loader" / "conflict-resolution-report.json", report)
    print(json.dumps(report, ensure_ascii=False))
    return 0


def uninstall(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    block_if_outside(target)
    state = load_manifest(target)
    archive = target / ".harness-archive" / f"uninstall-{int(time.time())}"
    deleted = []
    preserved = []
    modified_archived = []
    skipped = []
    for rel, meta in sorted(state.get("managed_files", {}).items(), reverse=True):
        path = target / rel
        if not path.exists():
            skipped.append({"path": rel, "reason": "missing"})
            continue
        current_sha = sha(path)
        if current_sha != meta["sha256"]:
            dst = archive / "modified-managed" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(dst))
            modified_archived.append({"path": rel, "archive": str(dst.relative_to(target))})
            continue
        if meta.get("preserve_on_uninstall") or any(rel == p or rel.startswith(p.rstrip("/") + "/") for p in PRESERVE_PREFIXES):
            dst = archive / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(dst))
            preserved.append({"path": rel, "archive": str(dst.relative_to(target))})
        else:
            path.unlink()
            deleted.append(rel)
    report = {"operation": "uninstall", "deleted": deleted, "preserved": preserved, "modified_archived": modified_archived, "skipped": skipped}
    write_json(archive / "uninstall-report.json", report)
    if (target / ".harness").exists():
        shutil.rmtree(target / ".harness")
    print(json.dumps(report, ensure_ascii=False))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ["install", "sync", "update"]:
        p = sub.add_parser(name)
        p.add_argument("--target", required=True)
        p.add_argument("--package", required=True)
        p.add_argument("--boundary")
    p = sub.add_parser("resolve")
    p.add_argument("--target", required=True)
    p.add_argument("--strategy", choices=["incoming", "keep-local"], default="incoming")
    p.add_argument("--path")
    p.add_argument("--boundary")
    p = sub.add_parser("uninstall")
    p.add_argument("--target", required=True)
    p.add_argument("--boundary")
    args = parser.parse_args()
    if getattr(args, "boundary", None):
        global BOUNDARY
        BOUNDARY = Path(args.boundary).resolve()
    if args.cmd == "install":
        raise SystemExit(install(args))
    if args.cmd == "sync":
        raise SystemExit(sync(args))
    if args.cmd == "update":
        raise SystemExit(update(args))
    if args.cmd == "resolve":
        raise SystemExit(resolve(args))
    if args.cmd == "uninstall":
        raise SystemExit(uninstall(args))


if __name__ == "__main__":
    main()
