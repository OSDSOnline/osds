"""Add OSDS runtime files to a fresh Linux BuildCookRun archive."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from scans import ROOT, scans


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / source, destination)


def stage(package):
    game = package / 'OSDS'
    if not (package / 'OSDS.sh').is_file() or not (game / 'Binaries/Linux').is_dir():
        raise SystemExit(f'Expected a Linux OSDS archive at {package}')
    if (game / 'data').exists():
        raise SystemExit('Stage into a fresh archive to avoid stale data')
    profiles = Path('Content/Vehicles/CarPresentation.json')
    cars = json.loads((ROOT / profiles).read_text())['cars']
    used = {Path(car['model']).parts[3] for car in cars.values()
            if car.get('model', '').startswith('data/art/traffic/')}
    # Reuse the release allowlist. Never ship arbitrary local models or scans.
    script = (ROOT / 'scripts/ShippedModels.ps1').read_text()
    models = re.findall(r"'(data/[^']+\.onnx)'", script.split('$script:ShippedModels = @(')[1].split(')')[0])
    if not models:
        raise SystemExit('Missing model allowlist')
    tracked = subprocess.check_output(['git', 'ls-files', '-z', 'data'], cwd=ROOT)
    for name in tracked.decode().split('\0'):
        if not name or name.startswith(('data/observed/', 'data/art/cc0/')):
            continue
        if name.lower().endswith('.onnx') or 'cityscapes' in name.lower():
            continue
        path = Path(name)
        if name.startswith('data/art/traffic/') and len(path.parts) > 4 and path.parts[3] not in used:
            continue
        copy(path, game / path)
    for name in models:
        copy(name, game / name)
    for path, _, _ in scans():
        copy(path, game / path)
    copy(profiles, game / profiles)
    calibration = 'Content/Vehicle/Calibration'
    shutil.copytree(ROOT / calibration, game / calibration, dirs_exist_ok=True)
    copy('Saved/LinuxTools/atlas', game / 'tools/atlas')
    shutil.copytree(ROOT / 'licenses', package / 'licenses', dirs_exist_ok=True)
    for src, dst in {
        'LICENSE': 'LICENSE.txt',
        'CREDITS.md': 'CREDITS.md',
        'Credits.txt': 'licenses/Credits.txt',
        'data/LICENSES.md': 'licenses/Data folders.md',
        'docs/reference/data-sources.md': 'DATA-SOURCES.md',
        'docs/privacy.md': 'PRIVACY.md',
        'docs/reference/controls.md': 'CONTROLS.md',
        'packaging/windows/end-user-terms.txt': 'TERMS.txt',
    }.items():
        copy(src, package / dst)


if __name__ == '__main__':
    stage(Path(sys.argv[1]).resolve())
