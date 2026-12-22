"""Fetch only the pinned upstream tree for review or a local build. Never flashes a device."""
from pathlib import Path
import argparse
import subprocess as sp

URL = 'https://github.com/opensourceminers/OSM-OS-Nerdaxe.git'
REV = '9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef'
BOARD = 'NEXUSS1_1'
TAG = 'v1.1.3.8-osm'
ap = argparse.ArgumentParser()
ap.add_argument('--dest', type=Path, default=Path(__file__).resolve().parent / 'upstream')
args = ap.parse_args()
out = args.dest.resolve()
def git(*opts):
    return sp.check_output(['git', '-C', str(out), *opts], text=True).strip()
if out.exists():
    if not (out / '.git').exists() or git('rev-parse', 'HEAD') != REV or git('status', '--porcelain', '--untracked-files=no'):
        raise SystemExit('Ziel enthält abweichende Dateien. Wähle einen neuen Ordner mit --dest.')
else:
    out.mkdir(parents=True)
    git('init', '-q')
    git('remote', 'add', 'origin', URL)
    git('fetch', '--depth=1', 'origin', f'refs/tags/{TAG}:refs/tags/{TAG}')
    if git('rev-parse', TAG + '^{commit}') != REV:
        raise SystemExit('Tag und dokumentierter Commit weichen ab')
    git('checkout', '--detach', '--quiet', REV)
if git('rev-parse', 'HEAD') != REV:
    raise SystemExit('Falscher Firmwarestand')
git('submodule', 'update', '--init', '--recursive')
source = (out / 'main/boards/nexuss1_1.cpp').read_text(encoding='utf-8')
ci = (out / '.github/workflows/build.yml').read_text(encoding='utf-8')
if 'm_asicCount = 1;' not in source or 'board: ' + BOARD not in ci:
    raise SystemExit('S1-1-Profil nicht gefunden')
print(BOARD, TAG, REV, 'nur Quellen', out)
