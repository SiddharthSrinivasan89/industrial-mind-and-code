"""Deterministic conventional calibration. No provider access."""
from copy import deepcopy
import json
from pathlib import Path

from chain import chain, paths, step
from metrics import score
from paired import SCENARIOS
from planning import GRID, TUNING, select, summarize


def calibrate():
    grid = {}
    for alpha, safety in GRID:
        scores = {}
        for seed in TUNING:
            demands = paths(seed)
            warm = chain()
            for x in demands[0][:12]:
                step(warm, x, alpha, safety)
            scores[seed] = {}
            for name, series in zip(SCENARIOS, demands):
                state = deepcopy(warm)
                rows = [step(state, x, alpha, safety) for x in series[12:]]
                scores[seed][name] = score(rows)
        grid[alpha, safety] = summarize(scores)
    return dict(seeds=list(TUNING), selected=select(grid),
                grid=[dict(alpha=a, safety=s, **g) for (a,s), g in grid.items()])


if __name__ == "__main__":
    data = calibrate()
    path = Path(__file__).with_name("calibration.json")
    if path.exists():
        if json.loads(path.read_text()) != data:
            raise ValueError("calibration drift")
    else:
        with path.open("x") as f:
            json.dump(data, f, indent=2, allow_nan=False)
    print(data["selected"])
