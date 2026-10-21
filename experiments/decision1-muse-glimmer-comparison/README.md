# IMC-EXP-013 — Muse Glimmer vs Microsoft-Decision-1: local and cloud on 487 industrial questions

Experiment identity: **IMC-EXP-013**. [Registration](REGISTRATION.json) was added on 21 October 2026; the existing package URL and scientific evidence are unchanged.

This package reproduces the scoring behind the article using saved option
selections and the pinned public IBM Research FailureSensorIQ dataset.
It uses only Python's standard library and makes no model, API or network calls.

| Presentation | Decision-1 | Muse Glimmer |
|---|---:|---:|
| Original |457/487 (93.84%)|454/487 (93.22%)|
| A/B content reversed |455/487 (93.43%)|451/487 (92.61%)|

The local configuration finished 3 and 4 answers behind (0.62 and 0.82 percentage points).
This is a retrospective descriptive comparison of these configurations on this
quiz, not a controlled hosting comparison, equivalence test or deployment approval.
All 487 questions were selected by having exactly two options, in original source
order. No favorable subgroup or best-of-five Decision run was selected.

## Reproduce

Obtain the source dataset directly from IBM's Hugging Face repository:

```sh
curl --fail --location 'https://huggingface.co/datasets/ibm-research/FailureSensorIQ/resolve/5f9a736201916597345285bb6e712e3b8f4f0cfe/failuresensoriq_standard/all.jsonl' --output /tmp/failuresensoriq-all.jsonl
python3 reproduce.py --dataset /tmp/failuresensoriq-all.jsonl
python3 -m unittest discover -s . -p test_reproduce.py -v
```

The verifier checks package hashes and the exact source SHA256, derives the
487 binary questions from all 2,667 single-answer questions, applies the original
gold and reversed gold, and recomputes all scores, every equipment group,
within-model pairs, cross-model correctness and repeated-error overlap.
The four primary panels contain 1,948 saved model answers. The Decision repetition
array also preserves all five swapped runs, including the first run already in
the primary comparison. Those are the same 487 questions repeated, not five
independent datasets or matched Glimmer replications.

`records.jsonl` contains only public question IDs and saved A/B selections.
`results.json` contains the expected deterministic analysis. `provenance.json`
records source revisions/hashes, model settings, prompt templates, and original
frozen-result hashes. `PUBLIC-MANIFEST.json` binds this deliberately limited export,
not the complete original private evidence. There are no account endpoints,
credentials, private filesystem paths, provider request IDs, generated reasoning
or private review transcripts. No credential configuration is needed.

This reproduces analysis of saved outputs; it is not an inference launcher.
An independently launched fresh run at stochastic provider defaults need not
return identical answers. Native Decision choice instructions/criteria and
Glimmer's JSON-string instruction differ, despite identical question/option text.
Settings are in provenance.json. No calibration, price or speed comparison was
designed. Underlying studies and comparative analysis received independent
model review B/CHECK_GO; this is not academic peer review.

## Dataset attribution and license declarations

IBM Research; Constantinides et al., *FailureSensorIQ: A Multi-Choice QA Dataset
for Understanding Sensor Relationships and Failure Modes*,2025.

- Dataset: https://huggingface.co/datasets/ibm-research/FailureSensorIQ
- Repository: https://github.com/IBM/FailureSensorIQ
- Repository license: https://github.com/IBM/FailureSensorIQ/blob/main/LICENSE

The Hugging Face metadata lists Apache-2.0, while the IBM repository's LICENSE is
CC-BY-4.0. The declarations differ and this package does not resolve that
discrepancy. The full upstream dataset is linked rather than redistributed.
Correct means agreement with its released labels, not independently adjudicated
engineering ground truth. Training overlap is unknown; questions include related
variants. One original and one swapped observation per model cannot establish
reasoning, absence of guessing, causal order effects or industrial readiness.

Both models were wrong in both presentations on 23 questions each; 13 of those IDs
overlap, with 10 additional repeated errors per model. The full lists and all ten
equipment groups are included, including the shared 8/26 steam-turbine errors.
