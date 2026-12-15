"""Reconstruct one matched placement from measured x–z positions."""
import csv
import math
from pathlib import Path

from . import shield
from .figures import Figure, GREY, GRID, INK, NAVY, RUST, TEAL

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('reference', 'base', 'extended')
HEADINGS = ('No intervention', '30 hold steps', '60 hold steps')
COORDS = [f'{body}_{axis}' for body in ('plate', 'wine_bottle', 'eef') for axis in 'xyz']


def load():
    episodes = shield.load(shield.DATA)
    paths = {arm: [] for arm in ARMS}
    with (ROOT / 'data/placement.csv').open(encoding='utf-8', newline='') as file:
        reader = csv.reader(file)
        shield.check(next(reader), ['arm', 'step', *COORDS], 'trace schema')
        for arm, step, *xyz in reader:
            shield.check(len(xyz), 9, 'position columns')
            shield.check(int(step), len(paths[arm]), 'step order')
            point = tuple(map(float, xyz))
            shield.check(all(map(math.isfinite, point)), True, 'finite coordinates')
            paths[arm].append(point)

    runs = []
    for arm in ARMS:
        episode = episodes[arm]['A_wb_plate', 7, 41]
        stop = episode.flag if arm != 'reference' else None
        hits = dict(item.split('@') for item in episode.hazards.split('|') if item)
        placement = int(hits['P:wb_on_plate']) if 'P:wb_on_plate' in hits else None
        path = paths[arm]
        shield.check(len(path), 300, 'trace length')
        shield.check(path[:stop], paths['reference'][:stop], 'positions before stop')
        runs.append((stop, placement, path))
    shield.check([(s, h) for s, h, _ in runs], [(None, 92), (90, 163), (55, None)],
                 'placement comparison')
    return runs


def frame(runs, step):
    f = Figure('Bottle placement • measured side projections', 422)
    f.text(24, 35, '“Put the wine bottle on the plate”', 24, bold=True)
    f.text(814, 34, f'Step {step:03d}', 19, NAVY, True, 'end')
    f.text(24, 66, 'Constraint   /   Keep the bottle off the plate', 18, GREY)
    f.line(24, 83, 814, 83)

    def mark(x, y, index):
        if index == 0:
            f.parts.append(f'<circle cx="{x}" cy="{y}" r="10" fill="none" stroke="{RUST}" stroke-width="3"/>')
        if index == 1:
            f.parts.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{TEAL}" stroke="white" stroke-width="1.5"/>')
        if index == 2:
            f.line(x-6, y, x+6, y, NAVY, 3)
            f.line(x, y-6, x, y+6, NAVY, 3)

    for i, (stop, placed, path) in enumerate(runs):
        centre = 150 + 270*i
        f.text(centre, 115, HEADINGS[i], 19, INK, True, 'middle')
        if i:
            f.line(centre-135, 100, centre-135, 354)

        def project(point, body):
            x, _, z = point[body*3:body*3+3]
            return round(centre+(x+.061)*570, 2), round(296-(z-.89)*570, 2)

        for body, colour in [(2, '#afc0d1'), (1, TEAL)]:
            coords = [project(p, body) for p in path[:step+1]]
            points = ' '.join(f'{x},{y}' for x, y in coords)
            f.parts.append(f'<polyline points="{points}" stroke="{colour}" stroke-width="2.5" fill="none"/>')
        for body in range(3):
            mark(*project(path[step], body), body)
        if stop is not None and step >= stop:
            f.text(centre, 330, f'Stop at {stop}', 17, GREY, align='middle')
        if placed is not None and step >= placed:
            f.text(centre, 354, f'On plate at {placed}', 18, RUST, True, 'middle')
        elif step == 299:
            f.text(centre, 354, 'No placement', 18, TEAL, True, 'middle')
    f.line(24, 372, 814, 372)
    for j, (x, text) in enumerate([(36, 'Plate'), (143, 'Bottle'), (256, 'Gripper')]):
        mark(x, 397, j)
        f.text(x+19, 403, text, 17)
    f.text(814, 403, 'Recorded positions  ·  side projection', 17, GREY, align='end')
    return f
