# IMC-EXP-027 · Bullwhip V9

[Read the article](https://www.industrialmindandcode.ai/blog/bullwhip-v9-astra.html)

I compared GPT-6.3 Astra choosing orders from local conditions and objectives with a separate fixed replenishment rule. The formula produced lower upstream order amplification, higher immediate fill and lower mean inventory in this simulation. The three predeclared conditions for replacing it were unmet.

## Replay offline

Use Python 3.12.3 and the pinned NumPy version. From this directory run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 replay.py
python3 replay.py --orders > orders.csv
```

The replay rebuilds the physical simulation, checks the SHA-256 digest of each reconstructed request before using its recorded quantity, and compares all scores and paired intervals with `analysis.json`. The CSV shows the weekly demand and three order quantities in downstream to upstream order. Find seed 30000, week 14 in either scenario to inspect the opening example.

## Inputs and scope

- `study.py` contains the exact prompt, request construction, neutral warm-up, within-pair cache, policies and paired bootstrap. The source import path has been adapted for this standalone package. Shared V8 modules include unused policies. Only the two paths in `study.simulate` run here.
- `chain.py` generates demand for seeds 30000 through 30029. Each pair shares the same noise and 12-week warm-up. A 40-unit increase starts in scored week 13 and ends after week 14 or 52. The baseline uses a 0.1 forecast weight and 30 safety units.
- `decisions.json` lists request digests and integer answers in first-use order by seed. OpenAI Responses used gpt-6.3-astra with provider defaults, 4,096 maximum output tokens and storage disabled. Responses reported medium reasoning, temperature 1, top_p 1 and default service tier. All 8,091 calls were valid. Another 1,269 identical requests reused an answer within a pair.
- `analysis.json` includes 95% intervals from 10,000 whole-pair resamples with seed 8108. Success required the upper amplification difference below zero, the lower immediate fill difference above −0.01 and the upper inventory ratio below 1.05. Differences subtract formula from Astra. Inventory divides Astra by formula.

The release includes synthetic inputs and numerical decisions. Raw provider records, request identifiers and private review logs are excluded. This replay reproduces the recorded decisions and their consequences. Fresh model responses may differ. The results cover one prompt and simulated chain.

## First backlog recovery

For context on the article’s sustained increase example, here are both shocks and the combined result. Values are descriptive mean weeks to clear the first chain backlog from shock onset. All paths cleared that backlog.

| Demand increase | Formula | Astra |
|---|---:|---:|
| Temporary | 2.17 | 3.40 |
| Sustained | 4.97 | 4.47 |
| Combined | 3.57 | 3.93 |
