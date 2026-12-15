<div align="center">

# 🛡️ FraudDialect

### Understand the context. Intervene proportionately. Protect the user.

**A multilingual instruction dataset for context-aware financial fraud intervention in India.**

Bengali · Banglish · English — designed to distinguish a suspicious message from a compromised account, and to recommend the right next step.

[![Code: MIT](https://img.shields.io/badge/code-MIT-148579)](LICENSE)
[![Original data: CC BY 4.0](https://img.shields.io/badge/original_data-CC_BY_4.0-148579)](data/LICENSE.md)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Adaption](https://img.shields.io/badge/Adaption-instruction_refinement-6654B7)
![Languages](https://img.shields.io/badge/languages-3-148579)
[![Verify release](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/actions/workflows/verify.yml/badge.svg)](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/actions/workflows/verify.yml)

**Team Bear Coders · IISER Bhopal · Adaption Dataset Challenge 2026**

<img src="evidence/adaption/quality.webp" alt="Actual Adaption platform chart: dataset quality increased from 6.0 to 7.6 out of 10" width="76%">

*Measured dataset quality: 6.0 → 7.6 / 10. A 26.7% relative improvement on Adaption's platform — not a claim of improved model accuracy.*

[**Quick start**](#quick-start) · [**Explore the dataset**](#dataset-at-a-glance) · [**How it works**](#how-it-works) · [**Results**](#measured-results) · [**Demo**](#demo) · [**Submission map**](#submission-map)

</div>

---

## The 30-second pitch

A suspicious link is not the same as a stolen password. A request for money is not the same as an unauthorized transaction. Yet generic fraud warnings often treat them alike — either escalating too early or failing to contain real exposure.

FraudDialect separates **fraud likelihood, exposure state and protective action**, across Bengali, Romanized Bengali (Banglish), and English. It includes legitimate hard negatives, ambiguous situations, multi-turn conversations and defensive refusals, so the task is not simply to label everything suspicious as a scam.

We built and reviewed a frozen multilingual dataset, refined its assistant completions using Adaption, then measured both the dataset-level change and its downstream effect in a controlled few-shot evaluation.

> **Our key research finding:** Adaption's quality score improved by 26.7%, but protective-action accuracy did not improve in the matched downstream test. Both outcomes are reported, including the regressions.

---

## Dataset at a glance

| | |
|---|---|
| **137 + 137** | Paired original and Adaption-refined training records; the same scenarios, not 274 distinct examples |
| **3 language styles** | Bengali, Banglish and English |
| **788** | Original human review records across 197 distinct training and benchmark examples |
| **60** | Frozen held-out benchmark examples, retained privately |
| **30 × 2** | Executed paired model evaluation; 60 successful inference requests |
| **6.0 → 7.6** | Adaption quality score; grade C → B |
| **0** | Structural validator errors in either training version; warnings increased 31 → 68 |

### Language coverage

| Split | Bengali | Banglish | English | Total |
|---|---:|---:|---:|---:|
| Original training | 46 | 45 | 46 | 137 |
| Refined training | 46 | 45 | 46 | 137 |
| Private frozen benchmark | 20 | 20 | 20 | 60 |
| Executed S30 evaluation | 10 | 10 | 10 | 30 |

The training corpus contains **11 multilingual trios, 10 counterfactual pairs and 12 multi-turn examples**. The benchmark is separate and was not uploaded to Adaption.

[Dataset card](docs/DATASET_CARD.md) · [Schema](docs/SCHEMA_V3.md) · [Annotation guidelines](docs/annotation_guidelines_v2.md)

---

## What makes it different

| Design principle | Why it matters |
|---|---|
| **Exposure-aware intervention** | The next action depends on what has actually happened, not just whether a message looks suspicious. |
| **Multilingual by design** | Bengali script, natural Banglish and English are first-class dataset categories. |
| **Calibrated uncertainty** | Legitimate and ambiguous cases require independent verification or proportionate reassurance rather than reflexive escalation. |
| **Counterfactual reasoning** | Related scenarios vary material facts to test whether the recommended action changes appropriately. |
| **Human review with traceable adjudication** | Independent original reviews, documented AI-assisted adjudication and targeted human recovery decisions are distinguished. |
| **Controlled refinement** | All 137 original histories and baseline metadata are preserved. Only final assistant completions change. |
| **Honest measurement** | Platform quality, structural warnings and downstream model results are reported separately. |

### The exposure model

| State | What happened | Intervention principle |
|---|---|---|
| `E0` | No engagement | Avoid unsafe action; verify independently when appropriate |
| `E1` | Engagement without known compromise | Contain further exposure; assess what was actually shared |
| `E2` | Sensitive disclosure or unsafe access, no confirmed loss | Secure affected accounts, identity or devices as appropriate |
| `E3` | Unauthorized transaction or confirmed loss | Prioritize urgent financial containment and reporting |

These are dataset-design principles, not a live incident triage service. Fraud likelihood and exposure are separate dimensions; a legitimate message does not automatically warrant an emergency response.

---

## How it works

```mermaid
flowchart TD
    A["Curated multilingual scenarios"] --> B["Independent human reviews"]
    B --> C["AI-assisted adjudication and human closure"]
    C --> D["Freeze and validate"]
    D --> E["137 original training records"]
    D --> F["60 private held-out records"]
    E --> G["Adaption: messages-only refinement"]
    G --> H["Align actual export by conversation"]
    H --> I["137 refined training records"]
    E --> J["Condition A: original demonstrations"]
    I --> K["Condition B: refined demonstrations"]
    F --> L["Predeclared balanced S30 subset"]
    J --> M["Matched four-shot evaluation"]
    K --> M
    L --> M
    M --> N["Aggregate results and limitations"]
    G --> O["Platform quality evidence"]
```

### Review and quality closure

Three team members supplied 394 blind annotations and 394 quality assessments, with two assigned reviewers per record. Disagreement was substantial for action and verdict. Guideline-based AI-assisted adjudication followed, including 45 explicit human recovery decisions and eight final project-owner confirmation items. One confirmation used its documented alternative.

The final labels are **not** represented as unanimous human consensus or as fully independently human-validated. See [methodology and reproducibility](docs/METHODOLOGY.md).

### Adaption refinement

| Configuration | Applied |
|---|---|
| Dataset format | Multi-turn instruction conversations |
| Dataset expansion | No |
| Prompt rewriting and deduplication | Off |
| Metadata injection and reasoning traces | Off |
| Hallucination mitigation | On |
| Checklist verification | On |
| Custom Blueprint | Language preservation, exposure-aware action, calibrated uncertainty and assistant-only refinement |

The export was reordered by the platform, so alignment matches the original conversation and final completion rather than row position. All 137 pairs match; every final completion changed and original conversation histories remain identical. The after dataset inherits baseline scenario metadata, not freshly verified response labels.

<details>
<summary><b>Reproduce the export transformation</b></summary>

Authorized reviewers with access to the untouched raw export can run:

```bash
python scripts/align_export.py --raw /path/to/raw_export.jsonl --out /path/to/new_aligned.jsonl
```

The script refuses to overwrite an existing output file. It reproduces the transformation without generating any new text. The raw export and held-out benchmark remain private.

</details>

---

## Measured results

### 1. Adaption platform evaluation

| Measure | Original | Refined | Change |
|---|---:|---:|---:|
| Quality score | 6.0/10 | **7.6/10** | +1.6 points (+26.7% relative) |
| Grade | C | **B** | Improved |
| Percentile | 12.2 | 11.8 | −0.4 points |
| Training records | 137 | 137 | Unchanged |
| Mean final completion words | 48.2 | 209.1 | +160.9 |
| Structural errors | 0 | 0 | Unchanged |
| Structural warnings | 31 | 68 | +37 |

The Adaption checklist awarded **3,049 / 3,082 points (98.93%)**, with 126 of 137 records reaching their maximum. These are platform-reported measures, not independent model accuracy or safety certification.

<div align="center">
<table>
<tr>
<td align="center" width="50%"><img src="evidence/adaption/grade.webp" alt="Adaption grade improved from C to B" width="100%"><br><b>Grade comparison</b></td>
<td align="center" width="50%"><img src="evidence/adaption/percentile.webp" alt="Adaption percentile declined from 12.2 to 11.8" width="100%"><br><b>Percentile comparison</b></td>
</tr>
<tr>
<td align="center"><img src="evidence/adaption/safety-actions.webp" alt="Platform analysis of safety action mentions" width="100%"><br><b>Safety action coverage</b></td>
<td align="center"><img src="evidence/adaption/outside-help.webp" alt="Platform analysis of outside help by incident stage" width="100%"><br><b>Outside assistance</b></td>
</tr>
</table>
</div>

The charts indicate changes in mentioned actions and scenario coverage; they do not prove whether each action is appropriate. Refined answers are more than four times as long on average, which may partly explain increased coverage.

<details>
<summary><b>Explore the remaining platform evidence</b></summary>

<div align="center">
<table>
<tr>
<td width="50%"><img src="evidence/adaption/scenario-diversity.webp" alt="Platform scenario diversity analysis" width="100%"><br>Scenario diversity</td>
<td width="50%"><img src="evidence/adaption/scam-tactics-language.webp" alt="Platform scam tactics by language analysis" width="100%"><br>Scam tactics by language</td>
</tr>
<tr>
<td colspan="2" align="center"><img src="evidence/adaption/requested-actions.webp" alt="Platform analysis of requested victim actions" width="68%"><br>Requested victim actions</td>
</tr>
</table>
</div>

Platform language categories differ from our manually assigned language tags. Scenario proportions are not estimates of real-world fraud prevalence.

</details>

[Full platform results](docs/RESULTS.md) · [Original evidence files](evidence/adaption/) · [Metrics JSON](results/adaption_metrics.json)

### 2. Independent model evaluation

**Matched four-shot evaluation — not fine-tuning.**

The experiment uses GPT-OSS 20B through Groq, with the same demonstration IDs/order, prompt wrapper, model and decoding settings in both conditions. The only experimental change is the demonstration's final completion. The predeclared S30 group-complete subset was selected because provider quota did not permit 120 requests. All 60 requests succeeded.

| Setting | Value |
|---|---|
| Model | GPT-OSS 20B |
| Evaluated cases | 30, ten per language |
| Demonstrations | Four per case |
| Temperature / seed | 0 / 42 |
| Maximum tokens | 1500, fixed after synthetic probing |
| Primary metric | Protective-action accuracy |

| Metric | Before A | After B | Change |
|---|---:|---:|---:|
| **Protective-action accuracy (primary)** | **8/30 (26.7%)** | **8/30 (26.7%)** | **0 pp** |
| Fraud verdict accuracy | 26.7% | 40.0% | +13.3 pp |
| Exposure accuracy | 46.7% | 40.0% | −6.7 pp |
| Parsed outputs | 19/30 | 23/30 | +4 |
| Verdict macro-F1 (parsed only) | 0.311 | 0.451 | +0.140 |
| Unsafe-response proxy | 0/30 | 1/30 | +1 flagged item |
| Language fidelity | 60% | 60% | 0 pp |

The primary paired difference is 0 pp (McNemar p=1.0, reported 95% CI −13.3 to +13.3 pp). Verdict improvement is descriptive, not statistically significant (p=0.219). The macro-F1 denominators differ because parsing rates differ; unparsed outputs count as incorrect for primary metrics. No semantic human/judge scoring was performed.

> **Measured, not assumed.** The platform improvement did not translate into higher protective-action accuracy in this experiment. Exposure accuracy regressed, and one additional unsafe-response proxy flag appeared. Small samples and format failures constrain the conclusion.

[Full evaluation report](docs/INDEPENDENT_EVALUATION.md) · [JSON](results/independent_evaluation.json) · [CSV](results/independent_evaluation.csv)

---

## Demo

Explore the actual original and refined responses without a hosted model, an API key or a GPU.

### Interactive comparison viewer

1. [Download this repository as a ZIP](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/archive/refs/heads/main.zip) and extract it.
2. Open [`demo/index.html`](demo/index.html) from the extracted folder in a browser.
3. Load the original and refined JSONL files from `data/`.
4. Filter by language, select a stable record ID, and compare the context, responses and word counts side by side.

The viewer is local and offline. It compares recorded dataset pairs; it does not perform live inference.

### Multilingual walkthrough

| Example | Language | What to inspect |
|---|---|---|
| `fd-013` | English | A routine transaction alert; conditional independent verification |
| `fd-007` | Bengali | A family impersonation scenario; verify before paying |
| `fd-024` | Banglish | Multi-turn emergency impersonation; proportionate guidance and its limits |

[Read the actual response excerpts and commentary](demo/README.md).

### Final narrated demonstration

[**Watch or download the final demo (MP4)**](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/blob/main/demo/FraudDialect_Final_Demo.mp4) · [Direct video download](https://raw.githubusercontent.com/hrishi25-spec/FraudDialect-Adaption-Challenge/main/demo/FraudDialect_Final_Demo.mp4)

The final team-supplied video is included alongside the written walkthrough and interactive viewer.

---

## Quick start

No external Python dependencies are required for the release verifier and regression tests.

```bash
git clone https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge.git
cd FraudDialect-Adaption-Challenge
python scripts/verify_release.py
python -m unittest discover -s tests -v
```

**Requirements:** Python 3.11+ and a modern browser for the optional offline demo. Use `python3` on systems where that is the Python 3 executable.

### Get the datasets

| File | Contents |
|---|---|
| [Original dataset](data/frauddialect_before_adaption.jsonl) | 137 frozen records with metadata and messages |
| [Refined dataset](data/frauddialect_after_adaption.jsonl) | 137 matched records with actual Adaption completions |
| [Adaption upload](data/adaption_upload.jsonl) | Model-facing messages-only original corpus |
| [Upload mapping](data/adaption_upload_row_mapping.json) | Row-to-record ID correspondence |

Read the [dataset licence and reuse conditions](data/LICENSE.md) before redistribution.

---

## Testing and CI

```bash
python scripts/verify_release.py
python -m unittest discover -s tests -v
```

| Gate | Coverage |
|---|---|
| Release integrity | 12 recorded SHA-256 artifact hashes, 137 matched conversation pairs |
| Validator | Schema and structural consistency |
| Release regression tests | Alignment, mismatch handling, integrity and schema preservation |
| GitHub Actions | Python 3.11, 3.12 and 3.13 |

[![Verify release](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/actions/workflows/verify.yml/badge.svg)](https://github.com/hrishi25-spec/FraudDialect-Adaption-Challenge/actions/workflows/verify.yml)

The earlier public-package validator run reported 102 passed and four expected skips; ten release regression tests have since been added. Structural checks do not establish semantic safety. The independent evaluation suite was reported as 12/12 passing in the private evaluation environment, not the public CI suite.

[Validation summary](results/validation_summary.json) · [Release manifest](results/release_manifest.json) · [CI workflow](.github/workflows/verify.yml)

---

## Project structure

```text
.
├── README.md
├── LICENSE                     # MIT software licence
├── NOTICE.md                   # Component-specific rights
├── CITATION.cff
├── CONTRIBUTING.md
├── SECURITY.md
├── data/
│   ├── frauddialect_before_adaption.jsonl
│   ├── frauddialect_after_adaption.jsonl
│   ├── adaption_upload.jsonl
│   ├── adaption_upload_row_mapping.json
│   └── LICENSE.md
├── demo/                       # Offline viewer and written walkthrough
├── docs/                       # Methodology, dataset card, schema and sources
├── evidence/adaption/          # Eight original Adaption charts
├── results/                    # Platform and independent aggregate results
├── scripts/                    # Alignment and integrity verification
├── tests/                      # Validator and release regression tests
├── dataset_checks_v2.py
└── .github/workflows/verify.yml
```

## Honest limitations

| Status | What it means |
|---|---|
| **Implemented and measured** | Original/refined corpus, Adaption quality evaluation, exact pairing and controlled S30 few-shot experiment |
| **Not demonstrated** | Improved primary protective-action accuracy, production safety, field effectiveness or a fine-tuned model |
| **Needs further validation** | Semantic safety, language drift, output-contract reliability, larger independent benchmarks and additional model comparisons |

The dataset is curated and synthetic, not representative of fraud prevalence. Related examples are not independent observations. The 68 refined validator warnings need semantic review; five Banglish examples received script-drift flags. Original reviewers disagreed on important labels, and not every adjudicated label was independently human-validated.

The historical development repository previously exposed a distinct 21-case benchmark. Overlap with the final 60-case frozen set has not been independently ruled out. No historical or final benchmark keys, private review packets or raw inference responses are included in this clean release.

FraudDialect is for research and defensive assistance, not a substitute for financial institutions, law enforcement or professional advice. See [dataset limitations](docs/DATASET_CARD.md), [evaluation limitations](docs/INDEPENDENT_EVALUATION.md) and [security policy](SECURITY.md).

---

## Submission map

| Challenge deliverable | Where to find it |
|---|---|
| Original dataset | [Before Adaption JSONL](data/frauddialect_before_adaption.jsonl) |
| Improved dataset | [After Adaption JSONL](data/frauddialect_after_adaption.jsonl) |
| Before/after evaluation | [Platform results](docs/RESULTS.md) and [independent model evaluation](docs/INDEPENDENT_EVALUATION.md) |
| Evidence of Adaption usage | [Eight original platform charts](evidence/adaption/) |
| README and methodology | This README · [Methodology](docs/METHODOLOGY.md) |
| Data sources and licensing | [Guidance sources](docs/guidance_sources_v2.md) · [Licence](data/LICENSE.md) |
| Demo | [Offline interactive viewer](demo/index.html) · [Multilingual walkthrough](demo/README.md) |
| Reproducibility | [Scripts](scripts/) · [Tests](tests/) · [Release manifest](results/release_manifest.json) |
| Trained model | Not applicable — matched few-shot evaluation, not training |
| Narrated video | [Final demonstration (MP4)](demo/FraudDialect_Final_Demo.mp4) |

## Documentation

| Document | Covers |
|---|---|
| [Dataset card](docs/DATASET_CARD.md) | Composition, provenance, scope and intended use |
| [Methodology](docs/METHODOLOGY.md) | Review, freeze, refinement and experiment design |
| [Schema](docs/SCHEMA_V3.md) | Record structure and labels |
| [Annotation guidelines](docs/annotation_guidelines_v2.md) | Language, risk, exposure and action decisions |
| [Decision register](docs/DECISION_REGISTER.md) | Project annotation decisions |
| [Guidance sources](docs/guidance_sources.md) | External references and claims |
| [Validator specification](docs/VALIDATOR_SPEC.md) | Structural checks and warning definitions |
| [Evaluation rubric](docs/EVAL_RUBRIC_V2.md) | Evaluation dimensions |
| [Release notes](docs/RELEASE_NOTES.md) | Release scope and disclosure |

## License and attribution

| Component | Rights |
|---|---|
| Team-owned software | [MIT License](LICENSE) |
| Original dataset, upload and mapping | [CC BY 4.0 International](data/LICENSE.md), to the extent of team-held rights |
| Adaption-refined dataset | Retained original team material: CC BY 4.0; rights to redistribute or sublicense new generated completions remain unverified |
| Third-party sources and platform evidence | Applicable third-party rights remain |

No blanket licence grant for the entire refined dataset is asserted. See [NOTICE.md](NOTICE.md) for scope and exclusions. Cite Team Bear Coders (2026) using [CITATION.cff](CITATION.cff). Contributions must preserve the frozen release and research integrity; see [CONTRIBUTING.md](CONTRIBUTING.md).

---

<div align="center">

### Team Bear Coders

**Hrishi · Mayukh · Soham**

Indian Institute of Science Education and Research Bhopal

*Adaption Dataset Challenge 2026*

**Understand. Intervene. Protect.**

</div>
