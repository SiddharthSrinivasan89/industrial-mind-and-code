"""Regenerate the simulation and scoring offline from the saved integer answers."""
import hashlib
import json
from pathlib import Path

from astra import render
from paired import pair
from planning import SIZING, size
from reporting import report
from tune import calibrate

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def replay(seeds, config, filename):
    answers = read(filename)
    require(set(answers) == {str(s) for s in seeds}, "unexpected seed membership")
    records = []
    matches = distinct = calls = ties = 0
    digest = hashlib.sha256()
    for seed in seeds:
        saved = iter(answers[str(seed)])

        def respond(body):
            nonlocal calls
            item = next(saved, None)
            require(item is not None, f"missing decision for {seed}")
            key, value = item
            require(hashlib.sha256(body.encode()).hexdigest() == key, f"request drift at {seed}")
            require(type(value) is int, "invalid answer file")
            calls += 1
            return value

        data = pair(seed, config["alpha"], config["safety"], render, respond)
        require(next(saved, None) is None, "unused decision")
        for body, reused in data["calls"]:
            digest.update(body.encode() + b"\n")
        slots = iter(data["calls"])
        for paths in data["traces"].values():
            for arm in ("B", "C", "D"):
                for week in paths[arm]:
                    for row in week:
                        _, reused = next(slots)
                        if not reused and arm != "C":
                            distinct += 1
                            position = row["stock"] + row["open_orders"] - row["order"] - row["backlog"]
                            reference = max(0, round(row["forecast"]) + config["safety"] - position)
                            matches += row["action"] == reference
        gap = sum(p["D"]["amplification"] - p["A"]["amplification"]
                  for p in data["outcomes"].values())
        ties += gap == 0
        records.append({"seed": seed, "outcomes": data["outcomes"]})
    stats = dict(calls=calls, quantity_answers=distinct, matches=matches,
                 amplification_ties=ties, request_sha256=digest.hexdigest())
    return records, stats


def main():
    grid = calibrate()
    require(grid == read("calibration.json"), "calibration changed")
    selected = grid["selected"]
    pilot, _ = replay(SIZING, selected, "pilot.json")
    plan = size(pilot)
    require(plan == read("size.json"), "sample size changed")
    seeds = range(plan["first_seed"], plan["last_seed"] + 1)
    records, stats = replay(seeds, selected, "production.json")
    require(stats == read("expected.json"), "decision counts or request digest changed")
    analysis = report(records, seeds)
    require(json.loads(json.dumps(analysis)) == read("analysis.json"), "scores changed")
    print(json.dumps(dict(decisions=stats, results=analysis), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
