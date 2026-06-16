#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LEGACY="$ROOT/tests/fixtures/legacy-package"
CURRENT="$ROOT/loader-package/packages/current"
LOADER="$ROOT/loader-package/tools/harness_loader.py"
TMP="$(mktemp -d /tmp/pathrelay-smoke.XXXXXX)"
PROJECT="$TMP/existing-project"
mkdir -p "$PROJECT/scripts" "$PROJECT/src/sample_app" "$PROJECT/docs" "$PROJECT/openspec"
cat > "$PROJECT/README.md" <<'EOF'
# Existing Sample App
EOF
cat > "$PROJECT/AGENTS.md" <<'EOF'
# Existing agent instructions
EOF
cat > "$PROJECT/scripts/verify.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
python3 -m py_compile src/sample_app/app.py
echo "business-verify: pass"
EOF
chmod +x "$PROJECT/scripts/verify.sh"
cat > "$PROJECT/src/sample_app/app.py" <<'EOF'
def existing_smoke():
    return "ok"
EOF
cat > "$PROJECT/docs/harness.md" <<'EOF'
# Existing docs placeholder
EOF
cat > "$PROJECT/openspec/README.md" <<'EOF'
# Existing OpenSpec placeholder
EOF
(
  cd "$PROJECT"
  git init -q -b main
  git config user.email harness-smoke@example.local
  git config user.name "Harness Smoke"
  git add .
  git commit -q -m "baseline existing project"
)

# install legacy (old format) -> legacy business verify
python3 "$LOADER" install --boundary "$TMP" --target "$PROJECT" --package "$LEGACY" > "$TMP/install-legacy.json"
python3 "$PROJECT/scripts/harness_verify.py" > "$TMP/verify-legacy.json"
# repeated install idempotent
python3 "$LOADER" install --boundary "$TMP" --target "$PROJECT" --package "$LEGACY" > "$TMP/install-legacy-repeat.json"

# --- git rollback assertion (independent project; git reset/clean ONLY inside $RB) ---
RB="$TMP/rollback-project"
mkdir -p "$RB/scripts" "$RB/src/sample_app"
cat > "$RB/scripts/verify.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
python3 -m py_compile src/sample_app/app.py
echo "business-verify: pass"
EOF
chmod +x "$RB/scripts/verify.sh"
cat > "$RB/src/sample_app/app.py" <<'EOF'
def existing_smoke():
    return "ok"
EOF
(
  cd "$RB"
  git init -q -b main
  git config user.email harness-smoke@example.local
  git config user.name "Harness Smoke"
  git add .
  git commit -q -m "baseline before harness install"
)
BASE="$(cd "$RB" && git rev-parse HEAD)"
python3 "$LOADER" install --boundary "$TMP" --target "$RB" --package "$CURRENT" > "$TMP/install-rollback.json"
test -d "$RB/.harness" || { echo "expected .harness after install" >&2; exit 2; }
(
  cd "$RB"
  git reset --hard "$BASE" -q
  git clean -fd -q
)
if [ -d "$RB/.harness" ]; then echo "expected .harness gone after git rollback" >&2; exit 2; fi
( cd "$RB" && ./scripts/verify.sh > "$TMP/verify-after-rollback.json" )

# --- legacy -> current sync with user-edit conflict ---
python3 - <<PY
from pathlib import Path
p = Path('$PROJECT/PROJECT_STATE.md')
p.write_text(p.read_text(encoding='utf-8') + '\nUser local edit before sync.\n', encoding='utf-8')
PY
python3 "$LOADER" sync --boundary "$TMP" --target "$PROJECT" --package "$CURRENT" > "$TMP/sync-current.json"
if python3 "$PROJECT/scripts/harness_verify.py" > "$TMP/verify-conflict.json" 2>&1; then
  echo "expected conflict verification failure" >&2
  exit 2
fi
python3 "$LOADER" resolve --boundary "$TMP" --target "$PROJECT" --strategy incoming --path PROJECT_STATE.md > "$TMP/resolve-project-state.json"
python3 "$PROJECT/scripts/harness_verify.py" > "$TMP/verify-current.json"

# --- update compat gate: non-breaking success, breaking package blocked ---
UPDATE_PROJECT="$TMP/update-project"
mkdir -p "$UPDATE_PROJECT/src"
cat > "$UPDATE_PROJECT/src/app.py" <<'EOF'
def smoke():
    return "ok"
EOF
python3 "$LOADER" install --boundary "$TMP" --target "$UPDATE_PROJECT" --package "$LEGACY" > "$TMP/install-update-project.json"
python3 "$LOADER" update --boundary "$TMP" --target "$UPDATE_PROJECT" --package "$CURRENT" > "$TMP/update-compatible.json"
grep -q '"operation": "update"' "$TMP/update-compatible.json" || { echo "expected update operation report" >&2; exit 2; }
python3 "$UPDATE_PROJECT/scripts/harness_verify.py" > "$TMP/verify-update-compatible.json"
BREAKING="$TMP/breaking-package"
cp -R "$CURRENT" "$BREAKING"
python3 - <<PY
import json
from pathlib import Path
p = Path('$BREAKING/package-manifest.json')
m = json.loads(p.read_text(encoding='utf-8'))
m['compat']['breaking'] = True
p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
PY
if python3 "$LOADER" update --boundary "$TMP" --target "$UPDATE_PROJECT" --package "$BREAKING" > "$TMP/update-breaking.json" 2>&1; then
  echo "expected breaking compat block" >&2
  exit 2
fi
grep -q "requires migration" "$TMP/update-breaking.json" || { echo "expected migration hint for breaking update" >&2; exit 2; }

# --- entry-structure assertion on a clean project (no pre-existing entry files) ---
ES="$TMP/entry-structure-project"
mkdir -p "$ES/src"
cat > "$ES/src/app.py" <<'EOF'
def smoke():
    return "ok"
EOF
python3 "$LOADER" install --boundary "$TMP" --target "$ES" --package "$CURRENT" > "$TMP/install-entry-structure.json"
for f in AI_AGENT_GUIDE.md AGENTS.md CLAUDE.md HARNESS_INDEX.md PROJECT_STATE.md; do
  test -f "$ES/$f" || { echo "missing entry file after install: $f" >&2; exit 2; }
done
for ref in AI_AGENT_GUIDE.md HARNESS_INDEX.md PROJECT_STATE.md; do
  grep -q "$ref" "$ES/AGENTS.md" || { echo "AGENTS.md missing ref $ref" >&2; exit 2; }
  grep -q "$ref" "$ES/CLAUDE.md" || { echo "CLAUDE.md missing ref $ref" >&2; exit 2; }
done
if grep -q "HARNESS-COMMON-CANON" "$ES/AGENTS.md"; then echo "AGENTS.md must not carry common-canon body" >&2; exit 2; fi
if grep -q "HARNESS-COMMON-CANON" "$ES/CLAUDE.md"; then echo "CLAUDE.md must not carry common-canon body" >&2; exit 2; fi
if grep -q "AGENTS.md" "$ES/CLAUDE.md"; then echo "CLAUDE.md must not index AGENTS.md" >&2; exit 2; fi

# --- manifest tamper block ---
echo 'tamper' >> "$PROJECT/.harness/manifest.json"
if python3 "$LOADER" sync --boundary "$TMP" --target "$PROJECT" --package "$CURRENT" > "$TMP/tamper.json" 2>&1; then
  echo "expected manifest tamper block" >&2
  exit 2
fi

# --- missing manifest hash block (fresh negative project) ---
NEG="$TMP/negative-project"
mkdir -p "$NEG/scripts" "$NEG/src/sample_app"
cat > "$NEG/scripts/verify.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
echo "business-verify: pass"
EOF
chmod +x "$NEG/scripts/verify.sh"
cat > "$NEG/src/sample_app/app.py" <<'EOF'
def existing_smoke():
    return "ok"
EOF
python3 "$LOADER" install --boundary "$TMP" --target "$NEG" --package "$LEGACY" > "$TMP/negative-install.json"
rm -f "$NEG/.harness/manifest.sha256"
if python3 "$LOADER" sync --boundary "$TMP" --target "$NEG" --package "$CURRENT" > "$TMP/missing-hash.json" 2>&1; then
  echo "expected missing manifest hash block" >&2
  exit 2
fi

# --- package identity mismatch block ---
MIS="$TMP/identity-project"
mkdir -p "$MIS/src"
cat > "$MIS/src/app.py" <<'EOF'
def smoke():
    return "ok"
EOF
python3 "$LOADER" install --boundary "$TMP" --target "$MIS" --package "$CURRENT" > "$TMP/identity-install.json"
FAKE="$TMP/fake-package"
cp -R "$CURRENT" "$FAKE"
python3 - <<PY
import json
from pathlib import Path
p = Path('$FAKE/package-manifest.json')
m = json.loads(p.read_text(encoding='utf-8'))
m['package'] = 'some-other-package'
p.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
PY
if python3 "$LOADER" sync --boundary "$TMP" --target "$MIS" --package "$FAKE" > "$TMP/identity-mismatch.json" 2>&1; then
  echo "expected package identity mismatch block" >&2
  exit 2
fi

# --- outside boundary block ---
if python3 "$LOADER" install --boundary "$TMP" --target "/tmp/outside-loader-target" --package "$CURRENT" > "$TMP/outside-target.json" 2>&1; then
  echo "expected outside boundary block" >&2
  exit 2
fi

# --- bad path / bad hash package blocks ---
BADPKG_TARGET="$TMP/bad-package-project"
mkdir -p "$BADPKG_TARGET"
if python3 "$LOADER" install --boundary "$TMP" --target "$BADPKG_TARGET" --package "$ROOT/tests/fixtures/negative/bad-path" > "$TMP/bad-path.json" 2>&1; then
  echo "expected bad path block" >&2
  exit 2
fi
BADHASH_TARGET="$TMP/bad-hash-project"
mkdir -p "$BADHASH_TARGET"
if python3 "$LOADER" install --boundary "$TMP" --target "$BADHASH_TARGET" --package "$ROOT/tests/fixtures/negative/bad-hash" > "$TMP/bad-hash.json" 2>&1; then
  echo "expected bad hash block" >&2
  exit 2
fi

# --- uninstall keeps business verify ---
PROJECT2="$TMP/uninstall-project"
mkdir -p "$PROJECT2/scripts" "$PROJECT2/src/sample_app"
cat > "$PROJECT2/scripts/verify.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
python3 -m py_compile src/sample_app/app.py
echo "business-verify: pass"
EOF
chmod +x "$PROJECT2/scripts/verify.sh"
cat > "$PROJECT2/src/sample_app/app.py" <<'EOF'
def existing_smoke():
    return "ok"
EOF
python3 "$LOADER" install --boundary "$TMP" --target "$PROJECT2" --package "$LEGACY" > "$TMP/install-uninstall-project.json"
python3 "$LOADER" sync --boundary "$TMP" --target "$PROJECT2" --package "$CURRENT" > "$TMP/sync-uninstall-project.json"
python3 "$LOADER" uninstall --boundary "$TMP" --target "$PROJECT2" > "$TMP/uninstall.json"
(
  cd "$PROJECT2"
  ./scripts/verify.sh > "$TMP/business-verify-after-uninstall.json"
)

python3 - <<PY
import json
from pathlib import Path
summary = {
  'status': 'pass',
  'tmp': '$TMP',
  'checks': [
    'install-legacy', 'verify-legacy', 'repeat-install', 'git-rollback',
    'legacy-to-current', 'sync-conflict', 'resolve', 'verify-current',
    'update-compatible', 'update-breaking-block',
    'entry-structure', 'tamper-block', 'missing-hash-block', 'identity-mismatch-block',
    'outside-boundary-block', 'bad-path-block', 'bad-hash-block',
    'uninstall-business-verify'
  ]
}
out = Path('$ROOT/records/verification/smoke-latest.json')
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False))
PY
