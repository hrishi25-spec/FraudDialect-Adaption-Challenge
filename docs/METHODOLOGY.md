# Methodology and reproducibility

## 1. Design

The dataset separates fraud likelihood from exposure severity and intervention. It covers E0 (no engagement), E1 (engagement without known compromise), E2 (sensitive disclosure or unsafe access without confirmed loss) and E3 (unauthorized financial transaction or confirmed loss). Suspicious link clicks alone are not treated as disclosure. Legitimate and ambiguous cases require proportionate guidance. Cross-language trios test equivalent guidance; counterfactual pairs vary material facts.

## 2. Human review and quality closure

Three team members completed 788 original independent human reviews across 197 examples: two assigned reviewers per item, with 394 blind annotations and 394 quality assessments. Original pre-adjudication agreement was computed by reviewer pair, not pooled kappa. Disagreement was substantial for protective action and verdict, so the final labels should not be described as unanimous human consensus. The team authorized guideline-based automated AI-assisted adjudication; 45 previously excluded items subsequently underwent explicit human recovery review, and the project owner approved eight final confirmation items. One proposal used its documented alternative. All original records and audit logs are preserved privately; full human verification of final labels was not performed.

## 3. Baseline freeze and separation

The final training set (137 rows) and independent evaluation benchmark (60 rows) were frozen before refinement. The family map reports 82 training and 42 benchmark families with no cross-track overlap. No benchmark row was uploaded. Structural validation does not establish semantic correctness. Remaining warnings are documented in the private master project.

## 4. Adaption run

Instruction dataset; `messages` mapped as multi-turn chat. No expansion, prompt rephrasing, deduplication, metadata injection, reasoning traces or House Special. Hallucination mitigation and checklist verification enabled. Custom Blueprint enforced language preservation, exposure-aware safety, calibrated uncertainty, proportionate responses and assistant-completion-only refinement. The actual export contains `original_prompt`, `original_completion`, `enhanced_prompt` (null for all rows) and `enhanced_completion`, plus checklist fields. Original full conversations were used as unique matching keys because export order changed. Only final assistant text is replaced in the aligned version; no new model-facing labels are injected. The raw export is preserved privately. The released alignment script reproduces this transformation without generating any text.

## 5. Independent evaluation design and execution

Condition A uses original demonstration completions; condition B uses the matched actual Adaption completions. The full design used 60 frozen benchmark scenarios; the predeclared group-complete S30 subset was selected by available provider quota before observing benchmark results. Four training demonstrations per item, identical IDs/order, model version, prompt wrapper, decoding and scoring were held fixed across conditions. The planned primary metric is protective action accuracy; secondary metrics include verdict accuracy/macro-F1, exposure accuracy, cross-language correctness and counterfactual sensitivity. Do not count two intentionally tier-stable pairs toward tier-change sensitivity. Safety and semantic guidance need more than keyword scoring. Report raw counts, denominators, paired improvements and regressions. Benchmark prompts and keys remain private; only aggregate results may be released. The experiment is in-context learning, not fine-tuning. The executed experiment used GPT-OSS 20B via Groq (temperature 0, seed 42, max_tokens 1500; the token-budget amendment was made during synthetic probing, before benchmark inference). All 60 requests succeeded. See [reported results](INDEPENDENT_EVALUATION.md). The historical 21-item development benchmark was previously public; overlap with the distinct final benchmark has not been independently ruled out.

## 6. Publication boundaries

Release training data, aggregate reports, source policy, code and platform evidence only after team approval. Do not publish the final held-out data, answer keys, raw reviewer decisions, private evaluation responses, account verification documents, secrets or full handoff archive. Historical development artifacts are not authoritative final datasets. Keep the raw export and master project unchanged for audit.
