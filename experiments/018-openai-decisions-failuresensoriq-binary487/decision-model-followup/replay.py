"""Recompute the article's accuracy and answer-order measures offline."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "bdc032ab8d73d136372c9ae69276360eb3d85af4d8bfd72ac43bd40d05267898"
MODELS = ("gemini-decision-1", "gemini-decision-2", "Microsoft-Decision-1.1")
EXPECTED = {
    "gemini-decision-1": (464, 459, 25, 449, 13),
    "gemini-decision-2": (467, 467, 8, 463, 16),
    "Microsoft-Decision-1.1": (464, 462, 8, 459, 20),
}


def load_gold(source):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("The source does not match the pinned dataset")
    rows = [json.loads(line) for line in data.splitlines()]
    masks = [row["correct"] for row in rows if len(row["options"]) == 2]
    if len(masks) != 487 or any(len(mask) != 2 or sum(mask) != 1 for mask in masks):
        raise ValueError("Unexpected two-option question census")
    original = "".join("AB"[mask.index(True)] for mask in masks)
    return original, original.translate(str.maketrans("AB", "BA"))


def score(panels, gold):
    if set(panels) != set(MODELS):
        raise ValueError("The model census differs")
    if sum(len(order) for rounds in panels.values() for pair in rounds for order in pair) != 14610:
        raise ValueError("The selection census differs")
    for model in MODELS:
        rounds = panels[model]
        if len(rounds) != 5 or any(len(pair) != 2 for pair in rounds):
            raise ValueError(f"{model}: expected five rounds in both orders")
        for pair in rounds:
            if any(len(choices) != 487 or set(choices) - {"A", "B"} for choices in pair):
                raise ValueError(f"{model}: invalid answer panel")
            original = [a == b for a, b in zip(pair[0], gold[0])]
            reversed_order = [a == b for a, b in zip(pair[1], gold[1])]
            metrics = (
                sum(original), sum(reversed_order),
                sum(a == b for a, b in zip(*pair)),
                sum(a and b for a, b in zip(original, reversed_order)),
                sum(not a and not b for a, b in zip(original, reversed_order)),
            )
            if metrics != EXPECTED[model] or pair != rounds[0]:
                raise ValueError(f"{model}: results differ from the article")
        correct = sum(EXPECTED[model][:2]) * 5
        print(f"{model}: {correct:,}/4,870 ({correct / 4870:.2%}), "
              f"{EXPECTED[model][2]} answers changed after reversal per round")
    pairs = Counter(
        (old == target, new == target)
        for left, right in zip(panels["gemini-decision-1"], panels["gemini-decision-2"])
        for old_order, new_order, labels in zip(left, right, gold)
        for old, new, target in zip(old_order, new_order, labels)
    )
    if pairs != {(True, True): 4575, (False, False): 160,
                 (False, True): 95, (True, False): 40}:
        raise ValueError("The Gemini paired outcomes differ")
    print("PASS: 14,610 selections and all reported score comparisons reproduced")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    score(json.loads((ROOT / "selections.json").read_text()), load_gold(args.source))
