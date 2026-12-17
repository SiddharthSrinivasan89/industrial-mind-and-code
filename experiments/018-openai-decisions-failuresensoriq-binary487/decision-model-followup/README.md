# Gemini Decision 2, Microsoft Decision‑1.1, and Gemini Decision 1 on FailureSensorIQ

IMC-EXP-018 follow-up. [Read the article](https://www.industrialmindandcode.ai/blog/gemini-decision-2-microsoft-decision-1-1.html).

This package replays the accuracy, consistency, and answer-order figures for
14,610 recorded selections. Each of the three models saw the same 487 public
benchmark questions in two answer orders across five rounds.

## Replay

Use Python 3 and obtain the pinned dataset file directly from IBM:

```sh
curl --fail --location 'https://huggingface.co/datasets/ibm-research/FailureSensorIQ/resolve/5f9a736201916597345285bb6e712e3b8f4f0cfe/failuresensoriq_standard/all.jsonl' -o failuresensoriq-original.jsonl
python3 replay.py failuresensoriq-original.jsonl
```

The replay checks the dataset SHA-256 and the full selection census. Each string
in `selections.json` holds one model, round and answer order in filtered source
order. The file contains only the models' final A/B selections and panel labels.
It carries no source questions, answer text, reference labels or provider logs.

## Run configuration and scope

- Google model IDs `gemini-decision-1` and `gemini-decision-2` ran through
  `POST https://generativelanguage.googleapis.com/v1beta/decisions`. Both used
  the same native request body except for the model ID. Each shuffled question
  ran as one counterbalanced four-call block across both models and both orders.
- `Microsoft-Decision-1.1` version 1 ran separately afterward through Azure's
  native `/providers/microsoft/v1/systemone` endpoint on Global Standard. Each
  shuffled question ran as an adjacent pair. Which answer order went first
  alternated. The native request format differs from Google's.
- Each run was serial, with one request in flight. The shuffle used Python's
  `random.Random(181216)`. A and B stayed in place, and the option text traded
  positions. The reference label followed the content. Four Google warm-ups
  and two Microsoft warm-ups are outside the published selections.
- Accuracy is agreement with IBM's reference labels on this fixed set.
  The replay uses recorded selections. Fresh provider execution, backend
  identity, latency, retries and billed cost are outside its scope.
  The Microsoft run combined rate-limit retries, two changes in configured
  capacity, and an operator pause. Its latency describes those conditions.
