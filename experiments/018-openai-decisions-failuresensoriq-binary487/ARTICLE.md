# Experiment 18: Three Decision Models on Industrial Sensor–Failure Knowledge

## Abstract

IBM FailureSensorIQ tests knowledge of the relationships between industrial equipment failures and sensors. I evaluated Microsoft-Decision-1, OpenAI’s gpt-6-luna via the Decisions API, and Google’s gemini-decision-1 on all 487 two-option, single-answer questions in the original dataset. Each model completed five fresh rounds in both the original and reversed answer orders, producing 14,610 responses. Average accuracy against the dataset’s reference answers was **94.76% for Google, 93.86% for Microsoft, and 78.23% for OpenAI**. Google and Microsoft scored higher than OpenAI in every round and both answer orders. Google and OpenAI repeated the same answers across all five runs of each ordering, including their errors. These findings are limited to this dataset and experiment parameters.

## 1. Introduction

As decision-model APIs are evaluated for industrial maintenance and reliability engineering, it becomes important to measure how accurately they answer questions about industrial knowledge. This experiment compares three native decision APIs—Microsoft-Decision-1, OpenAI’s gpt-6-luna, and Google’s gemini-decision-1—on a fixed set of multiple-choice questions from IBM FailureSensorIQ.

The questions concern relationships between sensors, equipment failures, and industrial asset classes. They provide a focused test of the knowledge used when considering which measurements may help identify a failure.

## 2. Dataset and Experimental Design

**Dataset.** The source is [IBM FailureSensorIQ](https://huggingface.co/datasets/ibm-research/FailureSensorIQ), containing 8,296 original questions. It is a constructed, template-generated knowledge benchmark based on author-curated sensor–failure mappings. The [authors’ paper](https://arxiv.org/html/2506.03278v2) describes an ISO-document foundation and states that no LLM generated the original questions. These are knowledge questions, rather than factory incident records or sensor time series.

The dataset spans ten asset classes: aero gas turbines, compressors, electric generators, electric motors, fans, industrial gas turbines, power transformers, pumps, reciprocating internal combustion engines, and steam turbines.

From the 2,667 single-answer questions, I selected all 487 items with exactly two answer options, preserving their wording, options, and reference labels.

Of these, **476 ask which sensor or failure mode is irrelevant** to the relationship being considered. The remaining **11 ask which sensor is relevant** to a failure. These are called negative and positive questions, respectively: the distinction concerns what the question asks, not whether equipment is healthy or faulty. Some questions reuse a stem with different answer choices, so the 487 items should not be treated as independent examples of unrelated engineering problems.

**Models and hosting.**

| Model | Hosting | Interface |
|---|---|---|
| Microsoft-Decision-1, version 1 | Microsoft Foundry | Native decision API |
| OpenAI gpt-6-luna | OpenAI | Decisions API |
| Google gemini-decision-1 | Google Gemini Developer API | Decisions API |

**Protocol.** Each model received the same question text and answer contents through its native API format, with no examples, retrieval, or tools. I supplied no temperature, seed, reasoning, or cache overrides and did not tune prompts based on observed errors. Every request contained one question.

I ran five fresh rounds per model. In each round, questions were presented in two orders:

- **Original:** answer contents in the published order.
- **Reversed:** the contents of A and B exchanged, with the reference answer following the moved content.

This yielded **4,870 responses per model** (487 questions × 2 orders × 5 rounds) and **14,610 responses in total**.

Accuracy means agreement with the released reference answers. Every planned question remained in the denominator, and both answer orders received equal weight.

## 3. Overall Results

![Average accuracy: Google 94.76%, Microsoft 93.86%, OpenAI 78.23%.](article-accuracy.svg)

*Average accuracy across five fresh rounds and both answer orders.*

| Model | Average accuracy | Correct / 4,870 | Round-to-round SD, percentage points | Questions with varying answers, original / reversed |
|---|---:|---:|---:|---:|
| **Google gemini-decision-1** | **94.76%** | 4,615 | 0.00 | 0 / 0 |
| **Microsoft-Decision-1** | **93.86%** | 4,571 | 0.20 | 3 / 8 |
| **OpenAI gpt-6-luna** | **78.23%** | 3,810 | 0.00 | 0 / 0 |

Google’s average was **0.90 percentage points above Microsoft’s**. Microsoft’s average was **15.63 points above OpenAI’s**. This ordering held in every round and both answer orders.

Google and OpenAI selected exactly the same answer for each question across all five runs of a given ordering. That is the observed repeatability here: repeating the same request produced the same choice, whether it was correct or incorrect. It does not establish that either service will always behave deterministically on other requests or future runs.

Microsoft showed small variations: three questions received different answers across original-order runs, and eight did so across reversed-order runs.

Across all repeated responses, Google made **255 incorrect selections**, Microsoft **299**, and OpenAI **1,060**. These counts include repeated answers to the same questions, rather than that many distinct questions.

### Did the answer stay the same when A and B were swapped?

Repeating the same ordering and reversing the options test different things. For the reversal test, I checked whether each model selected the same **answer content** after it moved to the other letter. For example, choosing a sensor under A originally and that same sensor under B after reversal counts as the same answer.

Across five rounds, each model had 2,435 original–reversed question pairs:

| Model | Same answer content | Changed answer content | Same-answer rate |
|---|---:|---:|---:|
| Google gemini-decision-1 | 2,310 | 125 | 94.87% |
| Microsoft-Decision-1 | 2,366 | 69 | 97.17% |
| OpenAI gpt-6-luna | 1,995 | 440 | 81.93% |

Microsoft retained the same answer content most often, even though Google had the highest overall accuracy. Retaining an answer does not necessarily mean it was correct.

Google changed its answer on 25 of 487 questions in every round. OpenAI changed its answer on 88 in every round, while Microsoft changed between 12 and 17. Some changes corrected an error; others turned a correct answer into an incorrect one. For OpenAI, 49 answers went from correct to incorrect and 39 went from incorrect to correct in each round. Its net loss of ten correct answers therefore conceals 88 changed selections.

## 4. Performance by Asset Class

On reciprocating internal combustion engines, Microsoft and Google scored approximately 98.6–100%, while OpenAI scored 88.6%. All three reached 100% on aero gas turbines in the original order, though their reversed-order scores were lower.

**Steam turbines** were a lower-scoring category for Microsoft and Google. Microsoft scored 73.1% in the original order and 72.3% in the reversed order; Google scored 69.2% and 73.1%. OpenAI scored higher than both in this category, at 92.3% and 84.6%, despite its lower overall average.

For **electric generators**, OpenAI scored 59.7–61.1%, while Microsoft and Google scored approximately 90–93%. OpenAI also scored lower on **power transformers** (71.4–72.7%) and **pumps** (65.6–71.9%), where Microsoft and Google remained above 90%.

These differences show why an overall score can conceal variation between equipment categories.

## 5. Performance by Question Type

The questions test the sensor–failure relationship in three ways.

**Which sensor is relevant to a failure?** All three models answered the 11 questions correctly in the original order. In the reversed order, each answered 10 of 11 correctly, or 90.91%. Checking individual answers confirmed that all three missed the same question. This observation does not establish why they made that error.

**Which sensor is irrelevant to a failure?** Microsoft scored approximately 99.3% in the original order and 99.0% in the reversed order. Google scored 98.9% and 99.6%. OpenAI scored 96.3% and 94.1%.

**Which failure mode is irrelevant to a given sensor?** This category accounted for much of the overall difference. Google scored approximately 90.2% and 87.3%, Microsoft 87.0% and 86.6%, and OpenAI 55.6% and 54.1% in the original and reversed orders, respectively.

OpenAI therefore answered questions about irrelevant sensors more accurately than questions about irrelevant failure modes in this dataset.

## 6. Questions About Relevance and Irrelevance

“Polarity” is the distinction between questions asking for a relevant relationship and those asking for an irrelevant one. Because 476 of the 487 questions ask about irrelevance, these questions dominate the overall average.

| Model | Irrelevance questions: original | Irrelevance questions: reversed |
|---|---:|---:|
| Google gemini-decision-1 | 95.2% | 94.3% |
| Microsoft-Decision-1 | 94.0% | 93.7% |
| OpenAI gpt-6-luna | 78.8% | 76.9% |

The 11 relevance questions produced the same aggregate scores for all three models: 100% in the original order and 90.91% in the reversed order. This small group should be interpreted separately from the much larger set of irrelevance questions.

## 7. Operational Observations

All 14,610 responses could be scored. No model refused to answer or produced an invalid output. This means the answers had the required structure; it does not mean they were all correct.

Microsoft experienced 45 transport failures that were recovered through retries. OpenAI and Google recorded no operational failures. No controlled comparison of speed or throughput was made, and actual invoiced costs were unavailable.

## 8. Limitations and Scope

These findings are limited to this dataset and experiment parameters. The repeated runs describe consistency on the same questions; they do not create a larger set of independent engineering problems. No statistical significance test was performed.

Native API formats and service defaults differ by provider. The comparison therefore reflects the tested model-and-API configurations. It does not establish a general ranking of model families or performance in an operating plant.

## 9. Conclusion

On IBM FailureSensorIQ’s two-option subset, **Google’s gemini-decision-1 achieved 94.76% average accuracy**, followed by **Microsoft-Decision-1 at 93.86%** and **OpenAI’s gpt-6-luna at 78.23%**. Google and Microsoft performed well on this industrial knowledge task, although their advantage was not uniform across every equipment category. OpenAI scored higher on steam turbines.

Repeated runs showed stable behavior, but stability preserved errors too. Google and OpenAI repeated their choices across all five runs of each ordering, while Microsoft varied slightly. Reversing answer order also changed performance, including a shared error on one of the 11 relevance questions.

For practitioners, the useful lesson is to evaluate the exact model and API on the intended task, inspect results by question and equipment type, and distinguish repeatability from correctness.
