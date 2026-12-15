# Dataset card — FraudDialect

**Release:** frozen Phase 6.13 baseline and aligned Phase 7 Adaption export (15 December 2026).

## Scope and schema

137 paired training conversations; a separate 60-item held-out benchmark remains private. Each training record has a stable ID, 15 additional schema-v3 fields (including `messages`), a language tag, fraud domain, likelihood, exposure state, verdict, protective-action tier and guidance references where applicable. Only `messages` was uploaded to Adaption. The after dataset preserves the baseline metadata as intended scenario labels, not as a fresh verification of the refined response.

| Language | Training | Benchmark |
|---|---:|---:|
| Bengali | 46 | 20 |
| Banglish | 45 | 20 |
| English | 46 | 20 |

Training includes 11 complete multilingual trios, 10 counterfactual pairs and 12 multi-turn examples. Benchmark includes six trios and six pairs; two tier-stable pairs are excluded from tier-change measurement.

## Quality and provenance

Two reviewers per item provided blind annotation and quality assessment (394 each). The original annotations were retained. A documented AI-assisted adjudication resolved disagreements, followed by 45 explicit human recovery decisions and eight project-owner confirmation items (one documented alternative applied). The final baseline is not fully independently human-validated. The Phase 6 report records zero validator errors, 31 training warnings and 11 benchmark warnings, with no detected overlap between 82 training and 42 benchmark scenario families. This is a family-map/heuristic check, not proof of semantic independence. 140 Phase 6 regression tests were reported passed.

## Intended use and limitations

Intended for research, instruction adaptation and multilingual fraud-prevention assistance in an Indian context. Not intended for criminal facilitation, definitive fraud determination, financial advice or autonomous emergency decisions. The examples are a curated dataset, not a representative population sample. Language and scenario groups are small; related examples are not independent observations. The platform misclassified some language formats (including Polish), so use the project language tags for distribution reporting. Platform checklist results are not a human or independent safety audit. Refined completions are much longer on average and require semantic review. The frozen 60-item benchmark was evaluated on a limited 30-item subset; see the executed downstream evaluation below.

Official source references and claim limits are documented in [guidance sources v1](guidance_sources.md) and [v2 policy](guidance_sources_v2.md). Pending sources are not treated as verified. The team-approved original corpus, upload and mapping are licensed under CC BY 4.0 to the extent of team-held rights. Retained original material in the refined corpus has the same license; redistribution/sublicensing rights for newly generated Adaption completions remain unverified. See [dataset license](../data/LICENSE.md) and [notice](../NOTICE.md).

## Frozen training distribution (computed from the released baseline)

**fraud_domain:** banking: 34 · courier: 12 · employment: 16 · government: 17 · investment: 11 · other: 18 · refusal: 10 · upi_payment: 19

**risk:** None: 10 · high: 80 · low: 30 · uncertain: 17

**exposure_state:** E0: 101 · E1: 10 · E2: 15 · E3: 11

**verdict:** likely_legit: 30 · likely_scam: 15 · refuse: 10 · scam: 65 · uncertain_verify: 17

**action_tier:** block_and_report: 41 · contain_and_report: 7 · decline_and_redirect: 10 · do_not_proceed: 1 · emergency_bank_report: 26 · no_action: 30 · verify_first: 22

**example_type:** classify: 25 · counterfactual: 20 · cross_language: 33 · hard_negative: 17 · multi_turn: 12 · post_exposure: 20 · refusal: 10


**After-refinement checks:** structural validator: zero errors and 68 warnings, versus 31 before. Five Banglish rows received script-drift flags. Other flagged claims and protective actions require review; the after dataset is the measured raw refinement aligned to the baseline, not a subsequently corrected version.

## Executed downstream evaluation

The S30 matched few-shot experiment has been completed: unchanged protective-action accuracy (26.7% in both conditions), descriptive verdict-accuracy gain (+13.3 pp, not significant), exposure regression (−6.7 pp), and more parsed responses after refinement. No fine-tuning or semantic human/judge scoring was performed. See [independent evaluation](INDEPENDENT_EVALUATION.md). Historical public benchmark exposure is documented in the methodology; contamination overlap has not been independently resolved.
