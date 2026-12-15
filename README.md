# FraudDialect

**Understand. Intervene. Protect.**

A multilingual instruction dataset for context-aware financial fraud intervention in India, built by **Team Bear Coders** (Hrishi, Mayukh and Soham), IISER Bhopal, for the Adaption Dataset Challenge 2026.

## Why FraudDialect?

A suspicious message is not the same as a compromised account. Generic scam warnings can overlook urgent containment needs or unnecessarily alarm users in legitimate situations. FraudDialect teaches proportionate intervention in Bengali, Banglish (Romanized Bengali) and English, with explicit distinctions between fraud likelihood, exposure and protective action. It includes legitimate hard negatives, ambiguity, post-exposure scenarios, safety refusals, multilingual trios and counterfactual pairs.

## Results at a glance

| Metric | Before Adaption | After Adaption |
|---|---:|---:|
| Dataset quality score (Adaption) | 6.0/10 | 7.6/10 |
| Grade | C | B |
| Percentile | 12.2 | 11.8 |
| Training examples | 137 | 137 |
| Mean final response length (whitespace-separated words) | 48.2 | 209.1 |

**+26.7% relative improvement in the platform quality score (+1.6 points).** Adaption's checklist awarded 3,049/3,082 points (98.93%); 126 of 137 records achieved their maximum. These are platform quality measures, not fraud-detection accuracy or independently validated safety. The percentile declined by 0.4 points.

![Adaption quality comparison: 6.0 to 7.6](evidence/adaption/quality.webp)

## Dataset composition

| Split | Bengali | Banglish | English | Total |
|---|---:|---:|---:|---:|
| Training (both versions) | 46 | 45 | 46 | 137 |
| Frozen evaluation benchmark (private) | 20 | 20 | 20 | 60 |

The 197 distinct examples were independently reviewed by two human reviewers in two stages (788 review records). Guideline-based AI-assisted adjudication, 45 explicit human recovery decisions and final project-owner confirmations resolved the frozen baseline. Not every final label was independently human-validated. See [methodology](docs/METHODOLOGY.md) for provenance.

## Repository contents

| Path | Purpose |
|---|---|
| [`data/frauddialect_before_adaption.jsonl`](data/frauddialect_before_adaption.jsonl) | Frozen original training corpus, with metadata |
| [`data/frauddialect_after_adaption.jsonl`](data/frauddialect_after_adaption.jsonl) | Actual Adaption completions aligned to the same IDs; baseline metadata inherited |
| [`data/adaption_upload.jsonl`](data/adaption_upload.jsonl) | Original model-facing upload (messages only) |
| [`data/adaption_upload_row_mapping.json`](data/adaption_upload_row_mapping.json) | Stable row-to-ID mapping |
| [`docs/DATASET_CARD.md`](docs/DATASET_CARD.md) | Composition, intended use and limitations |
| [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Review, refinement and evaluation methodology |
| [`docs/RESULTS.md`](docs/RESULTS.md) | Platform results and interpretation |
| [`results/adaption_metrics.json`](results/adaption_metrics.json) | Machine-readable results |
| [`scripts/`](scripts/) | Reproducible alignment and pair verification |
| [`evidence/adaption/`](evidence/adaption/) | Platform-generated charts |
| [`docs/INDEPENDENT_EVALUATION.md`](docs/INDEPENDENT_EVALUATION.md) | Executed S30 matched evaluation and limitations |
| [`demo/`](demo/) | Offline comparison viewer and walkthrough |
| [`CITATION.cff`](CITATION.cff) | Research citation metadata |

## Reproduce the alignment checks

Python 3.11+ (standard library only):

```bash
python3 scripts/verify_release.py
python3 -m unittest discover -s tests -v
```

The untouched raw Adaption export and frozen benchmark are held privately by the team. Authorized reviewers can reproduce alignment with `python3 scripts/align_export.py --raw /path/to/raw_export.jsonl --out /path/to/new_aligned.jsonl`. The script refuses to overwrite an existing file. The release retains the actual refined text without manual rewriting. Benchmark material must not be used for training or refinement.

## Independent evaluation — completed

GPT-OSS 20B via Groq; predeclared S30 group-complete held-out subset (10 per language), 60/60 successful inference requests. The same four-shot demonstrations, model, prompt wrapper and decoding settings were used; only the demonstration completions changed. No model training.

| Metric | Before A | After B |
|---|---:|---:|
| **Protective action accuracy (primary)** | **8/30 (26.7%)** | **8/30 (26.7%)** |
| Fraud verdict accuracy | 8/30 (26.7%) | 12/30 (40.0%) |
| Exposure accuracy | 14/30 (46.7%) | 12/30 (40.0%) |
| Output parsing success | 19/30 | 23/30 |
| Unsafe-response proxy | 0/30 | 1/30 |

Primary paired difference 0 pp (McNemar p=1.0; reported 95% CI −13.3 to +13.3 pp). Verdict accuracy improved descriptively (+13.3 pp; p=0.219, not significant). Exposure accuracy declined. Platform quality improvement did not translate into a primary model-accuracy improvement. Small sample, output-contract failures and heuristic scoring limit conclusions. [Full evaluation report](docs/INDEPENDENT_EVALUATION.md) · [JSON](results/independent_evaluation.json) · [CSV](results/independent_evaluation.csv).

## Demonstration

[Written multilingual walkthrough](demo/README.md) · [Interactive comparison viewer](demo/index.html). Download the repository ZIP, extract it and open `demo/index.html` in a browser. Load the two JSONL files from `data/` to explore all 137 matched records. No network calls, API credentials or inference are required. A narrated walkthrough has been prepared separately; it is not yet hosted in this repository.

## Responsible use

Research and fraud-prevention assistance only; not a substitute for banks, law enforcement or professional advice. The data contains synthetic fraud scenarios and defensive refusal examples. It is not a production-certified detection system. See the dataset card for known limitations. The component-specific license scope is described below.

**Independent release checks:** both training versions have zero validator errors; warnings increased from 31 to 68 after adaptation. The public-package test run discovered 106 tests: 102 passed, four skipped because legacy datasets are intentionally absent. These checks do not establish semantic safety. See the [validation summary](results/validation_summary.json).

## License and attribution

Team-approved dual licensing:

- **Software:** [MIT License](LICENSE) for team-owned code and associated software documentation.
- **Original dataset:** [CC BY 4.0 International](data/LICENSE.md) for team-owned original training records, upload and mapping.
- **Adaption-refined dataset:** CC BY 4.0 covers retained original team material; redistribution and sublicensing rights for the new Adaption-generated completions have not been verified. No blanket grant for the refined dataset is asserted pending that verification.

See [NOTICE.md](NOTICE.md) for exclusions, third-party rights and attribution. Cite Team Bear Coders (2026) using [CITATION.cff](CITATION.cff).

## Release integrity and disclosure

This clean release supersedes the historical development tree for submission purposes. A historical 21-case benchmark was publicly visible in the development repository; the final 60-case benchmark is a distinct frozen set, but overlap with the historical public examples has not been independently ruled out. The public release omits the historical and final benchmark keys and private reviewer packets. See [release notes](docs/RELEASE_NOTES.md) and [security policy](SECURITY.md).
