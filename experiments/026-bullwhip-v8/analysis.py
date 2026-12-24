"""Paired comparisons of path-level V8 scores."""
import numpy as np

from paired import ARMS, SCENARIOS

MEASURES = ("amplification", "fill", "inventory")


def matrix(records, expected_seeds):
    seeds = list(expected_seeds)
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError("need distinct paired seeds")
    by_seed = {}
    for record in records:
        seed = record["seed"]
        if seed in by_seed:
            raise ValueError("duplicate pair")
        by_seed[seed] = record["outcomes"]
    if set(by_seed) != set(seeds):
        raise ValueError("incorrect seed membership")
    values = np.array([[[[by_seed[s][scenario][arm][m] for m in MEASURES]
                         for arm in ARMS] for scenario in SCENARIOS] for s in seeds],
                      dtype=float)
    if (not np.isfinite(values).all() or (values < 0).any()
            or (values[..., 1] > 1).any()):
        raise ValueError("invalid primary measure")
    return values


def contrast(means, control):
    d = means[..., ARMS.index("D"), :]
    c = means[..., ARMS.index(control), :]
    if (c[..., 2] <= 0).any():
        raise ValueError("undefined inventory ratio")
    return np.stack((d[..., 0]-c[..., 0], d[..., 1]-c[..., 1],
                     d[..., 2]/c[..., 2]), axis=-1)


def passes(lower, upper):
    return bool(upper[0] < 0 and lower[1] > -.01 and upper[2] < 1.05)


def compare(records, expected_seeds):
    values = matrix(records, expected_seeds)
    n = len(values)
    data = np.concatenate((values.mean(axis=1, keepdims=True), values), axis=1)
    rng = np.random.default_rng(8108)
    draws = np.empty((10000, *data.shape[1:]))
    # Share each resample across all scenarios, arms and metrics.
    for offset in range(0, len(draws), 100):
        indices = rng.integers(n, size=(100, n))
        draws[offset:offset+100] = data[indices].mean(axis=1)
    means = data.mean(axis=0)
    results = {}
    for control in ("A", "B", "capped_A"):
        point = contrast(means, control)
        lo, hi = np.percentile(contrast(draws, control), [2.5, 97.5], axis=0,
                               method="linear")
        results[control] = {
            scenario: {metric: dict(estimate=float(p), lower=float(l), upper=float(h))
                       for metric, p, l, h in zip(MEASURES, point[i], lo[i], hi[i])}
            for i, scenario in enumerate(("overall", *SCENARIOS))}
        if control == "A":
            results["primary_success"] = passes(lo[0], hi[0])
    return results
