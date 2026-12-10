# IMC-EXP-012 · FailureSensorIQ at provider defaults

[Read the article](https://www.industrialmindandcode.ai/blog/failuresensoriq-provider-defaults.html) ·
[Original release README](README.md) · [Published analysis](analysis.json)

I compared four models on 170 shared questions from four equipment classes.
The exploratory run recorded 702 completed evaluations, including 22
additional responses outside the shared comparison.

| Model | Correct / 170 | Strict accuracy |
|---|---:|---:|
| Gemini 3.1 Pro Preview | 93 | 54.71% |
| Gemini 3.8 Flash | 92 | 54.12% |
| GPT-6.1 Sol | 83 | 48.82% |
| Gemini 4 Argon | 73 | 42.94% |

Pro and Flash differed by one correct answer. The ranking also reflects how
models used the response format. Scoring required an exact match to IBM's
answer mask, and multiple selections scored zero on the shared questions.
These findings describe this exploratory sample.

## Replay the saved results

Use the pinned source links in [provenance.json](provenance.json) to obtain the
IBM dataset and parser. Save them as `all.jsonl` and `KPPerturbation.py` in
this directory. Then run:

```sh
python3 reproduce.py --dataset all.jsonl --ibm-source KPPerturbation.py
```

The replay uses the saved responses and requires no model credentials or paid
inference. Check the [original release README](README.md) for licensing,
scoring caveats, and the execution record.

This reader guide is a documentation update. The original package files and
[release manifest](PUBLIC-MANIFEST.json) retain their verified hashes.
