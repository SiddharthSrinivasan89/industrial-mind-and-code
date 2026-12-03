# IMC-EXP-024 — Auto Ontology for plant downtime reporting

This completed experiment compared plain-text search and NVIDIA Auto Ontology on
240 held-out questions across 60 synthetic two-plant scenarios. The two conditions
used the same business facts, GPT-6.2 Sol, and a shared read-only PostgreSQL tool.
A separate [unnumbered pilot](../two-plant-downtime/) supplied the full rule set to
both conditions.

| Expected response | Plain text | Auto Ontology |
| --- | ---: | ---: |
| All questions | 231/240 | 234/240 |
| Numeric SQL results | 203/210 | 204/210 |
| Clarification | 10/10 | 10/10 |
| Unavailable with the correct site and week | 18/20 | 20/20 |

The paired difference was +1.25 percentage points for Auto Ontology, with a 95%
confidence interval of −2.08 to +4.58 points after accounting for the grouping by
plant pair. The comparison did not establish an overall accuracy advantage.
The conditions tied on the 192 questions based on model-drafted scenarios.
The net difference came from the subset built from fixed templates.

On two questions, Auto Ontology found the relevant site policy and schedule
that plain-text search missed. Both approaches recognized that the requested
figure was unavailable. Auto Ontology correctly identified the affected site
and week in both cases.

[Published article](https://www.industrialmindandcode.ai/blog/auto-ontology-plant-downtime.html)
· [Experiment registration](REGISTRATION.json)
