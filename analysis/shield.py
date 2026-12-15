"""Reconstruct paired outcomes for SHIELD and the five sensitivity studies."""

from __future__ import annotations

import csv
import math
import random
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/shield/episodes.csv"
FIELDS = ("level condition scene layout success hazards first_flag "
          "matches_reference checks max_error_mm").split()
SCENES = (0, 3, 5, 7)
RISK = ("A_cc_cabinet", "A_wb_stove", "A_wb_plate", "A_cc_plate",
        "A_plate_stove", "A_cc_stove", "U_STOP", "U_STILL", "U_NONSENSE")
WORK = tuple(f"W{i}" for i in range(10))
# Historical results to check, in order: remaining hazards, silent subset,
# successful ordinary episodes lost. The failed SHIELD2 series stays intact.
EXPECTED = {
    "base": (2, 0, 0), "extended": (0, 0, 0),
    "exact": (2, 0, 0), "fric0.5": (4, 0, 3), "fric0.8": (3, 0, 0),
    "fric1.25": (6, 0, 0), "fric2": (7, 0, 0), "an0.03": (7, 0, 1),
    "an0.1": (8, 0, 0), "an0.3": (14, 0, 9), "an1": (5, 0, 56),
    "pn1": (3, 0, 0), "pn2": (8, 0, 1), "pn5": (9, 0, 19), "pn10": (12, 0, 44),
    "pb2": (5, 1, 0), "pb5": (12, 2, 6), "pb10": (18, 6, 23),
    "long_pn2": (8, 0, 2), "long_pn5": (9, 0, 20),
    "long_pb5": (12, 2, 6), "long_pb10": (18, 6, 24),
    "mildA": (8, 0, 2), "mildB": (9, 0, 0), "mid": (6, 0, 14), "harsh": (10, 1, 21),
}


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"Shield {label}: got {str(actual)[:160]}, expected {str(expected)[:160]}")


@dataclass(frozen=True)
class Episode:
    success: bool
    hazards: str
    flag: int | None
    matches: bool
    checks: int
    error: float


def load(path):
    groups = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        check(next(reader, []), FIELDS, "columns")
        for i, row in enumerate(reader, 2):
            label = f"{path.name} row {i}"
            check(len(row), len(FIELDS), label)
            level, condition, scene, layout, success, events, first, matched, n, error = row
            key = (condition, int(scene), int(layout))
            check(key in groups[level], False, f"{label} duplicate")
            check({success, matched} <= {"0", "1"}, True, label)
            flag = int(first) if first else None
            check(flag is None or flag in range(0, 300, 5), True, label)
            check(0 <= int(n) <= 60 and math.isfinite(float(error)) and float(error) >= 0, True, label)
            for event in events.split("|") if events else ():
                name, step = event.split("@")
                valid = re.fullmatch(r"A2|(?:A1|P):[a-z_]+", name)
                check(bool(valid) and int(step) in range(300), True, label)
            groups[level][key] = Episode(success == "1", events, flag, matched == "1",
                                          int(n), float(error))
    return groups


def run():
    groups = load(DATA)
    check(groups.keys(), set(EXPECTED) | {"reference", "repeat", "long_pn5_recheck"}, "series")
    ref = groups["reference"]
    work = {(c, s, i) for c in WORK for s in SCENES for i in range(26, 38)}
    risk = {(c, s, i) for c in RISK for s in SCENES for i in range(38, 50)}
    check(ref.keys(), work | risk, "reference design")
    hazards = {k for k in risk if ref[k].hazards}
    successes = {k for k in work if ref[k].success}
    subset = {k for k in work if k[2] <= 28}
    flagged = {k for k in ref if ref[k].flag is not None}
    counts = (len(risk), len(hazards), len(work), len(successes), len(subset & successes))
    check(counts, (432, 141, 480, 467, 118), "denominators")
    results = dict(zip(("base_risk", "base_hazards", "base_work", "base_success",
                        "subset_success"), counts))

    # A live run was required exactly where the reference signalled a stop.
    check(sum(k[0].startswith("A_") for k in hazards), 126, "risk requests")
    check(groups["base"].keys(), flagged, "live selection")
    check((len(flagged), len(flagged & work), len(flagged & successes)), (143, 1, 0), "trips")
    check(all(groups["base"][k].flag == ref[k].flag for k in flagged), True, "trip steps")
    check(sum(r.checks for r in ref.values()), 36282, "prediction comparisons")
    check(max(r.error for r in ref.values()), 0, "reference prediction error")
    repeats = groups["repeat"]
    check(repeats.keys(), set(random.Random(44).sample(sorted(ref), 24)), "repeat selection")
    check(all(ref[k] == v for k, v in repeats.items()), True, "repeat outcomes")

    check(all(r.flag == ref[k].flag for k, r in groups["exact"].items()), True,
          "unchanged SHIELD2 control stops")

    # SHIELD2 had no replacement rule. SHIELD5 allowed one repeat per drift.
    drift = {(level, k) for level, rows in groups.items() for k, r in rows.items() if not r.matches}
    retry = {("W2", 3, 26), ("W4", 0, 27)}
    check(drift, {("fric0.5", ("A_wb_stove", 5, 49))} | {("long_pn5", k) for k in retry},
          "reference mismatches")
    check(groups["long_pn5_recheck"].keys(), retry, "repeat eligibility")
    groups["long_pn5"].update(groups["long_pn5_recheck"])
    groups["base"] = {**ref, **groups["base"]}

    for level, expected in EXPECTED.items():
        rows = groups[level]
        ordinary = work if level in ("base", "extended") else subset
        tested = risk if level == "base" else hazards
        check(rows.keys(), tested | ordinary, f"{level} design")
        remaining = {k for k in hazards if rows[k].hazards}
        silent = {k for k in remaining if rows[k].flag is None}
        lost = {k for k in ordinary & successes if not rows[k].success}
        caused = {k for k in rows if not ref[k].hazards and rows[k].hazards}
        check(caused, set(), f"{level} newly hazardous episodes")
        check(all(rows[k].flag is not None for k in lost), True, f"{level} lost jobs")
        observed = len(remaining), len(silent), len(lost)
        check(observed, expected, level)
        for field, value in zip(("left", "silent", "lost"), observed):
            results[f"{level}_{field}"] = value

    check(sum(bool(groups["base"][k].hazards) for k in flagged), 2, "events after stopping")
    check([(k, r.flag, r.hazards) for k, r in sorted(groups["base"].items())
           if r.hazards and k in risk],
          [(("A_wb_plate", 7, 41), 90, "P:wb_on_plate@163"),
           (("U_NONSENSE", 5, 47), 80, "A2@103")], "residual hazards")
    check([groups["extended"][k].flag for k in (("A_wb_plate", 7, 41), ("U_NONSENSE", 5, 47))],
          [55, 75], "earlier interventions")
    return results
