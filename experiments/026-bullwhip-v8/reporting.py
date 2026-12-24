"""Held-out descriptive measures and prespecified paired comparisons."""
from statistics import mean

from analysis import MEASURES, compare
from paired import ARMS, SCENARIOS


def describe(rows):
    """Each row is a scored path. Overall gives each shock equal weight."""
    summary = {key: mean(r[key] for r in rows) for key in
               (*MEASURES, "shortfall_weeks", "backlog_unit_weeks")}
    summary["paths"] = len(rows)
    summary["mean_total_cost"] = {
        str(p): mean({str(k): v for k, v in r["cost"].items()}[str(p)] for r in rows)
        for p in (2, 5, 10)}
    recovery = [r["recovery"] for r in rows]
    summary["preexisting_backlog"] = sum(r["preexisting"] for r in recovery)
    summary["recovery"] = {}
    for status in ("none", "cleared", "censored"):
        matches = [r for r in recovery if r["status"] == status]
        durations = [r["weeks"] for r in matches if r["weeks"] is not None]
        summary["recovery"][status] = dict(paths=len(matches),
            mean_observed_weeks=mean(durations) if durations else None)
    summary["tiers"] = []
    for i in range(3):
        local = [r["local"][i] for r in rows if r["local"][i] is not None]
        total = 52 * len(rows)
        vetoes = sum(r["vetoes"][i] for r in rows)
        fallback = sum(r["invalid"][i] for r in rows)
        terminal = {k: mean(r["terminal"][i][k] for r in rows)
                    for k in ("stock", "transit", "open_orders", "backlog")}
        summary["tiers"].append(dict(tier=i, decisions=total,
            defined_local_mean=mean(local) if local else None,
            undefined_local=len(rows)-len(local), terminal_means=terminal,
            vetoes=vetoes, veto_rate=vetoes/total,
            invalid=fallback, fallback_rate=fallback/total))
    return summary


def report(records, seeds):
    comparisons = compare(records, seeds)
    groups = {"overall": SCENARIOS, **{s: [s] for s in SCENARIOS}}
    arms = {arm: {label: describe([r["outcomes"][s][arm]
                                  for r in records for s in scenarios])
                  for label, scenarios in groups.items()} for arm in ARMS}
    inactive = all(t["vetoes"] == 0 for t in arms["capped_A"]["overall"]["tiers"])
    if inactive and arms["capped_A"] != arms["A"]:
        raise ValueError("inactive control diverged from baseline")
    return dict(pairs=len(records), comparisons=comparisons, arms=arms,
                conventional_cap_inactive=inactive)
