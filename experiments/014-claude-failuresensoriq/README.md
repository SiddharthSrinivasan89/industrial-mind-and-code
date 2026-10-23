# Sonnet 5.5 vs Opus 5.5 on industrial sensor questions

IMC-EXP-014 compares `claude-sonnet-5-5` and `claude-opus-5-5` on the same 250 randomly selected IBM FailureSensorIQ questions. Strict accuracy was 125/250 (50%) for Sonnet and 165/250 (66%) for Opus. Invalid-format responses were 75 and 48, respectively. These measure agreement with IBM's key under a letter-only scoring rule, not field performance.

[Read the article](https://www.industrialmindandcode.ai/blog/sonnet-opus-industrial-questions.html).

## Reproduce the saved results

Python 3.10+ and its standard library suffice. No API key or model calls are needed. Download the pinned upstream file into a temporary directory, then run from this directory:

```sh
curl -fL 'https://huggingface.co/datasets/ibm-research/FailureSensorIQ/resolve/5f9a736201916597345285bb6e712e3b8f4f0cfe/failuresensoriq_standard/all.jsonl' -o /tmp/failuresensoriq-exp014.jsonl
python3 -m unittest -v test_replay.py
python3 replay.py --dataset /tmp/failuresensoriq-exp014.jsonl
```

An optional `--output /tmp/exp014-recomputed.json` saves the full recomputation to a new file. Replay verifies the upstream SHA-256 and package manifest, reconstructs the two-stage random selection, scores all 500 visible responses against the original key, and compares every primary/factorial result to `expected-analysis.json`. This includes all marginal and cross-classification tables, explicit empty cells, paired counts, and 104 descriptive model-factor contrasts.

`responses.json` is a projection of the original scored records: source row index, exact model identifier, final visible text, and stop reason. It excludes hidden thinking and provider/account metadata. It preserves prose and malformed answers because discarding them would prevent replaying the strict score. Source questions, options, gold labels, and factor metadata are read from upstream rather than redistributed here.

## Method and limits

The original sample used seed 42 to choose 500 sorted row indices from 2,667 questions. Seed 250 then selected 250 sorted positions within that sample. Both models received the same question, original options, and letter-only instruction. `provenance.json` records the exact prompt template, provider-default settings, source revision and hashes, and the four accepted private evidence-lock identities. One canceled Sonnet response was recovered later; the other 499 were reused from the larger run. The recovered response was format-invalid and earned no credit.

The factorial analysis is post hoc and descriptive. It compares model, equipment, question polarity, and option count; it is not randomized over question properties. Only 55 of 80 question-factor cells were occupied, and 52 of those had fewer than ten questions. All selected two-option questions were negative. No ANOVA, significance tests, confidence intervals, or causal effects are claimed. Questions may share underlying knowledge, training overlap is unknown, and IBM's key has not been independently adjudicated here. Provider defaults do not equalize internal model compute.

The accepted primary and factorial results each received B / CHECK_GO from a direct, read-only Claude Opus 5 review. This public projection permits independent replay of the reported results; private account records and review transcripts are not part of the public release. It does not replay provider execution or prove the provenance of inference independently of the retained source records.

## Source attribution

IBM Research, [FailureSensorIQ](https://huggingface.co/datasets/ibm-research/FailureSensorIQ), revision `5f9a736201916597345285bb6e712e3b8f4f0cfe`. The pinned Hugging Face card lists Apache-2.0, while IBM's related GitHub repository lists CC BY 4.0. This package does not resolve that difference or redistribute the full dataset; consult upstream terms before reuse. Upstream material remains subject to its own terms; this release does not grant additional rights to it.

## Relative cost metrics

The article's cost update uses percentage differences only, with Sonnet as the reference. Run this additional offline replay after fetching the same pinned dataset:

```sh
python3 cost_metrics.py --dataset /tmp/failuresensoriq-exp014.jsonl
```

`usage.json` projects returned input/output and cache token counts for each selected response; it contains no hidden reasoning text, provider request IDs, or account information. `relative-pricing.json` records relative Batch tariff weights verified against [official pricing](https://platform.claude.com/docs/en/about-claude/pricing#batch-processing). Output tokens already include billed thinking; nothing is added twice. The comparison excludes the wider earlier run. Cost per strictly correct answer includes the cost of every selected response, including wrong and invalid answers. Results are retrospective token-based estimates, not invoice totals, controlled-compute comparisons, or deployment ROI.
