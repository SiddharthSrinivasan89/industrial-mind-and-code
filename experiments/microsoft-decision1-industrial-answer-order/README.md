# Microsoft-Decision-1 on industrial questions

Supporting records for the article “Microsoft-Decision-1 on Industrial Questions:
Consistent Answers, Persistent Errors”. This is the 487-question two-option study
and its five swapped-order runs, not an evaluation of the whole dataset.

Microsoft-Decision-1 version 1 used the native choice API on Microsoft Foundry
GlobalStandard. Original order matched 457/487 benchmark labels (93.84%). After
reversing every A/B answer pair, five sequential runs matched 455, 452, 456, 454
and 453 labels: 2,270/2,435 repeated responses (93.22%). There are only 487 unique
questions. Across the five swaps, 449 were always correct, 30 always incorrect,
and eight varied. The model selected the same answer text in every swapped run on
479 questions, including all 30 persistent disagreements. Content agreement with
the original-order choice was 471–474/487 per swapped run (96.71–97.33%).

The source was all 487 two-option questions in IBM Research's original 2,667-row
single-answer FailureSensorIQ split. There were 476 irrelevant-relationship and
11 relevant-sensor questions. Each request contained the original question and
answer options, without retrieval results or reference manuals. Expected labels
were used only in local scoring. There was no retrieval or fine-tuning
for this evaluation. The original condition was the binary arm of an earlier study
that interleaved multi-option questions; the swap runs contained only binary questions.
The same reversed order and question sequence were used in all five swap runs.
The original and swapped conditions ran at different times, without repeated
contemporaneous original-order controls or randomized assignment.

## Public files and offline check

- `choices.jsonl`: one row per question, containing source ID, equipment, released
  label, original choice, reversed label and the five reversed-order choices.
- `analysis.json`: original, per-run, pooled, stability, paired-content and equipment
  counts. Rates are fractions unless explicitly displayed as percentages.
- `reproduce.py`: standard-library verification of the public file hashes and counts.
- `provenance.json`: source revisions, method and immutable private evidence identities.
- `PUBLIC-MANIFEST.json`: hashes of these public projections, not the private run lock.

Run `python3 reproduce.py` in this directory. It makes no paid model calls and
needs neither credentials nor internet access. It reproduces the published counts
from saved choices; it does not independently establish that each benchmark label
is sound or reproduce a new live service run.

These are deliberately limited derived records. Original provider journals, account
endpoints, request/response IDs, deployment/account records and review transcripts
are not published. Choice letters refer to the displayed positions: after reversal,
preserving the original answer text requires choosing the opposite letter.
Question text is not redistributed; obtain it from the pinned upstream source in
provenance.json. Upstream declarations differ: the dataset card says Apache-2.0,
while the source repository declares CC-BY-4.0. Retain upstream attribution and
consult those sources for their terms.

Correctness means agreement with IBM's released labels, not fresh expert adjudication.
Related written questions are not independent plant incidents. Unknown training
overlap and the timing/context confounds prevent claims of understanding, causality,
general industrial accuracy or readiness for autonomous engineering decisions.
Equipment groups contain different questions. The next proposed step is expert
inspection of persistent disagreements, followed by unseen reference-supported
questions with balanced original/swapped conditions. No such follow-up was run here.

Independent personal research by Siddharth Srinivasan. Views do not represent an
employer or model/service provider. This blog note is not academic peer review.
