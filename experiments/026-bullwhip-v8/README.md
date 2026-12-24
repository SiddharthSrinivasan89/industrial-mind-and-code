# IMC-EXP-026 · Bullwhip V8

[Experiment index](../../README.md#experiment-index)

**Article withdrawn.** I supplied the reference formula and its settings to Astra. This experiment cannot establish how Astra would order using only the situation and business objectives.

I tested whether GPT-6.3 Astra with a three-week inventory limit reduced upstream order amplification while preserving customer service and controlling inventory. The hypothesis was not supported. Direct quantity answers matched the reference rule in 8,095 of 8,100 distinct requests. The inventory limit never intervened.

## Reproduce the result offline

Run from this directory using CPython 3.12.3 and NumPy 2.4.4, the versions used for the recorded study. No API key or model download is needed. Use a fresh virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -B -m unittest
python3 -B replay.py > replayed.json
```

A successful exit verifies the full tuning grid, pilot sizing, request sequence, response counts and complete analysis. Inspect `results.comparisons.A.overall` and `results.comparisons.primary_success` in the output. Expected D minus A amplification is +0.00696334 with a paired 95% interval from 0 to +0.01977208. The fill difference is 0 and the inventory ratio is 1.000045. The improvement criterion fails. Inventory includes transit.

## Inputs and decisions

- `chain.py` generates the synthetic demand. Every pair uses the same independent integer noise from −10 to 10 around 100 units per week. After 12 warm-up weeks, demand rises by 40 in weeks 13–14 or 13–52 of 52 scored weeks. Orders propagate upstream in the same week. Dispatches arrive next week. Older obligations are filled first.
- `tune.py` and `planning.py` evaluate 55 settings on seeds 1000–1031. Minimum immediate fill is 98% separately in each scenario. The selected smoothing weight was 0.1 with 30 units of safety stock. This was the lowest weight on the grid. Smaller weights outside it performed better in exploratory checks.
- `pilot.json` holds the sizing answers for seeds 2000–2011. The planned normal approximation uses a 0.10 improvement, equal fill and equal inventory, targeting 80% joint power. The minimum of 30 pairs governed. Low pilot variability limits the power estimate. `size.json` gives the calculation inputs.
- `production.json` holds the answers for seeds 10000–10029. Each seed maps to an ordered list of [SHA256 of the exact UTF-8 request body, integer answer] for first occurrences only. `paired.py` rebuilds both shocks, reusing identical requests within a pair. The answer order is temporary then sustained, B then C then D, week then tier. A and capped A need no model calls. Use `replay.replay` with the full seed range to inspect the per-pair scores or inspect `data["traces"]` inside that function for weekly records.
- `astra.py` contains the exact prompt and response parser. The model saw the reference formula and local state. OpenAI Responses API, `gpt-6.3-astra`, serial requests, 4,096 maximum output tokens, store false, no tools, no conversation state, provider defaults. Observed production settings were medium reasoning, temperature 1, top_p 1, medium verbosity and default service tier. Responses were requested as unsigned integers. Invalid actions would use the reference rule. All 16,200 production calls completed without retries or invalid decisions.
- A is the tuned formula. B chooses units. C selects the smoothing weight in percent. D uses B's request and replaces proposals exceeding three weeks of trailing eight-week demand with the conventional order limited by available headroom. Capped A applies the same limit to A. The two capped policies matched their uncapped counterparts throughout.
- `metrics.py`, `analysis.py` and `reporting.py` compute the published measures. The bootstrap uses 10,000 whole-pair draws with seed 8108. D must have an upper amplification difference below 0, a lower immediate fill difference above −0.01 and an upper inventory ratio below 1.05. All bounds use two-sided 95% intervals. In `analysis.json`, comparison keys identify the comparator for D. Arm summaries distinguish censored from cleared backlogs.

## Release scope

This is a deterministic replay of the measured decisions. It regenerates the prompts, synthetic inputs and scores. It does not call a live model. The recorded answers are numeric extracts from the original journals. Provider response envelopes, encrypted fields, identifiers, private review logs and credential handling are excluded. The extracts cannot establish provider identity independently or guarantee a fresh run will produce the same answers. The calculation code is from the reviewed run, with a personal reference removed from a calibration error message. The release adds an offline adapter and request hashes. See `REGISTRATION.json` for study identity and frozen evidence digests.
