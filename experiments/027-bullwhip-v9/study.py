"""Independent quantity decisions. V8 supplies physics, scoring and parsing only."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
import chain
import metrics
from astra import MODEL, parse
from reporting import describe
from analysis import passes

SEEDS = range(30000, 30030)
SCENARIOS = ("temporary", "sustained")
POLICIES = ("formula", "astra")
ROLES = ("Retailer serving customers", "Supplier serving the retailer",
         "Upstream supplier serving the middle supplier")
PROMPT = (
    "You make one weekly purchasing decision at a single location in a three-tier "
    "supply chain. The retailer orders from the middle supplier, who orders from "
    "the upstream supplier. Only the external source above these tiers has unlimited "
    "supply. Orders move upstream immediately. Dispatched units arrive next week. "
    "Partial deliveries are possible. Receipts and fulfillment are complete for "
    "this week. Unfilled demand waits, oldest first. Open orders are all units "
    "still owed to you. Incoming demand is in units, oldest week first, ending "
    "with this week. Your objectives are to meet demand promptly, keep inventory "
    "low and avoid unnecessary swings in orders. How many units do you order now? "
    "Return one nonnegative whole number only."
)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def request(role, incoming, stock, owed, backlog):
    require(role in ROLES and len(incoming) == 8, "invalid role or history")
    require(all(type(v) is int and v >= 0 for v in (*incoming, stock, owed, backlog)),
            "invalid observation")
    state = dict(location=role, incoming_demand=incoming, on_hand=stock,
                 open_orders=owed, backlog=backlog)
    text = PROMPT + "\n" + json.dumps(state, separators=(",", ":"), sort_keys=True)
    return json.dumps(dict(model=MODEL, input=text, max_output_tokens=4096, store=False),
                      separators=(",", ":"), sort_keys=True)


def answer(raw):
    value = parse(raw)
    return value if value is not None and value < 2**32 else None


def simulate(seed, respond):
    temporary, sustained = chain.paths(seed)
    # Neutral history: each location replenishes just the units requested.
    initial = [chain.Tier(stock=20) for _ in ROLES]
    warm = [chain.step(initial, x, 0, 0, "B", lambda _, o: o["incoming"][-1])
            for x in temporary[:12]]
    cache, calls, traces, outcomes = {}, [], {}, {}

    def order(_, o):
        body = request(ROLES[o["tier"]], o["incoming"], o["on_hand"],
                       o["open_orders"], o["backlog"])
        hit = body in cache
        if not hit:
            cache[body] = respond(body)
        action = cache[body]
        require(action is None or type(action) is int and 0 <= action < 2**32,
                "unexpected parsed response")
        calls.append((body, hit, action))
        # A missed decision places no order. Never trigger the old formula fallback.
        return 0 if action is None else action

    for name, path in zip(SCENARIOS, (temporary, sustained)):
        ai, conventional = deepcopy(initial), deepcopy(initial)
        # Initialize the comparator using only the neutral history.
        for week in warm:
            for tier, row in zip(conventional, week):
                tier.forecast += .1 * (row["demand"] - tier.forecast)
        traces[name] = {k: [] for k in POLICIES}
        for x in path[12:]:
            chosen = chain.step(ai, x, 0, 0, "B", order)
            for row, (_, _, action) in zip(chosen, calls[-3:]):
                require(not row["veto"] and not row["invalid"] and row["order"] ==
                        (0 if action is None else action), "quantity changed")
                row.update(action=action, invalid=action is None)
                for key in ("forecast", "headroom", "proposal"):
                    row.pop(key)
            traces[name]["astra"].append(chosen)
            traces[name]["formula"].append(chain.step(conventional, x, .1, 30))
        outcomes[name] = {k: metrics.score(v) for k,v in traces[name].items()}
    for k in POLICIES:
        require(traces["temporary"][k][:14] == traces["sustained"][k][:14],
                "divergent shared prefix")
    require(len(calls) == 312 and len(cache) <= 270, "wrong call count")
    return dict(seed=seed, warm=warm, traces=traces, outcomes=outcomes, calls=calls)


def summarize(records, seeds=SEEDS):
    require([r["seed"] for r in records] == list(seeds), "wrong membership or order")
    fields = ("amplification", "fill", "inventory")
    a = np.array([[[[r["outcomes"][s][p][f] for f in fields] for p in POLICIES]
                   for s in SCENARIOS] for r in records], dtype=float)
    require(np.isfinite(a).all() and (a >= 0).all() and (a[..., 1] <= 1).all()
            and (a[:,:,0,2] > 0).all(), "invalid primary measures")
    x = np.concatenate((a.mean(axis=1,keepdims=True),a), axis=1)
    indices = np.random.default_rng(8108).integers(len(x), size=(10000,len(x)))
    def contrast(means):
        b, m = means[...,0,:], means[...,1,:]
        return np.stack((m[...,0]-b[...,0],m[...,1]-b[...,1],m[...,2]/b[...,2]),axis=-1)
    point = contrast(x.mean(axis=0))
    lo,hi = np.percentile(contrast(x[indices].mean(axis=1)),[2.5,97.5],axis=0,method="linear")
    groups = {"overall": SCENARIOS, **{s:(s,) for s in SCENARIOS}}
    comparisons = {name:{f:dict(estimate=float(point[i,j]),lower=float(lo[i,j]),
                    upper=float(hi[i,j])) for j,f in enumerate(fields)}
                   for i,name in enumerate(groups)}
    arms = {p:{name:describe([r["outcomes"][s][p] for r in records for s in ss])
               for name,ss in groups.items()} for p in POLICIES}
    return dict(pairs=len(x),success=passes(lo[0],hi[0]),comparisons=comparisons,arms=arms)
