"""Replay the 30 matched pairs offline. Optional CSV contains all scored orders."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from study import SEEDS, require, simulate, summarize

ROOT = Path(__file__).resolve().parent


def main():
    decisions = json.loads((ROOT / "decisions.json").read_text())
    require(list(decisions) == list(map(str, SEEDS)), "unexpected pair membership")
    records = []
    for seed in SEEDS:
        actions = iter(decisions[str(seed)])

        def respond(body):
            digest, quantity = next(actions)
            require(hashlib.sha256(body.encode()).hexdigest() == digest, "request mismatch")
            return quantity

        record = simulate(seed, respond)
        require(next(actions, None) is None, "unused answers")
        records.append(record)
    scores = summarize(records)
    require(scores == json.loads((ROOT / "analysis.json").read_text()), "scores differ")
    require(sum(map(len, decisions.values())) == 8091, "wrong call count")
    if sys.argv[1:] == ["--orders"]:
        writer = csv.writer(sys.stdout)
        writer.writerow(["seed", "shock", "policy", "week", "demand", "retailer", "middle", "upstream"])
        for record in records:
            for shock, policies in record["traces"].items():
                for policy, weeks in policies.items():
                    for i, week in enumerate(weeks, 1):
                        writer.writerow([record["seed"], shock, policy, i, week[0]["demand"],
                                         *(row["order"] for row in week)])
    else:
        print("Verified 30 pairs and 8,091 distinct calls within pairs. All scores match.")
        for policy, groups in scores["arms"].items():
            print(policy, {k: groups["overall"][k] for k in ("amplification", "fill", "inventory")})


if __name__ == "__main__":
    main()
