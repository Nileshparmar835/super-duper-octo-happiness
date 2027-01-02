#!/usr/bin/env python3
"""RULEBOOK 52 gate: every on-screen element needs recorded research before it is rendered."""
import json, re, sys
from pathlib import Path

LEGACY = {'coaster', 'empty-box'}  # made before the rule
EFFECTS = ('smoke', 'snow', 'rain', 'dust', 'fog', 'fire', 'flame', 'water', 'cloud', 'steam', 'spark')
# geometry and animation plumbing, not things a viewer can recognise
PLUMBING = {'cyl', 'cone', 'torus', 'C', 'N', 'R', 'A', 'grp', 'slide', 'spin', 'ib', 'sky', 'tex', 'cm', 'walk', 'burst'}

def check(project, final=False):
    project = Path(project)
    if project.name in LEGACY:
        return
    scene = project / 'technical.js'
    if not scene.exists():
        raise SystemExit(f'RULEBOOK 52: {scene} is missing.')
    code = scene.read_text(encoding='utf-8')
    declared = re.search(r'export const ELEMENTS\s*=\s*\[(.*?)\]', code, re.S)
    if not declared:
        raise SystemExit("RULEBOOK 52: add `export const ELEMENTS = [...]` to technical.js.")
    needed = set(re.findall(r"""['"]([\w -]+)['"]""", declared.group(1)))
    # named builder helpers and effects in the plan must be researched even if not declared
    needed |= {n for n in re.findall(r'const (\w+)\s*=\s*\([^()]*\)\s*=>', code) if n not in PLUMBING}
    plan = project / 'episode.json'
    if plan.exists():
        words = json.dumps(json.loads(plan.read_text(encoding='utf-8')).get('locations', {})).lower()
        needed |= {w for w in EFFECTS if re.search(rf'\b{w}s?\b', words)}
    record = project / 'references.json'
    found = json.loads(record.read_text(encoding='utf-8')).get('elements', {}) if record.exists() else {}
    errors = []
    for name in sorted(needed):
        e = found.get(name)
        if not e:
            errors.append(f'{name}: no research entry'); continue
        urls = {u for u in e.get('sources', []) if re.match(r'https?://[^/\s…]+\.', u)}
        if len(urls) < 2: errors.append(f'{name}: needs 2 different source URLs')
        if len([f for f in e.get('looks', []) if len(f.strip()) > 8]) < 3: errors.append(f'{name}: needs 3 facts on how it looks')
        if len(e.get('build_3d', '').strip()) < 20: errors.append(f'{name}: describe the 3D build')
        if final and e.get('compared') is not True: errors.append(f'{name}: not compared side by side')
    if errors:
        raise SystemExit('RULEBOOK 52 blocked:\n  ' + '\n  '.join(errors))

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    check(root / 'projects' / sys.argv[1], '--final' in sys.argv)
    print('RULEBOOK 52: research record complete')
