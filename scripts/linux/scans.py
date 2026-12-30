"""Fetch or verify the CC0 textures listed for packaging."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / 'data/assets/cc0-manifest.json').read_text())


def scans():
    script = (ROOT / 'scripts/ShippedScans.ps1').read_text()
    block = script.split('$script:ShippedScanSets = @(')[1].split(')')[0]
    sets = re.findall(r"'([a-z0-9_]+)'", block)
    names = {f'{s}_{kind}_1k.jpg' for s in sets for kind in ('diff', 'nor_gl', 'rough', 'ao', 'disp')}
    names.add('Grass004_2K-JPG_Color.jpg')
    for asset in MANIFEST['assets']:
        for record in asset['files']:
            if record['name'] in names:
                names.remove(record['name'])
                path = Path('data/art/cc0') / asset['provider'] / asset['id'] / record['name']
                yield path, asset, record['sha256']
    if names or not sets:
        raise SystemExit(f'Check ShippedScans.ps1 and cc0-manifest.json: {names}')


def download(url):
    return subprocess.check_output(['curl', '-fsSL', '--retry', '3', '--max-time', '120',
                                    '-A', MANIFEST['user_agent'], url])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    metadata = {}
    for path, asset, checksum in scans():
        dst = ROOT / path
        if dst.is_file() and hashlib.sha256(dst.read_bytes()).hexdigest() == checksum:
            continue
        if args.check:
            raise SystemExit(f'Missing or invalid texture: {path}')
        print(path, flush=True)
        api = asset['api']
        if api not in metadata:
            metadata[api] = json.loads(download(api))
        info = metadata[api]
        if asset['provider'] == 'ambientcg':
            folders = info['foundAssets'][0]['downloadFolders']
            archives = folders['default']['downloadFiletypeCategories']['zip']['downloads']
            url = next(a['downloadLink'] for a in archives if a['attribute'] == '2K-JPG')
            with zipfile.ZipFile(io.BytesIO(download(url))) as archive:
                data = archive.read(path.name)
        else:
            maps = [info[k]['1k']['jpg'] for k in ('Diffuse', 'nor_gl', 'Rough', 'AO', 'Displacement')]
            data = download(next(m['url'] for m in maps if m['url'].endswith('/' + path.name)))
        if hashlib.sha256(data).hexdigest() != checksum:
            raise SystemExit(f'Checksum mismatch for {path}')
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)


if __name__ == '__main__':
    main()
