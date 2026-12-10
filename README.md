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

**3. Manufacturing visual inspection.** How do general vision models classify,
name and locate PCB defects, and how do reference images affect detection and
false alarms? The first case study uses public VisA images, not a production line.

## Published experiments

| Experiment | Track | Main result |
|---|---|---|
| IMC-EXP-025 · [Wheel inspection in a physical AI simulation](docs/blog/physical-ai-wheel-inspection.html) | Manufacturing / visual inspection | An Isaac Sim demonstration of camera-based wheel inspection and robot positioning. The public release is the article and its media. |
| IMC-EXP-024 · [Testing NVIDIA Auto Ontology](experiments/024-auto-ontology-downtime-retrieval/) | Manufacturing / reporting | On 240 paired questions, Auto Ontology scored 234/240 and plain-text search scored 231/240. The comparison did not establish an overall accuracy advantage. |
| IMC-EXP-018 · [Three Decision Models on FailureSensorIQ](experiments/018-openai-decisions-failuresensoriq-binary487/) | Industrial sensor questions | Saved-choice replay and analysis for three models across both answer orders. |
| IMC-EXP-016 · [`016-grok-pcb-defect-inspection`](experiments/016-grok-pcb-defect-inspection/) | Manufacturing / visual inspection | On the same 802 VisA PCB images, four known-good references increased detection from 238/400 to 341/400 and false alarms from 64/402 to 142/402. Descriptive case study; no factory-readiness claim. |
| IMC-EXP-014 · [`014-claude-failuresensoriq`](experiments/014-claude-failuresensoriq/) | Industrial sensor questions | On 250 shared questions, Opus 5.5 scored 66% and Sonnet 5.5 50% under strict output scoring; offline replay and relative cost metrics included. |
| IMC-EXP-013 · [Muse Glimmer vs Microsoft-Decision-1](experiments/decision1-muse-glimmer-comparison/) | Maintenance / local inference | Local Muse Glimmer finished 3/4 answers behind cloud-hosted Decision-1 on 487 matched binary questions; descriptive comparison only. |
| [Microsoft-Decision-1 answer-order study](experiments/microsoft-decision1-industrial-answer-order/) | Industrial sensor questions | Public reproduction package for the answer-order comparison. |
| `agentic-bullwhip-v1-direct-ordering` | Supply chain | All LLM configurations amplified demand variance. |
| `agentic-bullwhip-v2-context-model-interactions` | Supply chain | Every heuristic beat every LLM condition on OVAR and stockouts. |
| `agentic-bullwhip-v2a-sarvam-evaluation` | Supply chain | sarvam-30b showed no meaningful difference from gpt-oss 120B in the tested conditions. |
| `agentic-bullwhip-v3-world-events` / `v3b-hybrid-architecture` | Supply chain | Formula execution helped, but AI-controlled multipliers still amplified variance. |
| `agentic-bullwhip-v4a-intent-classifier` / `v4b-world-events` | Supply chain | Better label accuracy did not lower OVAR; the Equaliser Effect appeared. |
| `agentic-bullwhip-v5-control-architecture` | Supply chain | Perfect oracle labels still failed; the intent-classification lineage closed. |
| `agentic-bullwhip-v6-stateless-swing` | Supply chain | First positive result: every AI condition dampened variance below OVAR 1.0; best condition matched the fixed α=0.3 baseline within uncertainty. |
| `failuresensoriq-v1-reasoning-effect` | Diagnosis | Best 4B local model reached 51.8% on 2,667 questions — assistance, not autonomy; sampling settings and serving health moved results as much as model choice. |
| `pdm-component-attribution-v1-azure` | Diagnosis | On simulated maintenance telemetry, a trained classifier (0.995 macro-F1) and a one-line recent-error rule (0.923) beat every LLM; models reached 0.86–0.91 only when given the training-period history, and never exceeded the rule. |
| IMC-EXP-004 · [MaintIE operational reliability](experiments/004-maintie-operational-reliability/) | Maintenance classification | Cross-level consistency repeatedly marked more accurate subsets across five new runs per model, but consistent mistakes remained common. |
| IMC-EXP-012 · [FailureSensorIQ at provider defaults](experiments/012-ibm-failuresensoriq-provider-defaults/) | Diagnosis | On 170 matched questions at provider defaults, Pro (93/170) and Flash (92/170) differed by one answer. Multiple selections affected strict accuracy. |

## Published pilots

- [Testing Auto Ontology on plant downtime](experiments/two-plant-downtime/). With the same downtime rules, both approaches answered 11 of 12 hard questions correctly.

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
The `docs/blog/` HTML files are hand-authored public writeups derived from those artifacts.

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
