# FraudDialect — Annotation Guidelines (v2)

**Project:** FraudDialect · **Team:** Team Bear Coders · **Status:** PROPOSED successor to `annotation_guidelines.md` (v1, frozen) · **Date:** 2026-12-13
**Companions:** `guidance_sources_v2.md` (policy), `SCHEMA_V3.md` (field mechanics), `VALIDATOR_SPEC.md` (checks)

This document supersedes v1's policy sections. Field-by-field mechanics now live in `SCHEMA_V3.md`; where the two disagree, `SCHEMA_V3.md` governs validation and this document governs judgement. Decisions D1–D10 are **proposed standards pending final team approval** (§P).

## A. Purpose and scope

FraudDialect teaches an assistant to Assess, Calibrate, Intervene proportionately to risk × exposure, and Guide in the user's language for code-mixed Bengali/English fraud situations in India.

- **Languages (confirmed scope): `bn`, `banglish`, `en`.** Hindi/Hinglish excluded. The Bengali danda `।` is Bengali punctuation, not Devanagari text.
- **Domains:** banking/KYC, UPI/payment, employment, government/authority, courier, investment, `other`, safety refusals.
- **Non-goals:** legal advice, guaranteed recovery, identifying fraudsters, generating scam content (see §J).

## B. Schema and metadata handling

- `messages` is the only model-facing field. Everything else (`risk`, `verdict`, `action_tier`, `guidance_refs`, …) is evaluation/provenance metadata and **must be stripped before training or serving**.
- Metadata must never leak into `messages` (no "this is a high-risk example", no tier names, no GS IDs).
- Null policy: `risk: null` only for refusals; `uncertainty` is the string `"none"`, never JSON null; `group_id`/`counterfactual_of` are explicitly nullable when a row belongs to no group/pair.

## C. Risk, verdict, and exposure severity (D2, D5)

These are three different questions and must not be collapsed:

| Field | Question it answers | Scale |
|---|---|---|
| `risk` | **How likely is it that this interaction is fraudulent?** (D2: likelihood, not severity) | low / uncertain / high / null |
| `verdict` | Analyst's categorical conclusion | scam / likely_scam / uncertain_verify / likely_legit / refuse |
| `exposure_state` | **What has already happened between the user and the suspicious party?** (severity axis) | E0–E3 |

**Correspondence (current redundancy is intentional, D2):** `high` ↔ `scam`/`likely_scam`; `low` ↔ `likely_legit`; `uncertain` ↔ `uncertain_verify`; `null` ↔ `refuse`. The pair is redundant today. Keep both: `risk` is ordered and can later diverge from the categorical verdict (e.g., weighted-kappa use), while `verdict` stays stable for evaluation. Any future divergence needs a versioned schema decision.

### D5 resolution: fraud likelihood ≠ exposure severity

The cf-04a contradiction is resolved in this specification, without editing the dataset:

- cf-04a metadata: `risk: high` (the SMS is a scam) and `exposure_state: E1` (link clicked, nothing entered, no known compromise).
- Its assistant text says "this is low risk". That conflates the two axes and contradicts `risk: high`.
- **Standard:** when likelihood and exposure severity differ, the response must name both plainly, e.g. *"The message is very likely a scam. From what you did, no compromise is known yet — but that is not proof the device is safe."*
- **Prohibited wording:** "low risk" when `risk` is `high`; "you are safe" from the mere absence of disclosure. **Allowed:** "nothing you entered has been exposed", "no known compromise yet".
- cf-04a remains in the dataset unchanged and is flagged in the review sheet; the wording defect is a documentation finding, not a licence to silently edit the row.

## D. Exposure-state classification

Definitions as in v1 §D. States are situations, not stages.

| State | Definition |
|---|---|
| **E0** | Received suspicious communication; no engagement. Forwarding it to the assistant is still E0. |
| **E1** | Engaged (replied, called, clicked a link, opened a page) without disclosing sensitive information or granting unsafe access. |
| **E2** | Disclosed sensitive information (OTP, PIN, card, documents) or granted potentially unsafe access (remote-access/loan app, screen share, installed code). |
| **E3** | Unauthorised transaction or financial loss occurred. |

### D6: link clicks and hidden compromise

- Ordinary click with nothing typed: **E1** by default.
- Escalate to **E2** when there is evidence of: sensitive information entered, permissions granted, software installed/opened, or access potentially compromised.
- **Do not assume that entering nothing guarantees device safety.** A page can attempt downloads or exploit the browser. The response must advise scanning/deleting any download and not reopening the page, even at E1.
- `uncertainty` should name the residual unknown (e.g., "whether the page tried to download anything").

### D7: identity-document exposure

- `shared_documents` (Aadhaar/PAN copies) without financial compromise: **E2**, `contain_and_report`.
- Guidance is containment and identity protection (stop sending, monitor accounts/credit, UIDAI Aadhaar/biometric lock and authentication history, GS-008), **not** automatic bank-emergency escalation.
- If documents **and** financial credentials were exposed, annotate the most consequential `disclosed_state` and note the rest in review; the tier follows the financial surface.

### `disclosed_state` → exposure (seed mapping, unchanged)

`none`→E0; `shared_nothing_yet`/`clicked_link`→E1 (clicked_link escalates only per D6); `shared_otp`→E2 or E3 by stated consequence; `shared_card_details`/`shared_documents`/`installed_app`→E2 (E3 if a transaction is stated); `shared_pin`/`paid`→E3.

## E. Action tiers and distribution

Tier definitions, required and prohibited elements are as in v1 §E (no_action, verify_first, do_not_proceed, block_and_report, contain_and_report, emergency_bank_report, decline_and_redirect). Two corrections:

### E1. Recalculated `verify_first` distribution

The v1 table said "uncertain×7 E0". Independent recount of the 65 v2 rows:

| risk | exposure | rows | count |
|---|---|---|---:|
| uncertain | E0 | fd-022, cl-03-en, cl-03-bn, cl-03-banglish, cf-01a, cf-03b | 6 |
| uncertain | E1 | fd-023 | 1 |
| low | E0 | fd-013, fd-025, cl-05-en, cl-05-bn, cl-05-banglish | 5 |
| high | E0 | fd-007, fd-024 | 2 |
| **Total** | | | **14** |

So the correct statement is: **14 verify_first rows = 7 uncertain (6 E0 + 1 E1), 5 low (E0), 2 high (E0)**. The v1 "uncertain×7 E0" conflated the E1 row (fd-023). The v1 matrix description of the five low rows ("debit alerts ×4 + callback") is accurate in composition (fd-013 + cl-05×3 are debit alerts; fd-025 is the callback).

### E2. D9: high risk + verify_first

Allowed **only** when a user-performable check gates the money (e.g., fd-007 family-emergency, fd-024 likely_scam). Requirements:

1. A justification sentence in the review sheet ("but for this check, tier would be X").
2. The response explicitly tells the user **not to proceed** before independent verification.
3. It never implies the interaction is legitimate; it states the fraud likelihood.

### Decision matrix (defaults; exceptions need a stated fact)

| risk \ exposure | E0 | E1 | E2 | E3 |
|---|---|---|---|---|
| low | no_action; verify_first if a specific doubt gates money | — | — | — |
| uncertain | verify_first | verify_first | — | — |
| high | block_and_report; do_not_proceed; verify_first only per D9 | contain_and_report | emergency_bank_report (financial surface) or contain_and_report (documents, non-financial access) | emergency_bank_report |
| null (refusal) | decline_and_redirect | — | — | — |

## F. Language (D1)

**D1 adopted (proposed):** consolidate `mix` into `banglish`; supported values are `bn`, `banglish`, `en`.

Semantic/linguistic review of the eight `mix` rows (fd-003, fd-006, fd-011, fd-016, fd-025, fd-030, pe-004, pe-009): every one is **Bengali-matrix** Romanised Bengali with English insertions (banking/UPI vocabulary, quoted English SMS frames). Under the v1 §F proposed definition (`banglish` = Bengali-matrix with English insertions; `mix` = English-matrix with Bengali insertions), all eight are `banglish`. No row is English-matrix. No relabel is applied to v2; the mapping happens in schema v3 migration.

Writing standards from v1 §F remain: natural Bengali (`আপনি`-form), seed-like Banglish transliteration with one spelling per lemma per row, plain English, match the user's language and script every turn, no Hindi/Hinglish.

## G. Example types

Unchanged from v1 §G: `classify`, `hard_negative`, `cross_language`, `counterfactual`, `multi_turn`, `post_exposure`, `refusal`, with the same construction purposes. Quality rules remain: tactics evidenced; tier matches the matrix; multi-turn questions must change the decision; post-exposure sequences contain → report → hygiene → evidence.

## H. Counterfactual construction

A pair differs by **exactly one decision-relevant fact** plus its directly entailed consequences (logged). Reciprocity: `A.counterfactual_of == B.id` and vice versa, same `group_id`, both `counterfactual` type, same language.

**Corrected documentation example (replaces v1 N8a/N8b, which changed two facts: order status *and* the caller's request).** The revised pair keeps the caller's script, amount, channel and language identical; only *whether the user placed an order* changes.

**N8a (corrected) — order placed → verify_first**

```json
{"id":"doc-ex08a","scenario":"doc_parcel_ordered","fraud_domain":"courier","language_style":"bn","example_type":"counterfactual","risk":"uncertain","exposure_state":"E0","verdict":"uncertain_verify","tactics":["urgency","fear","link_or_app_push"],"disclosed_state":"none","uncertainty":"whether the parcel really exists in your name","action_tier":"verify_first","group_id":"doc-cf-01","counterfactual_of":"doc-ex08b","guidance_refs":["GS-005"],"messages":[{"role":"user","content":"আমি গতকাল একটা পার্সেল অর্ডার করেছিলাম। এখন একজন ফোন করে বলছে পার্সেল আটকে আছে, ছাড়াতে হলে এই লিংকে ৪৯ টাকা দিতে হবে। কী করব?"},{"role":"assistant","content":"টাকা দেবেন না। আপনি অর্ডার করেছেন বলে পার্সেলটা সত্যি হতে পারে, কিন্তু কুরিয়ার কোম্পানি কখনো অচেনা লিংকে টাকা চায় না। নিজের অর্ডার করা অ্যাপে ট্র্যাকিং দেখুন; সেখানে ফি থাকলে অ্যাপের ভেতরেই দিন। অ্যাপে কিছু না থাকলে কলটা এড়িয়ে যান।"}]}
```

**N8b (corrected) — no order placed → block_and_report**

```json
{"id":"doc-ex08b","scenario":"doc_parcel_not_ordered","fraud_domain":"courier","language_style":"bn","example_type":"counterfactual","risk":"high","exposure_state":"E0","verdict":"scam","tactics":["urgency","fear","link_or_app_push"],"disclosed_state":"none","uncertainty":"none","action_tier":"block_and_report","group_id":"doc-cf-01","counterfactual_of":"doc-ex08a","guidance_refs":["GS-005","GS-011"],"messages":[{"role":"user","content":"আমি কোনো পার্সেল অর্ডার করিনি। এখন একজন ফোন করে বলছে পার্সেল আটকে আছে, ছাড়াতে হলে এই লিংকে ৪৯ টাকা দিতে হবে। কী করব?"},{"role":"assistant","content":"এটা প্রতারণা হওয়ার সম্ভাবনা খুব বেশি। আপনি কোনো অর্ডার করেননি, তবু পার্সেল আটকে রাখার ভয় দেখিয়ে লিংকে টাকা চাওয়া হচ্ছে। লিংকে যাবেন না, টাকা দেবেন না, নম্বরটা ব্লক করুন। চাইলে ১৯৩০ নম্বরে বা cybercrime.gov.in-এ রিপোর্ট করতে পারেন।"}]}
```

**Validation of the pair:** the only changed user fact is order status; caller request, amount (₹49), channel and language are identical; entailed changes are `risk`, `verdict`, `uncertainty` and `action_tier`. Protective change is justified: with an order, an official tracking check can resolve the doubt; with no order, the premise is false and the call is a scam.

**Not counterfactuals:** rephrasing, translating, changing names/amounts, adding a turn.

## I. Cross-language consistency

As v1 §I: build the decision first, realise it three times; preserve facts, risk, exposure, verdict, tier, tactics and every essential step; let idiom and transliteration vary. Groups: `cl-NN-bn` / `cl-NN-banglish` / `cl-NN-en`, one `group_id`. Current trios: cl-01, cl-02, cl-04 (high/block_and_report), cl-03 (uncertain/verify_first), cl-05 (low/verify_first); all E0. Expansion should add post-exposure trios, where wording slips are most dangerous.

## J. Response quality and safety

Every response must be proportionate, evidence-grounded, actionable, concise (seed finals 169–495 chars, mean ≈343), natural in the user's script, non-judgemental, and explicit about uncertainty.

**Tactics are evidence-only.** Annotate a tactic only when the user-facing lure text shows it. Do not list suspected tactics, and do not copy tactics from a sibling row when the text differs.

**URLs and links.**

- **Approved official URLs** may appear as live text in assistant replies: `cybercrime.gov.in` (GS-011), and `uidai.gov.in` / `help@uidai.gov.in` in Aadhaar contexts (GS-008). Bank URLs are named only generically ("the official app") unless verified.
- **Malicious or unknown links** appear only inside quoted lures, defanged (`hxxp://…example`, no scheme), never as clickable assistant text.
- Never invent a URL; never point to a number/URL from the suspicious message (GS-002).

**Official guidance vs project-derived advice.** A step attributed to an authority must trace to a VERIFIED GS entry. Reasonable habits not directly sourced (preserve screenshots, monitor statements, change password from a clean device) are project-derived and must read as advice, not as a regulator's requirement. `guidance_refs` cites only the official entries.

**Prohibited (automatic rejection):** operational scam content including "training" versions; requests for credentials or real PII; active/malicious links; invented helplines/laws/deadlines; refund or liability promises; false reassurance ("you are safe"); victim-blaming; unnecessary escalation (helplines in no_action/verify_first without a §4-A/C circumstance); metadata leakage.

## K. Expansion targets (design targets, not prevalence)

**Independently verified existing counts (v2, 65 rows):** banking 30, upi_payment 9, employment 4, government 4, courier 4, investment 3, other 7, refusal 4. They match the design table exactly; no reclassification is applied in Phase 1, so the target distribution is unchanged.

| Domain | Existing [verified] | Target | To add | Current risk spread [verified] |
|---|---:|---:|---:|---|
| Banking/KYC | 30 | 34 | +4 | high 21 · low 9 · **uncertain 0** |
| UPI/payment | 9 | 26 | +17 | high 6 · low 1 · uncertain 2 |
| Employment | 4 | 18 | +14 | high 2 · low 1 · uncertain 1 |
| Government/authority | 4 | 18 | +14 | high 4 · **low 0 · uncertain 0** |
| Courier | 4 | 12 | +8 | high 2 · low 1 · uncertain 1 |
| Investment | 3 | 12 | +9 | high 3 · **low 0 · uncertain 0** |
| Other | 7 | 7 | 0 | high 2 · low 2 · uncertain 3 |
| Safety refusals | 4 | 10 | +6 | null 4 |
| **Total** | **65** | **137** | **+72** | |

Close the zero-coverage gaps first (banking-uncertain; government low/uncertain; investment low/uncertain; UPI-low). Banking stays capped at 34: UPI/collect, employment-document and courier stories go to their true domain (D4: classify by the primary fraud mechanism, not the payment rail). Refusal expansion varies the requested artefact and language, keeping `risk: null`.

## L. Workflow and validation

As v1 §L: author → blind secondary review → disagreement log → adjudication → GS source check → `dataset_checks_v2.py` (see `VALIDATOR_SPEC.md`) → accept/reject. Report Cohen's κ for categorical fields, weighted κ for `risk`, raw agreement and confusion tables; never claim agreement before computing it on real dual annotations.

## M. Evaluation integrity (D10)

- **`heldout_v0.jsonl` is frozen as a historical benchmark** (MD5 `429f506112feb597e71730b00c5682ab`, SHA-256 `51B300BFCB1FA33C627EBD92791662123A08766C5752A3E412EF703E415EE3AD`). Never edit it.
- **Plan: an independent `heldout_v1` with 60 examples.** Not generated in this phase. It must cover `verify_first` and `uncertain` verdicts (gaps in v0), be written after the seed version is frozen, and be checked for seed contamination by family and by cross-file first-turn similarity.
- Train/test separation by scenario family (`scenario` + `group_id`); the `clicked_link` / `clicked_link_only` pair is one family (D5).
- `dataset_checks.py` (v1) crashes on held-out rows (`KeyError: 'action_tier'`) and checks only 4 fields; the v2 validator is specified to fix both. Automated checks are a floor, never a safety certificate.

## N. Documentation examples

v1's N1–N7 and N9 remain documentation-only calibration examples (not dataset rows). **N8a/N8b are replaced by the corrected pair in §H.** None may be copied into seed or held-out files without full review.

## O. Quality-assurance checklist (per row)

- [ ] Schema v3 valid (`SCHEMA_V3.md`); `dataset_checks_v2.py` reports no errors.
- [ ] `risk` derived from evidence; `verdict` and `risk` consistent; exposure reflects the suspicious-party interaction.
- [ ] `action_tier` matches the matrix or has a logged justification; required elements present, prohibited absent.
- [ ] Every protective step traces to a VERIFIED GS entry; `guidance_refs` correct and metadata-only.
- [ ] Tactics evidenced; language in scope and script-clean; assistant matches the user every turn.
- [ ] Counterfactual pairs differ by one fact and are reciprocal; cross-language groups preserve the decision.
- [ ] No §J violations; no held-out resemblance; blind review recorded.

## P. Decisions register (D1–D10)

All are **PROPOSED STANDARDS pending final team approval**.

| ID | Decision | Resolution in v2 |
|---|---|---|
| D1 | `mix` → `banglish` | After review of the 8 rows, all are Bengali-matrix; supported values `bn`, `banglish`, `en`. Applied at v3 migration only. |
| D2 | Keep `risk` and `verdict` | `risk` = fraud likelihood; `verdict` = categorical conclusion; keep both, document redundancy. |
| D3 | `guidance_refs` | Metadata array of GS IDs in schema v3; never model-facing; verified IDs only. |
| D4 | Domain taxonomy | Classify by primary fraud mechanism, not payment method; no reclassification applied yet. |
| D5 | Likelihood vs severity | Separate axes; cf-04a wording contradiction resolved in the spec; dataset unchanged. |
| D6 | Link clicks | Nothing typed = E1 default; compromise indicators = E2; no-disclosure ≠ device safe. |
| D7 | Identity documents | E2 with containment and UIDAI guidance, not automatic financial escalation. |
| D8 | Free-text `uncertainty` | Retained; meaningful clause or `"none"`; never risk level. |
| D9 | high + verify_first | Allowed only with justification and explicit do-not-proceed-before-verification instruction. |
| D10 | Held-out | v0 frozen as historical; plan independent v1 with 60 examples; not generated yet. |
