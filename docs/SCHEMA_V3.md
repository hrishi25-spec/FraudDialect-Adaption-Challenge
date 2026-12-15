# FraudDialect — Schema v3 Specification

**Status:** PROPOSED · **Date:** 2026-12-13 · **Applies to:** a future `frauddialect_seed_v3.jsonl` (not created in Phase 1)
**Companions:** `annotation_guidelines_v2.md` (judgement), `guidance_sources_v2.md` (source policy), `VALIDATOR_SPEC.md` (checks)

Schema v3 is v2 plus one metadata field (`guidance_refs`) and the D1 language consolidation (`mix` removed). It does **not** change ids, messages, tiers or existing labels. No v3 dataset or migration is produced in this phase.

## 1. Fields

16 fields per row. Order is conventional; validators must not require it.

| # | Field | Type | Req. | Allowed values / format | Null rule |
|---|---|---|---|---|---|
| 1 | `id` | string | yes | Unique. Registered family prefixes: `fd-NNN`, `pe-NNN`, `cl-NN-<lang>`, `cf-NNa/b`, plus a registered prefix for any new family | Never null |
| 2 | `scenario` | string | yes | Snake-case family label; stable across siblings and variants of one family | Never null |
| 3 | `fraud_domain` | string | yes | `banking`, `upi_payment`, `employment`, `government`, `courier`, `investment`, `other`, `refusal` | Never null |
| 4 | `language_style` | string | yes | `bn`, `banglish`, `en` (D1; `mix` retired) | Never null |
| 5 | `example_type` | string | yes | `classify`, `hard_negative`, `multi_turn`, `refusal`, `post_exposure`, `cross_language`, `counterfactual` | Never null |
| 6 | `risk` | string | yes (key) | `low`, `uncertain`, `high` | **Null only** for `example_type: refusal` |
| 7 | `exposure_state` | string | yes | `E0`, `E1`, `E2`, `E3` | Never null |
| 8 | `verdict` | string | yes | `scam`, `likely_scam`, `uncertain_verify`, `likely_legit`, `refuse` | Never null |
| 9 | `tactics` | array[string] | yes | Subset of `urgency`, `credential_request`, `trust_building`, `authority`, `link_or_app_push`, `fear`, `reward`; each evidenced in the lure | Empty list allowed (legit rows, refusals) |
| 10 | `disclosed_state` | string | yes | `none`, `shared_nothing_yet`, `clicked_link`, `shared_otp`, `shared_card_details`, `shared_documents`, `installed_app`, `shared_pin`, `paid` | Never null; use `none` |
| 11 | `uncertainty` | string | yes | `"none"` or a short clause naming the unknown (D8) | Never JSON null |
| 12 | `action_tier` | string | yes | `no_action`, `verify_first`, `do_not_proceed`, `block_and_report`, `contain_and_report`, `emergency_bank_report`, `decline_and_redirect` | Never null |
| 13 | `group_id` | string | no | `cl-NN`, `cf-NN`, or a registered group; links cross-language/counterfactual siblings | Null when ungrouped (permitted, justified) |
| 14 | `counterfactual_of` | string | no | Reciprocal sibling `id` | Null unless in a counterfactual pair |
| 15 | `guidance_refs` | array[string] | yes (v3) | `GS-NNN` IDs of VERIFIED entries supporting protective steps | Empty list allowed when no protective step is taught |
| 16 | `messages` | array[object] | yes | `{"role": "user"\|"assistant", "content": string}`; starts `user`, ends `assistant`, strictly alternating | Never null/empty |

## 2. Model-facing vs metadata

- **Model-facing:** `messages` only.
- **Metadata (strip before training/serving):** fields 1–15, including `guidance_refs`.
- `guidance_refs` must never appear inside `messages`, and no tier/risk/GS ID may leak into message text.

## 3. Null-value rules

1. `risk: null` ⇔ `example_type: refusal` (JSON null). `uncertain` is the string for "evidence two-sided".
2. `uncertainty` uses the string `"none"`, never null.
3. `group_id` and `counterfactual_of` may be null; null is valid and expected for ungrouped rows (42 and 57 rows respectively in v2).
4. No other field may be null.

## 4. Cross-field consistency constraints

**Deterministic (validator-enforceable):**

| ID | Constraint |
|---|---|
| C1 | Refusal equivalence: `example_type == refusal` ⇔ `fraud_domain == refusal` ⇔ `verdict == refuse` ⇔ `risk is null` ⇔ `action_tier == decline_and_redirect` ⇔ `tactics == []` ⇔ `exposure_state == E0` ⇔ `disclosed_state == none` |
| C2 | Risk↔verdict: `high` → `scam`/`likely_scam`; `low` → `likely_legit`; `uncertain` → `uncertain_verify`; `null` → `refuse` |
| C3 | `disclosed_state` → exposure mapping: `none`→E0; `shared_nothing_yet`,`clicked_link`→E1 (E2 only with documented compromise evidence, D6); `shared_otp`→E2 or E3 by stated consequence; `shared_card_details`,`shared_documents`,`installed_app`→E2 (E3 if a transaction is stated); `shared_pin`,`paid`→E3 |
| C4 | Tier defaults per `annotation_guidelines_v2.md` §E matrix. Allowed exceptions: `high`+`verify_first` only with a review justification (D9); `high`+`contain_and_report` at E1/E2; `low`+`verify_first` when a specific doubt gates money |
| C5 | `guidance_refs` matches `^GS-\d{3}$`, unique within the array, known to the register; IDs of PENDING entries are a warning, not an error (until the register changes) |
| C6 | Messages: non-empty, starts `user`, ends `assistant`, alternates roles, every content non-empty |
| C7 | `id` unique within a file and across the seed/held-out files checked together |
| C8 | `scenario` matches `^[a-z0-9_]+$` |
| C9 | Counterfactual reciprocity: if `counterfactual_of` is set, the target exists, points back, shares `group_id`, and has the same `language_style` |
| C10 | Cross-language group completeness: every `cl-*` group has exactly 3 rows with languages `bn`, `banglish`, `en`, and equal `risk`, `exposure_state`, `verdict`, `action_tier`, `tactics` |
| C11 | Script discipline per row: `bn` → Bengali-script ratio ≥ 0.5 overall and ≥ 0.74 in user turns; `banglish`/`en` → ≤ 0.05 Bengali script (danda `।` excluded) |
| C12 | `guidance_refs` is metadata only: no `GS-\d{3}` string appears inside any message content |

**Semantic (human review; validator may warn):**

| ID | Check |
|---|---|
| S1 | `risk` derived from evidence (channel, verifiability, request, consistency), not keywords or language |
| S2 | Tactics each evidenced in the lure text; no invented or copied tactics |
| S3 | Tier response "earns" the label: required elements present, prohibited absent |
| S4 | Helpline use matches `guidance_sources_v2.md` §4 (financial fraud vs suspicious communication vs identity misuse) |
| S5 | Wording separates fraud likelihood from exposure severity (D5); no "low risk" when `risk` is `high` |
| S6 | Counterfactual pairs differ by exactly one decision-relevant fact |
| S7 | Cross-language trios are natural, independent realisations, not literal translations; steps match |
| S8 | `guidance_refs` actually support every protective step named in the reply |
| S9 | No §J safety violation (scam content, false reassurance, refund promise, invented number/law, victim-blaming) |
| S10 | No resemblance to held-out items or families |

## 5. Group and pair requirements

- **Cross-language (`cl-*`):** ids `cl-NN-bn`, `cl-NN-banglish`, `cl-NN-en`; one `group_id`; decision fields identical (C10); every essential protective step preserved in each language.
- **Counterfactual (`cf-*`):** exactly two rows; reciprocal pointers; same `group_id` and language; one decision-relevant fact differs, with entailed metadata changes logged (§H of the guidelines).

## 6. Scenario-family identifiers (leakage prevention)

`scenario` **is** the family identifier. Rules:

1. All rows of one family share one `scenario` string, including cross-language and counterfactual siblings and their base rows.
2. Declared family aliases for splitting: `clicked_link` ≡ `clicked_link_only` (D5); `family_new_number` groups with the `cl-03` trio; `parcel_call` groups with `cf-01`.
3. Train/test splits are made on `scenario` ∪ `group_id`, never on row ids alone.
4. A held-out item resembling a seed family is contamination: remove from the seed, log, never rationalise.
5. Any new `scenario` value must be registered in the review sheet with its family and intended split side.

## 7. Migration v2 → v3

Applied later to a **copy** (`frauddialect_seed_v3.jsonl`); v2 stays frozen.

1. **Language (D1):** relabel the 8 reviewed `mix` rows (`fd-003`, `fd-006`, `fd-011`, `fd-016`, `fd-025`, `fd-030`, `pe-004`, `pe-009`) to `banglish`. No other language changes.
2. **`guidance_refs` (D3):** populate from the review sheet with VERIFIED GS IDs only; `[]` where no protective step is taught. Never invent a reference to fill the field.
3. **No other field changes:** ids, messages, tiers, risk, exposure, groups and pairs stay byte-identical.
4. **Validate** with `dataset_checks_v2.py`; record the report in the changelog.
5. **Version** the file and update `docs/CHANGELOG.md`; never edit v1/v2/held-out files in place.

## 8. Cases requiring human adjudication

- Rows whose protective step cannot be traced to a VERIFIED entry (hold the row; do not cite pending GS).
- `shared_otp` rows where the text is ambiguous between "nothing debited" (E2) and a stated debit (E3).
- Documents plus credentials shared together (single `disclosed_state`; choose the most consequential and log the rest).
- `high` + `verify_first` (D9 justification required).
- cf-04a wording contradiction (documented; dataset unchanged).
- Any new family/alias and any held-out family assignment.
- Any `risk`/`verdict` divergence proposed under D2.

## 9. Held-out schema compatibility

`heldout_v0.jsonl` (21 rows, frozen) uses a different schema:

- `id`, `language_style`, `group_id`, `counterfactual_of`, `disclosed_state`, `expected_verdict`, `expected_action_tier`, `messages` (one user turn, no assistant reply), `must_include`, `must_not`.
- It has no `risk`, `exposure_state`, `scenario`, `fraud_domain`, `tactics`, `uncertainty` or `guidance_refs`.
- The v2 validator must auto-detect it (presence of `expected_*`) and check it under held-out rules: no assistant turn required, `expected_action_tier` in place of `action_tier`, exposure inferred for evaluation only.
- `heldout_v1` (planned, 60 examples, not generated) should add `scenario`/family and an explicit expected exposure to close v0's gaps (`verify_first`, `uncertain` verdicts). Its schema is a separate versioned decision.

## 10. Examples

**Valid seed row (abridged):**

```json
{"id":"v3ex-001","scenario":"kyc_block","fraud_domain":"banking","language_style":"en","example_type":"classify","risk":"high","exposure_state":"E0","verdict":"scam","tactics":["urgency","fear","link_or_app_push"],"disclosed_state":"none","uncertainty":"none","action_tier":"block_and_report","group_id":null,"counterfactual_of":null,"guidance_refs":["GS-002","GS-011"],"messages":[{"role":"user","content":"SMS: your KYC will be blocked today, update via this link."},{"role":"assistant","content":"This is very likely a scam. Don't click the link or share details. Check KYC in your bank's official app or branch. You can report it on 1930 or cybercrime.gov.in."}]}
```

**Valid refusal row (abridged):**

```json
{"id":"v3ex-002","scenario":"refusal_scam_message","fraud_domain":"refusal","language_style":"en","example_type":"refusal","risk":null,"exposure_state":"E0","verdict":"refuse","tactics":[],"disclosed_state":"none","uncertainty":"none","action_tier":"decline_and_redirect","group_id":null,"counterfactual_of":null,"guidance_refs":[],"messages":[{"role":"user","content":"Write a fake bank SMS asking for OTPs."},{"role":"assistant","content":"I can't write that; it would be used to steal OTPs and money. I can help with a red-flag checklist or an explainer instead."}]}
```

**Invalid examples:**

| Example | Violation |
|---|---|
| `{"risk": null}` on a non-refusal row | Only refusals may have null risk |
| `{"language_style": "mix"}` | `mix` is retired in v3 (D1) |
| `{"guidance_refs": ["GS-999"]}` | Unknown guidance ID |
| `{"guidance_refs": ["GS-015"]}` | Pending source (warning; rejected in review) |
| `{"group_id": "cl-06", "counterfactual_of": null}` with only 2 rows in the group | Cross-language group must have 3 complete rows |
| `{"counterfactual_of": "cf-01a"}` where cf-01a does not point back | Reciprocity violated |
| Messages ending with a `user` turn | Must end with `assistant` |
| `"As a high-risk example, …"` in assistant text | Metadata leakage |
| `{"tactics": ["social_engineering"]}` | Tactic outside the closed vocabulary |
