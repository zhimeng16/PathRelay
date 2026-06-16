#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
test -f README.md
test -f INSTALL.md
test -f UPGRADE.md
test -f UNINSTALL.md
test -f loader-package/tools/harness_loader.py
test -f loader-package/packages/current/package-manifest.json
test -f tests/fixtures/legacy-package/package-manifest.json
test -f schemas/package-manifest.schema.json
test -f schemas/installed-manifest.schema.json
test -f skill/SKILL.md
test -f LICENSE
test -f SECURITY.md
test -f CONTRIBUTING.md
test -f DISCLAIMER.md
test -f loader-package/packages/current/files/AI_AGENT_GUIDE.md
test -f loader-package/packages/current/files/AGENTS.md
test -f loader-package/packages/current/files/CLAUDE.md

python3 - <<'PY'
from pathlib import Path
source = Path('loader-package/tools/harness_loader.py')
compile(source.read_text(encoding='utf-8'), str(source), 'exec')
print('loader-syntax-check: pass')
PY

# package manifest checks: current = governance manifest; legacy = old-format hash check
python3 - <<'PY'
import hashlib, json, re
from pathlib import Path
root = Path('.')
ROLES = {'entry','state','spec','gate','subagent','script','record','template'}
VERSION_RE = re.compile(r'^([0-9]{4}\.[0-9]{2}\.[0-9]{2}\.[0-9]+|[0-9]+\.[0-9]+\.[0-9]+|v[0-9]+)$')

def check_hashes(pkg_dir, manifest):
    for item in manifest['files']:
        rel = item['path']
        path = pkg_dir / 'files' / rel
        if not path.exists():
            raise SystemExit(f'missing package file: {pkg_dir}:{rel}')
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise SystemExit(f'hash mismatch: {pkg_dir}:{rel}')

cur = root / 'loader-package' / 'packages' / 'current'
m = json.loads((cur / 'package-manifest.json').read_text(encoding='utf-8'))
if m.get('manifest_version') != 1:
    raise SystemExit('current manifest_version must be 1')
if not m.get('package'):
    raise SystemExit('current manifest missing package identity')
if m['package'] != 'PathRelay':
    raise SystemExit(f'bad current package identity: {m["package"]}')
if not VERSION_RE.match(m['version']):
    raise SystemExit(f'bad current version: {m["version"]}')
if m['version'] != '0.1.0':
    raise SystemExit(f'current version must be 0.1.0: {m["version"]}')
compat = m.get('compat')
if not isinstance(compat, dict):
    raise SystemExit('current manifest missing compat object')
expected_compat = {'breaking': False, 'migration_required': False, 'min_loader': '0.1.0'}
if compat != expected_compat:
    raise SystemExit(f'current manifest compat mismatch: {compat!r}')
byp = {f['path']: f for f in m['files']}
for f in m['files']:
    if f.get('role') not in ROLES:
        raise SystemExit(f'bad role: {f["path"]}:{f.get("role")}')
for e in m.get('entry_points', []):
    if e not in byp or byp[e].get('role') != 'entry':
        raise SystemExit(f'entry_point not a managed entry-role file: {e}')
    if not (cur / 'files' / e).exists():
        raise SystemExit(f'entry_point file missing: {e}')
check_hashes(cur, m)
print('current-governance-manifest-check: pass')

leg = root / 'tests' / 'fixtures' / 'legacy-package'
lm = json.loads((leg / 'package-manifest.json').read_text(encoding='utf-8'))
check_hashes(leg, lm)
print('legacy-manifest-check: pass')
PY

# entry structure: three entries exist, AGENTS/CLAUDE reference the canon trio,
# common-rule body stays only in the guide, CLAUDE does not index AGENTS
python3 - <<'PY'
from pathlib import Path
files = Path('loader-package/packages/current/files')
for name in ['AI_AGENT_GUIDE.md','AGENTS.md','CLAUDE.md']:
    if not (files / name).exists():
        raise SystemExit(f'missing entry file: {name}')
agents = (files/'AGENTS.md').read_text(encoding='utf-8')
claude = (files/'CLAUDE.md').read_text(encoding='utf-8')
guide = (files/'AI_AGENT_GUIDE.md').read_text(encoding='utf-8')
for ref in ['AI_AGENT_GUIDE.md','HARNESS_INDEX.md','PROJECT_STATE.md']:
    if ref not in agents:
        raise SystemExit(f'AGENTS.md missing ref {ref}')
    if ref not in claude:
        raise SystemExit(f'CLAUDE.md missing ref {ref}')
if 'HARNESS-COMMON-CANON' not in guide:
    raise SystemExit('AI_AGENT_GUIDE.md missing common-canon sentinel')
if 'HARNESS-COMMON-CANON' in agents:
    raise SystemExit('AGENTS.md must not carry common-canon body')
if 'HARNESS-COMMON-CANON' in claude:
    raise SystemExit('CLAUDE.md must not carry common-canon body')
if 'AGENTS.md' in claude:
    raise SystemExit('CLAUDE.md must not index AGENTS.md')
print('entry-structure-check: pass')
PY

# install instructions must point to packages/current and never to v1/v2/archive
python3 - <<'PY'
from pathlib import Path
docs = ['README.md','INSTALL.md','UPGRADE.md','skill/SKILL.md']
joined = '\n'.join(Path(d).read_text(encoding='utf-8') for d in docs)
if 'packages/current' not in joined:
    raise SystemExit('install docs do not reference packages/current')
for bad in ['packages/v1','packages/v2','packages/archive']:
    if bad in joined:
        raise SystemExit(f'install docs still reference {bad}')
print('install-pointer-check: pass')
PY

./tests/run_smoke.sh
echo "formal-loader-verify: pass"
