# Grok 4.7 PCB inspection with and without reference images

IMC-EXP-016 is a descriptive case study on all 802 VisA PCB test images: 400
anomalous and 402 normal. Each image was inspected once alone and once with four
known-good images of the same type, for 1,604 responses. References came from a
fixed bank of 16 training-normal images accepted for visual suitability, not
matched defect-free counterparts of each query.

Detection was 238/400 (59.50%) alone and 341/400 (85.25%) with references. False
alarms were 64/402 (15.92%) and 142/402 (35.32%). Every PCB type showed this
direction. Defect-only exact label sets matched 54/400 versus 104/400; rectangle
localization met the threshold on 61/400 versus 98/400. These are benchmark-image
measurements, not factory performance, economic benefit or autonomous readiness.

[Read the article](https://www.industrialmindandcode.ai/blog/grok-pcb-inspection.html).

## Replay the published results offline

Python 3.10+ and its standard library suffice. No credentials, image download,
external services, package installation or model calls are required. From here:

```sh
python3 -m unittest -v test_replay.py
python3 replay.py
python3 replay.py --output /tmp/exp016-recomputed.json
```

The optional output must be a new file. Replay checks the package manifest, exact
802-by-two membership, output schema, binary decisions, defect vocabulary and
inclusive-pixel rectangle-union IoU. It reproduces pooled and all four category
tables, every defect-label count and the article's naming/localization results
against `expected.json`. Invalid/refused/incomplete results receive no credit and
remain in the denominators; they are not silently discarded.

`responses.json` contains only final visible model text and completion status,
associated with opaque query IDs and condition. No hidden reasoning, credentials,
provider response IDs, account/resource metadata or private reviewer transcripts
are included. `inputs.json` maps those IDs to publicly available VisA filenames,
source hashes, dimensions, labels, mask hashes and mask-derived bounding boxes.
Those gold fields are evaluator-only and are never included in model requests.

This allows independent replay of the reported article calculations, not proof
of the historical provider execution. Gold metadata is projected from the source;
verify the actual dataset below for an additional source-integrity check. The
release does not replay mask-center diagnostics, latency, billing or transport
incidents. Public file hashes detect accidental changes, not malicious replacement
of an entire package.

## Acquire and verify the original dataset

Obtain VisA from the [official repository](https://github.com/amazon-science/spot-diff)
or [AWS Open Data entry](https://registry.opendata.aws/visa/). The original archive
is approximately 1.93 GB; budget extra disk space for extraction and optional
rendered requests. Do not download third-party substitutes without verifying hashes.

```sh
curl -fL https://amazon-visual-anomaly.s3.us-west-2.amazonaws.com/VisA_20220922.tar -o VisA_20220922.tar
mkdir visa-data
tar -xf VisA_20220922.tar -C visa-data
python3 requests.py --dataset /absolute/path/to/visa-data
```

Pass the directory that directly contains `split_csv/1cls.csv`, `pcb1` through
`pcb4` and their `image_anno.csv` files (some extractors add a containing `VisA/`
directory). Use the original tree, not a reorganized 1-class image copy. Source
CSV, all 802 query/16 reference image, mask and metadata-stripped transport hashes
must match this release. No images or masks are republished here.

To materialize the 1,604 scientific request bodies without sending anything:

```sh
python3 requests.py --dataset /absolute/path/to/visa-data --output requests-exp016
```

This writes roughly 1.5 GB of base64 requests in a **new** directory. JPEG metadata
is removed without changing compressed image pixels. Image 1 is the query; images
2–5, when present, are the fixed same-type references. No filenames, gold labels,
masks or opaque IDs enter the transmitted prompt.

## Optional fresh paid evaluation on your own Azure deployment

This requires Linux (for the exclusive lease), internet access, authorized VisA
use, an Azure AI Foundry Grok 4.7 deployment supporting five-image Responses calls,
and your own credentials/quota. **These commands incur provider charges.** They
are not part of offline replay, and no new live evaluation was run for this release.

First inspect current [Microsoft guidance](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-grok),
[model guidance](https://docs.x.ai/developers/grok-4-7) and
[image guidance](https://docs.x.ai/developers/model-capabilities/images/understanding).
The included request contract preserves the historical high-reasoning/high-detail
JSON settings and omitted sampling controls, not a promise that provider defaults,
model availability or serving limits have stayed unchanged. `store:true` was used
for recovery in the original Azure study despite the provider image guide's
storage caution. Review your retention policy and deployment configuration before
accepting that setting. A deliberate configuration change is a new experiment.

Set `AZURE_AI_ENDPOINT` to **your own full** `https://…/openai/v1/responses` URL and
`AZURE_AI_API_KEY` securely in your environment. Never place a real key in this
repository, a shell history entry, or shared logs. Then, from this directory:

```sh
mkdir -p rerun-exp016
tmux new-session -d -s pcb-exp016 'nohup python3 -u run_fresh.py --dataset /absolute/path/to/visa-data --output rerun-exp016 --allow-paid --provider-guidance-reviewed > rerun-exp016/runner.log 2>&1; code=$?; printf "%s\n" "$code" > rerun-exp016/exit-status; exit "$code"'
```

Before any start/restart check `tmux has-session -t pcb-exp016`; an exclusive lease
also prevents concurrent execution of the same output. Verify the actual runner
process and checkpoint/log progress, not just the session name. The runner captures
current official guidance before any inference, preserves each attempt/response,
honors `Retry-After` with exponential jitter and no retry-count cap, and reuses
completed calls on restart. Permanent errors stop. Ambiguous post-submission
transport failures **hold** for provider reconciliation rather than risk duplicate
paid calls; do not delete held state merely to force a retry. Keys are never saved.

On completion, inspect `rerun-exp016/exit-status`, then score:

```sh
python3 replay.py --responses rerun-exp016/responses.json --output /tmp/exp016-fresh-results.json
```

A fresh stochastic/provider run is not expected to match the recorded answers.
Its results must be assessed separately, with provider/model identity and any
method changes recorded. Model availability and per-call backend versions cannot
be guaranteed by this public package.

## Method, attribution and limits

`provenance.json` preserves the original schedule seed, model/settings, input and
accepted result identities. Defect labels use the original `image_anno.csv`
vocabulary without semantic LLM grading. Localization compares the union of up to
three predicted inclusive rectangles with the mask's inclusive bounding rectangle,
at IoU ≥0.3 over all 400 defects, not pixel-level segmentation.

VisA is by Yang Zou, Jongheon Jeong, Latha Pemula, Dongqing Zhang and Onkar Dabeer,
*SPot-the-Difference Self-Supervised Pre-training for Anomaly Detection and
Segmentation* (2022), [paper](https://arxiv.org/abs/2207.14315). Its data and the
source-derived annotation projection remain subject to **CC BY 4.0**, included as
`LICENSE-DATASET`. We selected the PCB test subset and reference bank and derived
bounding boxes from masks; these transformations are not the original authors'
endorsement. Source material retains its own terms; no additional data rights are
granted. No proprietary factory data is used.

The original results and current article received independent read-only Grade B /
CHECK_GO reviews; this does not certify industrial readiness. The public benchmark
has unadjudicated labels, unknown training overlap and near-duplicate limitations.
There is one generation per image/condition and one fixed reference bank. No live
factory, dedicated vision system or human-inspector baseline was tested.
