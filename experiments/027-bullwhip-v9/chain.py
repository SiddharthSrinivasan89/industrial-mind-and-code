"""V8 offline design prototype. Tier zero faces external customers."""
from dataclasses import dataclass, field
from random import Random


@dataclass
class Tier:
    stock: int = 0
    transit: int = 100
    outstanding: int = 100  # includes transit
    backlog: int = 0
    forecast: float = 100.
    history: list = field(default_factory=lambda: [100] * 8)


def paths(seed):
    rng = Random(seed)
    base = [100 + rng.randint(-10, 10) for _ in range(64)]
    return tuple([x + 40 * (13 <= week <= end)
                  for week, x in enumerate(base, -11)] for end in (14, 52))


def chain():
    return [Tier() for _ in range(3)]


def physical(tiers):
    return sum(t.stock + t.transit for t in tiers)


def step(tiers, demand, alpha, safety, arm="A", decide=None):
    """Return end-of-week rows. decide gets only immutable local observations."""
    if arm not in ("A", "B", "C", "D", "capped_A"):
        raise ValueError(arm)
    before = physical(tiers)
    for t in tiers:
        t.stock += t.transit
        t.outstanding -= t.transit
        t.transit = 0
    rows = []
    for i, t in enumerate(tiers):
        prior = t.backlog
        shipped = min(t.stock, prior + demand)
        immediate = max(0, shipped - prior)
        t.stock -= shipped
        t.backlog = prior + demand - shipped
        if i:
            tiers[i-1].transit = shipped
        t.history = t.history[1:] + [demand]
        position = t.stock + t.outstanding - t.backlog
        headroom = max(0, 3 * sum(t.history) // 8 - position)
        obs = dict(tier=i, incoming=tuple(t.history), on_hand=t.stock,
                   open_orders=t.outstanding, backlog=t.backlog,
                   previous_forecast=t.forecast, alpha=alpha, safety=safety)
        action = None
        invalid = False
        weight = alpha
        if arm in ("B", "C", "D"):
            action = decide("weight" if arm == "C" else "quantity", obs)
            if arm == "C":
                invalid = type(action) is not int or action not in (10, 30, 50, 70, 90)
                if not invalid:
                    weight = action / 100
            else:
                invalid = type(action) is not int or action < 0
        t.forecast += weight * (demand - t.forecast)
        conventional = max(0, round(t.forecast) + safety - position)
        proposal = action if arm in ("B", "D") and not invalid else conventional
        veto = arm in ("D", "capped_A") and proposal > headroom
        order = min(conventional, headroom) if veto else proposal
        t.outstanding += order
        rows.append(dict(demand=demand, shipped=shipped, immediate=immediate,
                         stock=t.stock, backlog=t.backlog, open_orders=t.outstanding,
                         action=action, invalid=invalid, proposal=proposal, veto=veto,
                         headroom=headroom, order=order, forecast=t.forecast))
        demand = order
    tiers[-1].transit = demand
    for i, t in enumerate(tiers):
        rows[i]["transit"] = t.transit
        unshipped = tiers[i+1].backlog if i < 2 else 0
        if t.outstanding != t.transit + unshipped:
            raise ArithmeticError("open order imbalance")
    if physical(tiers) != before + demand - rows[0]["shipped"]:
        raise ArithmeticError("physical stock imbalance")
    return rows
