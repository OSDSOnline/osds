"""Fetch only OSDS's CARLA art into a dedicated sparse checkout on Linux."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'https://bitbucket.org/carla-simulator/carla-content.git'


def selection(paths):
    # Share the Windows package's allowlists and credit exclusions.
    script = (ROOT / 'scripts/fetch-carla.ps1').read_text()

    def entries(name):
        block = script.split('$' + name + ' = @(', 1)[1].split('\n)', 1)[0]
        return re.findall(r"'((?:Static|Blueprints)/[^']+)'", block)

    folders = tuple(p + '/' for p in entries('GameFolders'))
    files = set(entries('GameFiles'))
    # Vulkan SM6 compiles these CARLA materials even when OSDS overrides them.
    files.update({
        'Static/Ground/Mine_01/Materials/T_Landscape_01_M',
        'Static/Static/00_LegacyAssets/Materials/FireHydrant/T_FireHydrant_h',
    })
    skips = json.loads((ROOT / 'data/carla/skip.json').read_text())['skip']
    exclude = {item['path'].lower() for item in skips}
    prefixes = tuple(p.rstrip('*') if p.endswith('*') else p + '/' for p in exclude)
    selected = []
    for path in paths:
        stem = os.path.splitext(path)[0]
        if not (path.startswith(folders) or stem in files):
            continue
        if path.lower().startswith(prefixes) or stem.lower() in exclude or path.lower() in exclude:
            continue
        selected.append(path)
    for folder in folders:
        if not any(p.startswith(folder) for p in selected):
            raise SystemExit(f'No assets found in {folder}')
    for stem in files:
        if stem + '.uasset' not in selected:
            raise SystemExit(f'Missing package {stem}')
    if not selected or not folders or not files:
        raise SystemExit('Empty CARLA selection')
    return selected


def check_asset(src):
    with src.open('rb') as stream:
        if not src.stat().st_size or stream.read(42).startswith(b'version https://git-lfs'):
            raise SystemExit(f'Incomplete CARLA asset: {src}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=ROOT / '.cache/carla-content')
    parser.add_argument('--check', action='store_true', help='validate installed assets without downloading')
    args = parser.parse_args()
    if args.check:
        dest = ROOT / 'Content/Carla'
        paths = [str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()]
        unexpected = set(paths) - set(selection(paths))
        if unexpected:
            raise SystemExit(f'Unexpected CARLA content: {min(unexpected)}')
        for path in paths:
            check_asset(dest / path)
        return
    cache = args.cache.resolve()

    def git(*args, **kwargs):
        return subprocess.run(['git', '-C', cache, *args], check=True, **kwargs)

    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['git', 'clone', '--depth=1', '--filter=blob:none', '--no-checkout',
                        '--branch', 'ue5-dev', SOURCE, cache], check=True)
    if git('remote', 'get-url', 'origin', capture_output=True).stdout.decode().strip() != SOURCE:
        raise SystemExit('Use a dedicated CARLA cache')
    paths = selection(git('ls-tree', '-rz', '--name-only', 'HEAD',
                          capture_output=True).stdout.decode().split('\0'))
    print(f'Fetching {len(paths)} CARLA files', flush=True)
    git('lfs', 'install', '--local')
    git('sparse-checkout', 'set', '--no-cone', '--stdin',
        input=''.join('/' + p + '\n' for p in paths).encode())
    git('checkout', 'ue5-dev')
    for path in paths:
        src = cache / path
        check_asset(src)
        dst = ROOT / 'Content/Carla' / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            old, new = dst.stat(), src.stat()
            if (old.st_size, old.st_mtime_ns) == (new.st_size, new.st_mtime_ns):
                continue
        shutil.copy2(src, dst)


if __name__ == '__main__':
    main()
