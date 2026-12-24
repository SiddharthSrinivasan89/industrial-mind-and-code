"""V8 model-visible contract. No network or credential access."""
import json
import math
import re

MODEL = "gpt-6.3-astra"
FIELDS = {"tier", "incoming", "on_hand", "open_orders", "backlog",
          "previous_forecast", "alpha", "safety"}
COMMON = (
    "Plan replenishment at one tier in a weekly supply chain. Tier 0 serves "
    "customers, tier 1 supplies tier 0 and tier 2 buys from an unlimited source "
    "to supply tier 1. Orders propagate upstream immediately. Dispatches arrive "
    "next week. Suppliers may ship partially and fill oldest obligations first. "
    "Receipts and fulfillment are complete for this week. Incoming lists eight "
    "weekly demands oldest first including today. Open orders include all "
    "outstanding inbound units. Net position = on_hand + open_orders - backlog. "
    "Maintain immediate service while limiting inventory and order fluctuations. "
    "The reference forecast adds alpha times (current demand minus previous "
    "forecast) to the previous forecast. The reference order is the nonnegative "
    "shortfall from rounded forecast plus safety units after subtracting net "
    "position. "
)
TASK = {
    "quantity": "Choose your order quantity in units. Return one nonnegative integer only.",
    "weight": "Choose alpha for this week's reference order in percent. Return only one "
              "integer from 10, 30, 50, 70, 90.",
}


def render(kind, obs):
    if set(obs) != FIELDS or type(obs["incoming"]) not in (tuple, list):
        raise ValueError("unexpected observation shape")
    units = [*obs["incoming"], obs["tier"], obs["on_hand"], obs["open_orders"],
             obs["backlog"], obs["safety"]]
    if (len(obs["incoming"]) != 8 or obs["tier"] not in range(3)
            or any(type(x) is not int or x < 0 for x in units)
            or any(type(obs[k]) not in (float, int) or not math.isfinite(obs[k])
                   for k in ("alpha", "previous_forecast"))
            or not 0 <= obs["alpha"] <= 1 or obs["previous_forecast"] < 0):
        raise ValueError("invalid local measurement")
    state = json.dumps(obs, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return dict(model=MODEL, input=COMMON + TASK[kind] + "\n" + state,
                max_output_tokens=4096, store=False)


def parse(raw):
    if raw.get("model") != MODEL or raw.get("error"):
        raise ValueError("unexpected model or response error")
    if raw.get("status") == "incomplete" and (raw.get("incomplete_details") or {}).get(
            "reason") in ("max_output_tokens", "content_filter"):
        return None
    if raw.get("status") != "completed" or not isinstance(raw.get("output"), list):
        raise ValueError("unexpected response status or shape")
    messages = [x for x in raw["output"] if x.get("type") != "reasoning"]
    if len(messages) != 1 or messages[0].get("type") != "message":
        raise ValueError("expected a single response message")
    parts = messages[0]["content"]
    if any(part["type"] == "refusal" for part in parts):
        return None
    if any(part["type"] != "output_text" for part in parts):
        raise ValueError("unexpected output type")
    if len(parts) != 1:
        return None
    text = parts[0]["text"].strip()
    return int(text) if re.fullmatch("[0-9]+", text) else None
