"""Run from the repository root with python -m analysis.reproduce."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from . import coverage, figures, placement, policy, shield

ROOT = Path(__file__).resolve().parents[1]


def verify_inputs():
    folder = ROOT / 'data'
    manifest = folder / 'SHA256SUMS'
    expected = {}
    for row in manifest.read_text(encoding='ascii').splitlines():
        digest, name = row.split('  ')
        if name in expected:
            raise ValueError(f'Duplicate manifest entry for {name}')
        expected[name] = digest
    files = {p.relative_to(folder).as_posix(): p for p in folder.rglob('*.csv')}
    if files.keys() != expected.keys():
        raise ValueError(f'Unexpected or missing extracts: {sorted(files.keys() ^ expected.keys())}')
    for name, path in files.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected[name]:
            raise ValueError(f'Extract has changed: data/{name}')
    print(f'{len(files)} evidence files match the release manifest.')


def main():
    verify_inputs()
    p, s, c = policy.run(), shield.run(), coverage.run()
    runs = placement.load()
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        figures.draw(target, p, s, c)
        placement.frame(runs, 299).save(target / 'placement.svg')
        for path in sorted(target.glob('*.svg')):
            output = ROOT / 'docs/figures' / path.name
            if output.exists() and output.read_bytes() != path.read_bytes():
                raise ValueError(f'{output.name} differs from the recomputed figure')
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(path.read_bytes())
    print(json.dumps({'policy': p, 'shield': s, 'coverage': c}, indent=2, sort_keys=True))
    print('All checks passed. Six SVGs regenerated. See docs/reproduction.md for evidence limits.')


if __name__ == '__main__':
    main()
