"""Proposed tuning and power rules. These functions do not launch pilots."""
from math import ceil, isfinite
from statistics import NormalDist, mean

from analysis import matrix, MEASURES
from paired import ARMS, SCENARIOS

TUNING = range(1000, 1032)
SIZING = range(2000, 2012)
GRID = tuple((a / 100, safety) for a in (10, 30, 50, 70, 90)
             for safety in range(0, 101, 10))


def summarize(scores):
    if set(scores) != set(TUNING):
        raise ValueError("wrong tuning seeds")
    summary = {}
    for scenario in SCENARIOS:
        rows = [scores[s][scenario] for s in TUNING]
        for r in rows:
            if (any(not isfinite(r[m]) or r[m] < 0 for m in MEASURES)
                    or r["fill"] > 1):
                raise ValueError("invalid tuning measure")
        summary[scenario] = {m: mean(r[m] for r in rows) for m in MEASURES}
    return summary


def select(grid):
    if set(grid) != set(GRID):
        raise ValueError("incomplete or unexpected tuning grid")
    eligible = []
    for (alpha, safety), summary in grid.items():
        rows = [summary[s] for s in SCENARIOS]
        if min(r["fill"] for r in rows) >= .98:
            eligible.append((mean(r["amplification"] for r in rows),
                             mean(r["inventory"] for r in rows), safety, alpha))
    if not eligible:
        raise ValueError("service constraint infeasible, review the tuning design")
    _, _, safety, alpha = min(eligible)
    return dict(alpha=alpha, safety=safety, eligible=len(eligible),
                boundary=alpha in (.1, .9) or safety in (0, 100))


def size(records):
    paired = matrix(records, SIZING).mean(axis=1)
    a = paired[:, ARMS.index("A")]
    d = paired[:, ARMS.index("D")]
    sd = (d - a * [1, 1, 1.05]).std(axis=0, ddof=1)
    margins = [.10, .01, .05 * float(a[:, 2].mean())]
    if margins[2] <= 0:
        raise ValueError("undefined baseline inventory ratio")
    normal = NormalDist()
    z = normal.inv_cdf(.975) + normal.inv_cdf(1 - .2/3)
    estimates = {name: dict(sd=float(s), distance=m, n=ceil((z * s / m)**2))
                 for name, s, m in zip(MEASURES, sd, margins)}
    count = max(30, *(r["n"] for r in estimates.values()))
    return dict(estimates=estimates, pairs=count, first_seed=10000,
                last_seed=9999 + count, decision_slots=936 * count)
