#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = [
    "HARNESS_INDEX.md",
    "PROJECT_STATE.md",
    "INSTALL.md",
    "openspec/changes/harness-bootstrap/proposal.md",
    ".trellis/tasks/harness-bootstrap/task.json",
    "subagents/manifest.md",
    "records/latest.md",
    "gates/LG-gates.md",
    "skill/SKILL.md",
]


def manifest_hash(data: dict) -> str:
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def fail(reason: str) -> None:
    print(json.dumps({"status": "fail", "reason": reason}, ensure_ascii=False))
    raise SystemExit(2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-write", action="store_true")
    parser.add_argument("--output")
    args = parser.parse_args()

    missing = [rel for rel in ENTRY if not (ROOT / rel).exists()]
    if missing:
        fail("missing entry files: " + ", ".join(missing))

    manifest_path = ROOT / ".harness" / "manifest.json"
    manifest_hash_path = ROOT / ".harness" / "manifest.sha256"
    if not manifest_path.exists() or not manifest_hash_path.exists():
        fail("missing harness manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = manifest_hash_path.read_text(encoding="utf-8").strip()
    actual = manifest_hash(manifest)
    if expected != actual:
        fail("manifest hash mismatch")
    if manifest.get("unresolved_conflicts"):
        fail("unresolved conflicts: " + ", ".join(manifest["unresolved_conflicts"].keys()))

    total_bytes = sum((ROOT / rel).stat().st_size for rel in ENTRY)
    tokens = total_bytes // 4
    if tokens > 40000:
        fail(f"entry package too large: {tokens}")

    skill = (ROOT / "skill" / "SKILL.md").read_text(encoding="utf-8")
    if "HARNESS_INDEX.md" not in skill or "PROJECT_STATE.md" not in skill:
        fail("skill does not point to repo-local entry package")
    if "SECOND_SOURCE_OF_TRUTH" in skill or "唯一规格正本正文" in skill:
        fail("skill attempts to become second source of truth")

    if manifest.get("package_version") == "v2" and not (ROOT / "gates" / "approval-policy.json").exists():
        fail("v2 gate logic missing approval-policy.json")

    trace = {
        "request": "verify installed AI Delivery Harness",
        "intent": "harness_runtime_verify",
        "validation": "pass",
        "archive_id": "archive/retro.md",
        "manifest_version": manifest.get("package_version"),
        "entry_tokens": tokens,
        "verify_command": "./scripts/verify.sh",
        "trace": ["entry-budget", "manifest", "conflicts", "skill-boundary", "gate-policy"],
    }
    if args.output:
        out = Path(args.output)
    else:
        out = ROOT / "evidence" / "runs" / f"{int(time.time())}-harness-verify.json"
    if not args.no_write:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    trace_path = str(out.relative_to(ROOT)) if out.is_relative_to(ROOT) else str(out)
    print(json.dumps({"status": "pass", "entry_tokens": tokens, "trace": trace_path, "written": not args.no_write}, ensure_ascii=False))


if __name__ == "__main__":
    main()
