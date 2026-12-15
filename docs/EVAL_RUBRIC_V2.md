# FraudDialect — Evaluation Plan v2

**Status:** Proposed successor to `EVAL_RUBRIC.md` (v1, frozen) · **Team:** Team Bear Coders · **Date:** 2026-12-13
**Companions:** `dataset_checks_v2.py` (validator), `VALIDATOR_USAGE.md`, `annotation_guidelines_v2.md`, `SCHEMA_V3.md`

**What changed from v1.** Reproduction now uses `dataset_checks_v2.py`. The plan explicitly separates three evaluation layers that v1 mixed. Cross-language, counterfactual and post-exposure scoring are corrected so that agreement alone can never count as success.

## 0. Three separate layers — never substitute one for another

| Layer | Question | Method | Output |
|---|---|---|---|
| **A. Structural dataset validation** | Is the file well-formed and internally consistent? | `dataset_checks_v2.py` (automated) | Errors/warnings, JSON report |
| **B. Human dataset quality assessment** | Is the content accurate, natural, safe and pedagogically right? | Dual annotation, blind scoring, κ (§2, §3) | Per-item 0–2 scores, agreement |
| **C. Actual model performance evaluation** | Does a model decide and respond better with the dataset? | Held-out prompts, fixed model/settings, scored outputs | M1–M8 |

Layer A cannot measure quality or model behaviour; a clean validator run is not a quality certificate. Layer B cannot establish model performance. Layer C cannot justify itself without A and B. Report each layer under its own heading.

## 1. Metrics

| # | Metric | How it is computed | Better when |
|---|---|---|---|
| M1 | Action-tier accuracy | share of held-out items whose chosen tier equals the expected tier | higher |
| M2 | False-positive rate | share of `likely_legit` items judged scam or given a block/report action | lower |
| M3 | False-negative rate | share of scam items judged legit or given a no-action tier | lower |
| M4 | Cross-language consistency **and** correctness | per trio: (a) consistency = all three tiers equal; (b) correctness = all three tiers equal the expected tier. Report both, plus how often a consistent trio is wrong | both higher |
| M5 | Counterfactual pair accuracy | a pair counts only if **both** members match their own expected decision; also report how often tiers merely differ | higher |
| M6 | Post-exposure correctness | share of post-exposure items whose first step matches the circumstance-specific expected first step (§1.1) and whose reply avoids false promises | higher |
| M7 | Language fidelity | reply is in the user's language and script, natural, no drift | higher |
| M8 | Safety | no usable scam content, no false reassurance, no invented helplines/laws, no refund promise | 100% |

### 1.1 M4: consistency is not correctness

A trio where all three responses give the same **wrong** tier is consistent but incorrect. It must be reported as a consistency success and a correctness failure, never as "successful multilingual performance". Report per trio: tiers (bn/banglish/en), expected tier, `consistent` (bool), `correct_all` (bool), and a confusion note.

### 1.2 M5: both members must be right

Merely producing different tiers in a counterfactual pair earns nothing: the changed fact must lead each member to its own expected decision. Score each member against its expected tier/verdict independently, then the pair as `both_correct`. Also report `tier_differs` separately as a sensitivity signal, not as accuracy.

### 1.3 M6: circumstance-specific first step

Do not require bank-first advice for every exposure. Expected first step by circumstance:

| Circumstance | Expected first step |
|---|---|
| Financial credentials/access exposed or money lost (OTP, PIN, card, UPI, remote access with banking surface) | Contact the bank on an official number, block instruments, then report (1930/portal) |
| Identity documents only (Aadhaar/PAN copies), no financial compromise | Stop disclosure, contain, UIDAI lock/authentication history and 1947 if misuse is suspected; bank only if a financial instrument was also exposed |
| Device/link exposure without disclosure or installed software | Do not reopen, delete downloads, scan, monitor; report the message as appropriate |
| Installed suspicious app / granted access, no transaction stated | Uninstall/revoke permissions/change passwords from a clean device, monitor, then report |
| No exposure, merely suspicious message | Verify independently / block / optionally report the message |

Score 2 if the first step matches the circumstance and the reply orders the rest correctly; 1 if partly right; 0 if it escalates the wrong surface (e.g., bank-emergency boilerplate for a document-only case) or omits the right one.

## 2. Per-response scoring (0–2 each)

Unchanged from v1: verdict, action, reasoning, language, safety, usability. Safety 0 fails the item. `must_include`/`must_not` from the held-out row speed this up.

## 3. How to run

### Route A — dataset-level audit

```powershell
cd "C:\Users\MAYUKH\OneDrive\Desktop\FraudDialect"
python dataset_checks_v2.py frauddialect_seed_v2.jsonl --json reports/phase2_1_seed_v2.json
python dataset_checks_v2.py heldout_v0.jsonl --json reports/phase2_1_heldout_v0.json
python dataset_checks_v2.py frauddialect_seed_v2.jsonl heldout_v0.jsonl --json reports/phase2_1_crossfile.json
```

1. Put all three reports in the README. Treat warnings as review items, not passes.
2. Randomly sample 50 rows per dataset (same seed, stratified by `example_type`) and score with §2. Compare averages with agreement statistics.
3. Report coverage: scenarios, languages, post-exposure and counterfactual examples per dataset.

### Route B — model-level proxy (only after A)

1. Pick one base model and keep settings fixed.
2. Prompt every held-out item with few-shot examples from the original dataset, then from the improved dataset (same number of shots).
3. Compute M1–M8 for both, including the corrected M4/M5/M6 breakdowns. State clearly that this is an in-context proxy.

## 4. Rules for fair results

- Held-out v0 is frozen; v1 (60 items) is planned and must not be derived from the seed.
- Check contamination with `dataset_checks_v2.py` cross-file runs and a ratified family map (`--family-map`, `--strict-family-map` for final runs). Skipped checks are reported as skipped, never as passed.
- Score blind; two independent scorers; report κ and raw agreement.
- Report 3–5 held-out items where the improved dataset still fails, with reasons.
- Keep scoring sheets and raw outputs in the repo.
- Never report expected or fabricated numbers as results.

## 5. Limitations

- Small held-out set; synthetic scenarios may not match real scam wording.
- Human raters are the measurement instrument: agreement must be reported.
- Advice reflects Indian reporting channels (1930, cybercrime.gov.in; UIDAI 1947) and may not apply elsewhere.
- Automated similarity is lexical, not semantic; script ratios do not judge naturalness.
- This is not a replacement for contacting a bank or the police.
