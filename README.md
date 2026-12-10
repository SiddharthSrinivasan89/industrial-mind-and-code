# Industrial Mind & Code

Industrial Mind & Code is an independent research repository for testing AI — large language
models and small local models — inside industrial engineering decision environments. The core
question is practical rather than benchmark-oriented:

**Can probabilistic AI operate inside deterministic industrial systems without degrading the
system it is placed into — and where exactly does it belong?**

The studies place models in controlled settings, using deterministic/classical baselines or
paired model configurations as appropriate. They report task outcomes (variance ratios,
stockouts, diagnostic accuracy, defect detection, false alarms and output reliability)
rather than judging prose alone. The studies use public, synthetic, or
simulated data; no proprietary data is used. Findings are limited to the tested scope.

The public site is hosted through GitHub Pages at `industrialmindandcode.ai`. GitHub Pages
deploys from `docs/`: the homepage is `docs/index.html`, and experiment writeups live under
`docs/blog/`.

[Browse the article archive](docs/blog/index.html) · [Experiment index](#experiment-index) · [Reproduction entry points](#reproduction-entry-points)

## Experiment index

### Numbered experiments

| Study | Public materials | Main result |
|---|---|---|
| IMC-EXP-025 · [Wheel inspection in a physical AI simulation](docs/blog/physical-ai-wheel-inspection.html) | Article and media | An Isaac Sim demonstration of camera-based wheel inspection and robot positioning. |
| IMC-EXP-024 · [Testing NVIDIA Auto Ontology](docs/blog/auto-ontology-plant-downtime.html) | [Experiment package](experiments/024-auto-ontology-downtime-retrieval/) | Auto Ontology scored 234/240 and plain-text search 231/240. The comparison did not establish an overall accuracy advantage. |
| IMC-EXP-018 · [Three Decision Models on Industrial Sensor–Failure Knowledge](docs/blog/three-decision-models-failuresensoriq.html) | [Replay package](experiments/018-openai-decisions-failuresensoriq-binary487/) | Across both answer orders, Google Gemini scored 94.76%, Microsoft Decision-1 93.86%, and OpenAI Decisions 78.23%. |
| IMC-EXP-016 · [Grok 4.7 for PCB Inspection With and Without Reference Images](docs/blog/grok-pcb-inspection.html) | [Replay package](experiments/016-grok-pcb-defect-inspection/) | Known-good references increased detection from 238/400 to 341/400 and false alarms from 64/402 to 142/402. |
| IMC-EXP-014 · [Sonnet 5.5 vs Opus 5.5: Industrial Answers and Output Format](docs/blog/sonnet-opus-industrial-questions.html) | [Replay package](experiments/014-claude-failuresensoriq/) | On 250 shared questions, Opus scored 66% and Sonnet 50% under strict output scoring. |
| IMC-EXP-013 · [Muse Glimmer vs Microsoft-Decision-1: Local AI Within Four Answers](docs/blog/muse-glimmer-vs-decision1.html) | [Replay package](experiments/decision1-muse-glimmer-comparison/) | Local Muse Glimmer finished three answers behind cloud-hosted Decision-1 in the original order and four behind after reversal. |
| IMC-EXP-012 · [Gemini 4 Argon on IBM FailureSensorIQ: Testing at Provider Defaults](docs/blog/failuresensoriq-provider-defaults.html) | [Experiment package](experiments/012-ibm-failuresensoriq-provider-defaults/) | On 170 matched questions, Pro (93/170) and Flash (92/170) differed by one answer. Multiple selections affected strict accuracy. |
| IMC-EXP-004 · [Can consistent AI classifications be trusted?](docs/blog/maintie-consistency-reliability.html) | [Evidence package](experiments/004-maintie-operational-reliability/) | Cross-level agreement identified more accurate subsets across repeated runs. Consistent mistakes remained common. |

### Other published studies

- [Microsoft-Decision-1 on industrial questions](docs/blog/microsoft-decision1-industrial-questions.html) · [Replay package](experiments/microsoft-decision1-industrial-answer-order/)
- [Can small AI models diagnose machine faults?](docs/blog/small-language-models-fault-diagnosis.html) · [Experiment package](experiments/failuresensoriq-v1-reasoning-effect/)
- [Finding out which part broke](docs/blog/pdm-component-attribution-v1-azure.html) · [Experiment package](experiments/pdm-component-attribution-v1-azure/)

### Supply-chain series

| Version | Study package |
|---|---|
| 1 | [Direct ordering with AI](experiments/agentic-bullwhip-v1-direct-ordering/) |
| 2 | [Language models against ordering rules](experiments/agentic-bullwhip-v2-context-model-interactions/) · [Sarvam and GPT OSS comparison](experiments/agentic-bullwhip-v2a-sarvam-evaluation/) |
| 3 | [World-events simulation](experiments/agentic-bullwhip-v3-world-events/) · [AI-adjusted safety stock](experiments/agentic-bullwhip-v3b-hybrid-architecture/) |
| 4 | [Intent classification](experiments/agentic-bullwhip-v4a-intent-classifier/) · [Intent classification under disruptions](experiments/agentic-bullwhip-v4b-world-events/) |
| 5 | [Limits of the ordering formula](experiments/agentic-bullwhip-v5-control-architecture/) |
| 6 | [Adaptive smoothing in supply-chain replenishment](experiments/agentic-bullwhip-v6-stateless-swing/) |

## Published pilots

- [Testing Auto Ontology on plant downtime](experiments/two-plant-downtime/). With the same downtime rules, both approaches answered 11 of 12 hard questions correctly.

## Research tracks

**1. Supply-chain agents (Agentic Bullwhip series).** Can LLM agents make replenishment
decisions without amplifying demand variance? Eight published experiments traced a full arc:
direct ordering, safety-stock control, and intent classification all amplified variance
regardless of model quality; the first positive result came from changing the interface — the
model selects a bounded smoothing parameter inside an exponential-smoothing formula, and the
formula executes the order.

**2. Maintenance and fault diagnosis.** Can models read industrial evidence — sensor summaries,
error logs, replacement records, engineering questions — and support diagnosis? Published work
includes a four-model baseline of 4B-class local models on IBM's FailureSensorIQ benchmark, a
component-attribution study on simulated maintenance telemetry, and a repeated-run MaintIE study
of whether independently consistent classifications are more likely to be correct.

**3. Manufacturing visual inspection.** How do reference images affect PCB defect
detection and false alarms? How do camera measurement and robot positioning
affect simulated wheel inspection? This track includes a public VisA benchmark
and an Isaac Sim demonstration.

## Repository layout

```text
.
├── docs/          # GitHub Pages site source (homepage + blog writeups)
├── experiments/   # Reproducible experiment source, data pointers, reports, and results
└── README.md
```

The `experiments/` directory is the source of research truth. Each experiment folder contains
some combination of `README.md`, a design document, a consolidated `FINDINGS.md`, code, data
provenance (raw datasets are linked to their sources, not republished), and result summaries.
The `docs/blog/` directory holds the published articles and the reader-facing archive.

## Reproduction entry points

For the PCB case study, start with the [experiment README](experiments/016-grok-pcb-defect-inspection/).
Its published results replay with Python's standard library and no API keys:

```sh
cd experiments/016-grok-pcb-defect-inspection
python3 -m unittest -v test_replay.py
python3 replay.py
```

The package also verifies externally acquired VisA files, renders the original
scientific requests, and provides an optional paid runner for a reader's own
Azure deployment. Images, credentials, hidden reasoning and private infrastructure
metadata are not redistributed. A fresh stochastic run is separate from replaying
the recorded results; see the experiment README for prerequisites and limits.

Start with the package README for the study you want to inspect. It describes
the available artifacts, prerequisites, and reproduction commands. Replay
scripts may live at the package root or in a code directory. Studies linked
directly to an article have the public materials described in their index row.

## Method, in brief

1. Compare against deterministic and classical baselines — a model result means little without
   the floor it must beat.
2. Measure operational outcomes, not textual quality.
3. Test model placement inside the architecture, separating model capability from control-loop
   or integration design.
4. Prefer repeatable setups, transparent assumptions, and preserved negative results.
5. Verify every claim against the underlying records before it is published.

## Current technical takeaway

The supply-chain and maintenance studies emphasize architecture. Across those tracks, model quality alone did
not decide outcomes: in replenishment, variance amplification persisted until the interface
changed; in diagnosis, a language model only became competitive once handed the site's
historical statistics — and still did not exceed a simple rule those statistics imply. The
productive question is not "which model is smartest" but "which control surfaces and evidence
inputs let probabilistic reasoning help without destabilizing — or underperforming — the
deterministic system around it."

---

*Independent, self-funded personal research by Siddharth Srinivasan. Views are my own and do
not represent my employer, any model or service provider, or any third party.*
