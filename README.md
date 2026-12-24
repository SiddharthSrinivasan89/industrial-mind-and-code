# Industrial Mind & Code

I test large language models and small local models in industrial engineering
workflows. My central question is practical.

**Can probabilistic AI operate inside deterministic industrial systems without degrading the
system it is placed into — and where exactly does it belong?**

I compare models with established methods or matched model configurations.
I measure what matters to the task, such as order variance, stockouts,
diagnostic accuracy, defect detection, false alarms, and output reliability.

[Browse the article archive](https://www.industrialmindandcode.ai/blog/index.html) · [Experiment index](#experiment-index) · [Replay the results](#replay-the-results)

## Experiment index

### Numbered experiments

| Study | Public materials | Main result |
|---|---|---|
| IMC-EXP-027 · [Bullwhip V9](https://www.industrialmindandcode.ai/blog/bullwhip-v9-astra.html) | [Replay package](experiments/027-bullwhip-v9/) | Astra chose orders without the formula. The fixed rule kept upstream orders steadier and filled more demand with less inventory. |
| IMC-EXP-026 · Bullwhip V8 | [Replay package](experiments/026-bullwhip-v8/) | Article withdrawn. The prompt supplied the replenishment formula, so the study did not test independent ordering without that formula. |
| IMC-EXP-025 · [Wheel inspection in a physical AI simulation](https://www.industrialmindandcode.ai/blog/physical-ai-wheel-inspection.html) | Article and media | An Isaac Sim demonstration of camera-based wheel inspection and robot positioning. |
| IMC-EXP-024 · [Testing NVIDIA Auto Ontology](https://www.industrialmindandcode.ai/blog/auto-ontology-plant-downtime.html) | [Experiment package](experiments/024-auto-ontology-downtime-retrieval/) | Auto Ontology scored 234/240 and plain-text search 231/240. The comparison did not establish an overall accuracy advantage. |
| IMC-EXP-018 · [Three Decision Models on Industrial Sensor–Failure Knowledge](https://www.industrialmindandcode.ai/blog/three-decision-models-failuresensoriq.html) | [Replay package](experiments/018-openai-decisions-failuresensoriq-binary487/) | Across both answer orders, Google Gemini scored 94.76%, Microsoft Decision-1 93.86%, and OpenAI Decisions 78.23%. |
| IMC-EXP-018 · [Gemini Decision 2, Microsoft Decision‑1.1, and Gemini Decision 1 on FailureSensorIQ](https://www.industrialmindandcode.ai/blog/gemini-decision-2-microsoft-decision-1-1.html) | [Replay package](experiments/018-openai-decisions-failuresensoriq-binary487/decision-model-followup/) | On 487 FailureSensorIQ questions in both answer orders, Gemini Decision 2 matched 95.89% of reference answers, Microsoft Decision‑1.1 matched 95.07%, and Gemini Decision 1 matched 94.76%. |
| IMC-EXP-016 · [Grok 4.7 for PCB Inspection With and Without Reference Images](https://www.industrialmindandcode.ai/blog/grok-pcb-inspection.html) | [Replay package](experiments/016-grok-pcb-defect-inspection/) | Known-good references increased detection from 238/400 to 341/400 and false alarms from 64/402 to 142/402. |
| IMC-EXP-014 · [Sonnet 5.5 vs Opus 5.5: Industrial Answers and Output Format](https://www.industrialmindandcode.ai/blog/sonnet-opus-industrial-questions.html) | [Replay package](experiments/014-claude-failuresensoriq/) | On 250 shared questions, Opus scored 66% and Sonnet 50% under strict output scoring. |
| IMC-EXP-013 · [Muse Glimmer vs Microsoft-Decision-1: Local AI Within Four Answers](https://www.industrialmindandcode.ai/blog/muse-glimmer-vs-decision1.html) | [Replay package](experiments/decision1-muse-glimmer-comparison/) | Local Muse Glimmer finished three answers behind cloud-hosted Decision-1 in the original order and four behind after reversal. |
| IMC-EXP-012 · [Gemini 4 Argon on IBM FailureSensorIQ: Testing at Provider Defaults](https://www.industrialmindandcode.ai/blog/failuresensoriq-provider-defaults.html) | [Reader and replay guide](experiments/012-ibm-failuresensoriq-provider-defaults/READER-GUIDE.md) | On 170 matched questions, Pro (93/170) and Flash (92/170) differed by one answer. Multiple selections affected strict accuracy. |
| IMC-EXP-011 · [Microsoft-Decision-1 on Industrial Questions: Consistent Answers, Persistent Errors](https://www.industrialmindandcode.ai/blog/microsoft-decision1-industrial-questions.html) | [Answer-order follow-up replay](experiments/microsoft-decision1-industrial-answer-order/) | The original order matched 457/487 reference answers. Five reversed-order runs exposed persistent errors. |
| IMC-EXP-004 · [Can consistent AI classifications be trusted?](https://www.industrialmindandcode.ai/blog/maintie-consistency-reliability.html) | [Evidence package](experiments/004-maintie-operational-reliability/) | Cross-level agreement identified more accurate subsets across repeated runs. Consistent mistakes remained common. |

### Other published studies

- [Can small AI models diagnose machine faults?](https://www.industrialmindandcode.ai/blog/small-language-models-fault-diagnosis.html) · [Experiment package](experiments/failuresensoriq-v1-reasoning-effect/)
- [Finding out which part broke](https://www.industrialmindandcode.ai/blog/pdm-component-attribution-v1-azure.html) · [Experiment package](experiments/pdm-component-attribution-v1-azure/)
- [Testing Shirudo on industrial use cases](https://www.industrialmindandcode.ai/blog/shirudo-dispatch-continuity-azure.html) · Article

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

## Replay the results

Start with the guide for the study you want to explore. Each package lists
its commands, input data, and prerequisites.

| What to revisit | Where to start | What is available |
|---|---|---|
| Auto Ontology and plant downtime | [IMC-EXP-024 replay](experiments/024-auto-ontology-downtime-retrieval/#replay-the-reported-scores) | Recompute the published comparison from included outcomes with `python3 replay.py`. No model, database, or credentials required. |
| PCB inspection | [IMC-EXP-016 replay](experiments/016-grok-pcb-defect-inspection/#replay-the-published-results-offline) | Recompute the reported metrics from included responses with `python3 replay.py`. |
| Industrial question answering | [Three decision models](experiments/018-openai-decisions-failuresensoriq-binary487/#reproduce-without-model-credentials) · [Sonnet and Opus](experiments/014-claude-failuresensoriq/#reproduce-the-saved-results) · [Muse Glimmer and Decision-1](experiments/decision1-muse-glimmer-comparison/#reproduce) · [Provider defaults](experiments/012-ibm-failuresensoriq-provider-defaults/READER-GUIDE.md#replay-the-saved-results) · [Decision-1 answer order](experiments/microsoft-decision1-industrial-answer-order/#public-files-and-offline-check) | Replay saved answers with the inputs specified in each guide. Some packages require downloading the original IBM dataset first. |
| MaintIE consistency | [IMC-EXP-004 evidence and tests](experiments/004-maintie-operational-reliability/#inspection-and-limited-reproduction) | Inspect the analysis and run the package integrity tests. |
| Supply-chain replenishment and fault diagnosis | [Supply-chain series](#supply-chain-series) · [Component attribution](experiments/pdm-component-attribution-v1-azure/) · [Small-model fault diagnosis](experiments/failuresensoriq-v1-reasoning-effect/) | Rerun simulations or baselines with the package setup. Fresh model runs require the model access described in each guide. |
| Wheel inspection | [IMC-EXP-025 article and media](https://www.industrialmindandcode.ai/blog/physical-ai-wheel-inspection.html) | Read the article and watch the demonstration. This release contains the article, screenshots, and video. |

An offline replay recomputes results from saved records. A fresh model run
uses the deployment and data described in the package and may require credentials
or incur charges.

## Overall finding

The clearest pattern in my experiments is that the evidence a model receives
and the decision it controls both matter. In a simplified replenishment
simulation, letting the model choose a bounded smoothing parameter kept order
variance below demand variance in every tested model condition. The best condition
performed within uncertainty of a fixed smoothing rule. In simulated maintenance
telemetry, a trained classifier and a recent-error rule scored higher than the
tested language models. In PCB inspection, reference images
helped detect more defects and also increased false alarms. These results make
the case for testing a model's specific role against a strong baseline and
measuring the operational tradeoffs.

## Infrastructure stack

| Layer | What I used |
|---|---|
| Analysis and replay | Python for scoring, offline replay, simulation, and baseline comparisons. Package guides list the dependencies for each study. |
| Model serving | Ollama and llama.cpp locally. Hosted experiments used Microsoft Foundry and APIs from OpenAI, Google, and Anthropic. |
| Data and simulation | PostgreSQL for the Auto Ontology comparison, public benchmarks for question answering and PCB inspection, and NVIDIA Isaac Sim for the wheel cell. |
| Publication | GitHub for the public packages and GitHub Pages for the article archive. |

---

*Independent, self-funded personal research by Siddharth Srinivasan. The studies
use public, synthetic, or simulated data. Findings apply to the conditions tested.
Views are my own and do not represent my employer, any provider, or any third party.*
