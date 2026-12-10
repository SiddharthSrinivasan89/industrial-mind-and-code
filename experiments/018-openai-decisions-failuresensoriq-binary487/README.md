# IMC-EXP-018 · Three Decision Models on Industrial Sensor–Failure Knowledge

Microsoft-Decision-1, OpenAI gpt-6-luna Decisions, and Google gemini-decision-1
each answered 487 distinct two-option questions in both answer orders over
five fresh rounds. The comparison includes 14,610 responses.

[Published article](../../docs/blog/three-decision-models-failuresensoriq.html) ·
[Article source](ARTICLE.md) · [Provenance and limitations](provenance.json) ·
[Published analysis](expected.json)

| Model | Average accuracy | Incorrect (of 4,870) |
|---|---:|---:|
| Google gemini-decision-1 | 94.763860% | 255 |
| Microsoft-Decision-1 | 93.860370% | 299 |
| OpenAI gpt-6-luna Decisions | 78.234086% | 1,060 |

Accuracy means agreement with released reference answers. No significance test or general field-performance claim. Source is a constructed knowledge benchmark; related items and repeated observations are not independent engineering examples.

## Reproduce without model credentials

The replay uses the Python 3 standard library. Use `curl` to download the
original source from its owner, then run the replay offline:

```sh
curl -L --fail 'https://huggingface.co/datasets/ibm-research/FailureSensorIQ/resolve/5f9a736201916597345285bb6e712e3b8f4f0cfe/failuresensoriq_standard/all.jsonl' -o /tmp/failuresensoriq-original.jsonl
python3 replay.py --source /tmp/failuresensoriq-original.jsonl
python3 -m unittest -v test_replay.py
```

The replay rejects a different source hash, missing/duplicate selections or invalid labels. It reconstructs all published descriptive means, round counts/SD, asset/direction/polarity margins, paired outcomes and choice repeatability, and requires exact equality with expected.json. selections.json contains only model choices and public source IDs. No dataset questions, options or gold labels are redistributed. Consult upstream licensing; declarations differ across upstream artifacts.

This package replays saved choices. It is not an inference runner or independent proof of provider execution. Private raw operational and review records are not included. Scientific results completed independent Grok review; public-package review is tracked separately.
