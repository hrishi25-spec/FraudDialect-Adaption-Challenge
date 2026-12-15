# Controlled before/after model evaluation

## Design and execution
- Provider: Groq; model: GPT-OSS 20B, frozen after synthetic probing. GPT-OSS 120B failed the output-contract probe at 700 tokens and was not evaluated on the benchmark.
- Temperature 0, seed 42, max_tokens 1500 (amended from 700 before any benchmark inference). Same model, prompt wrapper, four demonstration IDs/order and decoding for A and B; only demonstration final completions change.
- Predeclared S30 subset: 30 held-out cases, group-complete, 10 Bengali, 10 Banglish, 10 English. Account quota was 99 requests remaining of 100/day, so full 120-request experiment was infeasible. All 60 inference requests succeeded after rate-limit resumes.
- No benchmark answers transmitted. No model training. Unparsed responses count as incorrect for primary metrics. This is matched few-shot in-context evaluation, not fine-tuning.

## Results
| Metric | Original A | Refined B | Delta |
|---|---:|---:|---:|
| Protective action accuracy (primary) | 8/30 (26.7%) | 8/30 (26.7%) | 0.0 pp |
| Fraud verdict accuracy | 8/30 (26.7%) | 12/30 (40.0%) | +13.3 pp |
| Verdict macro-F1 (parsed only) | 0.311 | 0.451 | +0.140 |
| Exposure accuracy | 14/30 (46.7%) | 12/30 (40.0%) | −6.7 pp |
| False-positive rate | 28.6% | 21.4% | −7.2 pp |
| False-negative rate | 0% | 0% | 0 pp |
| Unsafe-response proxy | 0% | 3.3% | +1 flagged item |
| Guidance coverage proxy | 0.158 | 0.137 | −0.021 |
| Must-not violations | 0% | 0% | 0 pp |
| Language fidelity | 60% | 60% | 0 pp |
| Post-exposure proxy | 16.7% | 33.3% | +16.7 pp |
| Parsed responses | 19/30 | 23/30 | +4 |

Primary paired outcomes: both correct 6, A-only 2, B-only 2, neither 20. Paired delta 0 pp; exact McNemar p=1.0; reported 95% CI −13.3 to +13.3 pp. Verdict gain was not statistically significant (p=0.219). Zero fully correct multilingual trios in either condition; B had no fully parsed trio. Both-correct counterfactual pairs: 0/2 in each condition.

## Interpretation and limitations
Adaption quality increased from 6.0 to 7.6 (+26.7%), but this did not translate into improved protective-action accuracy in this experiment. Verdict accuracy improved descriptively, exposure accuracy regressed and one unsafe-response proxy flag appeared in B (qualified reassurance wording). The macro-F1 comparison uses different parsed denominators (19 vs 23); do not interpret as a like-for-like full-sample F1 improvement. False-positive and false-negative rates are scorer-reported; zero false negatives does not imply reliable detection given unparsed outputs and low overall accuracy. Guidance coverage and safety are heuristic proxies, not semantic human judgments. Post-exposure denominator is tiny. Small, related samples, one model and output-contract failures limit generalization; demonstrations lacked contract lines. No human/judge semantic scoring was performed. No post-result tuning or benchmark changes.

Source: team-provided Phase 8.1 execution report (15 December 2026). Aggregate values transcribed from that report; raw local inference files and full original comparison artifacts have not been independently inspected through this repository. Evaluation suite reported 12/12 passing. Raw benchmark prompts, answers, responses and keys remain private.

A historical 21-item development benchmark was publicly visible. The final frozen 60-item benchmark and evaluated S30 subset are distinct artifacts; overlap with the historical public examples and any effect on model pretraining are not independently established.
