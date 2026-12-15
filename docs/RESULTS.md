# Measured results — Adaption refinement

## Platform evaluation

| Metric | Original | Adapted | Change |
|---|---:|---:|---:|
| Quality score | 6.0 | 7.6 | +1.6 (+26.7% relative) |
| Grade | C | B | Improved |
| Percentile | 12.2 | 11.8 | −0.4 |
| Training rows | 137 | 137 | 0 |
| Mean final completion words | 48.2 | 209.1 | +160.9 |

![Adaption platform quality score](../evidence/adaption/quality.webp)

![Grade](../evidence/adaption/grade.webp)

![Percentile](../evidence/adaption/percentile.webp)

## Protective guidance coverage

![Safety actions mentioned in original and refined responses](../evidence/adaption/safety-actions.webp)

The platform chart shows more frequent mentions of each of eight protective actions after adaptation. Independent verification and contact with official institutions exhibit prominent increases. Frequency is not appropriateness: blanket escalation can be harmful, and the refined replies are substantially longer.

![Outside assistance by incident stage](../evidence/adaption/outside-help.webp)

The platform chart reports 100% outside-help recommendations for exposed details/account access and confirmed-loss/unauthorized-activity categories. The chart does not establish correct assistance type, exact subgroup sizes or independent model performance.

## Dataset characterization

- [Scenario diversity](../evidence/adaption/scenario-diversity.webp)
- [Scam tactics by language format](../evidence/adaption/scam-tactics-language.webp)
- [Requested victim actions](../evidence/adaption/requested-actions.webp)

These are platform-generated descriptive charts, not population prevalence estimates. Language groupings differ from the project's explicit tags.

## Export verification

Direct comparison: 137/137 rows matched by original full conversation, all original contexts retained, 137 final completions changed, all 137 enhanced prompts null. Checklist totals 3,049/3,082 (98.93%) with 126 perfect-scoring records. The checklist is the platform's assessment, not a separate human or independent safety certification.

## Independent model evaluation

**Completed.** The predeclared S30 subset was evaluated with GPT-OSS 20B under matched four-shot conditions: 60/60 successful requests. Primary protective-action accuracy was unchanged (8/30 each; McNemar p=1.0, reported 95% CI ±13.3 pp). Verdict accuracy increased from 26.7% to 40.0% (p=0.219); exposure accuracy declined from 46.7% to 40.0%. One additional unsafe-response proxy flag appeared. See [full independent evaluation](INDEPENDENT_EVALUATION.md) and [machine-readable aggregates](../results/independent_evaluation.json). These model-level results are distinct from the platform quality score.

## Independent structural validator check

The bundled validator returned 0 errors for both training datasets. Warnings increased from 31 to 68 (37 additional flags). New flags include five Banglish rows containing substantial Bengali script (W009/W014 overlap), possible false reassurance (2), URL checks (9), possible credential requests (3), and possible recovery promises (2). Some URL and sensitive-credential flags may reflect formatting or negation; individual semantic verification is still required. Do not alter the actual Condition B to suppress warnings or select based on benchmark results. Review these cases before deployment or unrestricted public reuse. The aggregate warning breakdown is in `results/validation_summary.json`.
