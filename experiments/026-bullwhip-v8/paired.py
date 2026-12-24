"""Offline paired execution. No provider access."""
from copy import deepcopy
from json import dumps

from chain import chain, paths, step
from metrics import score

ARMS = ("A", "B", "C", "D", "capped_A")
SCENARIOS = ("temporary", "sustained")


def pair(seed, alpha, safety, render, respond):
    cache = {}
    calls = []

    def decide(kind, obs):
        request = dumps(render(kind, obs), sort_keys=True, separators=(",", ":"),
                        allow_nan=False)
        reused = request in cache
        if not reused:
            cache[request] = respond(request)
        calls.append((request, reused))
        return cache[request]

    temporary, sustained = paths(seed)
    if temporary[:26] != sustained[:26]:
        raise ValueError("unexpected early divergence")
    start = chain()
    warm = [step(start, x, alpha, safety) for x in temporary[:12]]
    traces, outcomes = {}, {}
    for name, demand in zip(SCENARIOS, (temporary, sustained)):
        traces[name], outcomes[name] = {}, {}
        for arm in ARMS:
            state = deepcopy(start)
            rows = [step(state, x, alpha, safety, arm, decide) for x in demand[12:]]
            traces[name][arm] = rows
            outcomes[name][arm] = score(rows)
            if name == "sustained" and rows[:14] != traces["temporary"][arm][:14]:
                raise ValueError("paired histories diverged before week 15")
    return dict(seed=seed, warm=warm, traces=traces, outcomes=outcomes, calls=calls)
