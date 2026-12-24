"""Path-level V8 measures for complete scored weeks only."""
from statistics import variance


def score(weeks):
    if len(weeks) != 52 or any(len(w) != 3 for w in weeks):
        raise ValueError("expected 52 scored weeks at three tiers")
    demand = [w[0]["demand"] for w in weeks]
    if not variance(demand):
        raise ValueError("undefined primary amplification")
    local = []
    for i in range(3):
        incoming = variance(w[i]["demand"] for w in weeks)
        orders = variance(w[i]["order"] for w in weeks)
        local.append(orders / incoming if incoming else None)
    inventory = sum(r["stock"] + r["transit"] for w in weeks for r in w)
    backlog = [sum(r["backlog"] for r in w) for w in weeks]
    start = next((i for i in range(12, 52) if backlog[i]), None)
    recovery = dict(preexisting=bool(backlog[11]), status="none", weeks=None)
    if start is not None:
        end = next((i for i in range(start+1, 52) if not backlog[i]), None)
        recovery.update(status="censored" if end is None else "cleared",
                        weeks=(51 if end is None else end) - start)
    return dict(
        amplification=variance(w[2]["order"] for w in weeks) / variance(demand),
        local=local,
        fill=sum(w[0]["immediate"] for w in weeks) / sum(demand),
        inventory=inventory / 52,
        shortfall_weeks=sum(w[0]["immediate"] < w[0]["demand"] for w in weeks),
        backlog_unit_weeks=sum(backlog),
        recovery=recovery,
        cost={p: inventory + p * sum(backlog) for p in (2, 5, 10)},
        terminal=[{k: r[k] for k in ("stock", "transit", "open_orders", "backlog")}
                  for r in weeks[-1]],
        vetoes=[sum(w[i]["veto"] for w in weeks) for i in range(3)],
        invalid=[sum(w[i]["invalid"] for w in weeks) for i in range(3)],
    )
