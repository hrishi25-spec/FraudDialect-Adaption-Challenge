# FraudDialect — Ratified Decision Register (D1–D10)

**Project:** FraudDialect · **Team:** Team Bear Coders
**Approval:** unanimous, **2026-12-13**
**Approving members:** Mayukh, Hrishi, Soham
**Status:** RATIFIED design standards for schema v3 and subsequent development (supersedes the "PROPOSED" status in `annotation_guidelines_v2.md` §P)

These decisions govern schema v3 and later work. They are recorded from the Phase 1 documentation (`annotation_guidelines_v2.md`, `SCHEMA_V3.md`, `guidance_sources_v2.md`, `CHANGELOG.md`) and do not change any dataset row, validator rule or source status.

> **Governance note.** Team approval does not substitute for source verification, semantic review,
> human annotation or experimental validation. GS-012…GS-016 remain PENDING until verified against
> their official sources; semantic checks S1–S10 still require fluent human review; no agreement or
> model-quality claim may be made without measured evidence.

## Status summary

| ID | Decision (short) | Status |
|---|---|---|
| D1 | Consolidate `mix` into `banglish` | RATIFIED · validator support implemented · dataset relabel pending |
| D2 | Retain `risk` and `verdict` | RATIFIED · validator support implemented · no schema change |
| D3 | Add `guidance_refs` in schema v3 | RATIFIED · validator support implemented · v3 dataset migration pending |
| D4 | Domain by primary fraud mechanism | RATIFIED · policy only · no reclassification performed |
| D5 | Fraud likelihood ≠ exposure severity | RATIFIED · validator warning implemented · cf-04a unchanged |
| D6 | Link clicks: E1 default, E2 on compromise | RATIFIED · validator mapping implemented |
| D7 | Identity documents = E2 containment | RATIFIED · validator mapping implemented |
| D8 | Retain free-text `uncertainty` | RATIFIED · validator null/type checks implemented |
| D9 | `high` + `verify_first` with justification | RATIFIED · validator warning implemented |
| D10 | Freeze held-out v0, plan held-out v1 (60) | RATIFIED · v0 preserved · v1 not generated |

---

## D1 — Consolidate `mix` into `banglish`

- **Decision:** After semantic and linguistic review, the 8 `mix` rows are treated as `banglish`. Supported values are `bn`, `banglish`, `en`.
- **Technical rationale:** Under the documented definition (`banglish` = Bengali-matrix with English insertions; `mix` = English-matrix with Bengali insertions), all eight reviewed rows (`fd-003`, `fd-006`, `fd-011`, `fd-016`, `fd-025`, `fd-030`, `pe-004`, `pe-009`) are Bengali-matrix. The two labels were indistinguishable by any stated rule (v1 §F). Legacy `heldout_v0` keeps its frozen `mix` label (h-04) as history.
- **Implementation implications:** Schema v3 has no `mix`; v3 rows must use `bn`/`banglish`/`en`. The eight v2 rows are relabelled only during a future v3 migration; v2 files stay frozen.
- **Current implementation status:** Validator: `mix` in v3 → E005; in v2/held-out legacy → W006. Phase 2 reports: seed v2 has 8 × W006; held-out has 1 × W006. Dataset relabel not done (migration deferred).

## D2 — Retain `risk` and `verdict`

- **Decision:** Keep both fields. `risk` is the likelihood that the interaction is fraudulent, not the severity of potential compromise. `verdict` is the categorical conclusion.
- **Technical rationale:** The pair is currently fully redundant (`high`↔`scam`/`likely_scam`, `low`↔`likely_legit`, `uncertain`↔`uncertain_verify`, `null`↔`refuse`), but `risk` is ordinal (usable for weighted kappa) while `verdict` is stable for evaluation. Redundancy is an explicit teaching signal; any future divergence needs a versioned decision.
- **Implementation implications:** No schema change. Rows must preserve the correspondence until a versioned divergence is approved.
- **Current implementation status:** Validator enforces the mapping (E009); no divergence exists in the seed.

## D3 — Add `guidance_refs` in schema v3

- **Decision:** Add `guidance_refs`, an array of valid guidance source IDs, as metadata.
- **Technical rationale:** Protective steps must be traceable to VERIFIED sources (`guidance_sources_v2.md`), and the schema previously had nowhere to record that trace short of the review sheet. Keeping it metadata prevents it from becoming model-facing content.
- **Implementation implications:** `guidance_refs` is required in v3, validated as `GS-NNN`, unique, known, VERIFIED-only in accepted rows. It must never appear in `messages`.
- **Current implementation status:** Validator: format/unknown/duplicate → E018; pending source → W002; empty with protective reply → W003; GS ID in messages → E019. The v3 dataset has not been migrated, so no row carries the field yet.

## D4 — Classify fraud domains by primary fraud mechanism

- **Decision:** Assign `fraud_domain` by the primary fraud mechanism, not merely the payment method.
- **Technical rationale:** v2 had documented mis-bucketing (loan-app cases under `investment`, landlord account-change under `upi_payment`). Payment rail is a surface, not the mechanism; balancing by mechanism keeps the teaching set honest.
- **Implementation implications:** New rows are judged by mechanism. Any reclassification changes the §K counts and must be reported, never silently forced to targets.
- **Current implementation status:** Policy only. The validator checks that the value is in the enum; mechanism choice is a human annotation. Existing counts verified at 30/9/4/4/4/3/7/4 = 65; no row reclassified.

## D5 — Fraud likelihood is not exposure severity

- **Decision:** Keep them as separate axes. Resolve the cf-04a contradiction in the specification without modifying the dataset.
- **Technical rationale:** cf-04a is `risk: high` (the SMS is a scam) and E1 (nothing entered), yet says "this is low risk". Conflating likelihood with severity contradicts the metadata and can produce false reassurance.
- **Implementation implications:** Responses must name both axes plainly and must not say "low risk" when `risk` is `high` or "you are safe" from mere non-disclosure. cf-04a stays in the data and is flagged.
- **Current implementation status:** Specification corrected (`annotation_guidelines_v2.md` §C, `guidance_sources_v2.md`). Validator heuristic W008 fires on cf-04a. Dataset unchanged.

## D6 — Link clicks: E1 default, E2 on compromise indicators

- **Decision:** Ordinary clicks with nothing typed are E1. Sensitive disclosure, unsafe permissions, suspicious software installation or potentially compromised access are E2. Entering no information does not guarantee device safety.
- **Technical rationale:** A click is engagement, but a page can download or exploit without typed input; exposure must follow evidence of compromise, not the absence of typing.
- **Implementation implications:** `clicked_link` maps to E1 or E2 with documented compromise evidence; replies at E1 must still advise deleting downloads, scanning and not reopening.
- **Current implementation status:** Validator mapping allows `clicked_link` → E1/E2; seed uses E1 (pe-011, cf-04a). E2 requires annotation evidence.

## D7 — Identity-document exposure is E2 containment

- **Decision:** Document-only exposure (Aadhaar/PAN copies) is E2 with context-specific containment guidance, not automatic financial escalation.
- **Technical rationale:** Identity documents enable impersonation and future fraud but do not prove a financial compromise. UIDAI guidance (GS-008: Aadhaar/biometric lock, authentication history, 1947) is the right response surface; bank-emergency steps apply only when financial credentials are also exposed.
- **Implementation implications:** `shared_documents` → E2, `contain_and_report`; cite GS-008. Combined document + credential cases pick the most consequential `disclosed_state` and log the rest.
- **Current implementation status:** Validator mapping enforces `shared_documents` → E2; guidance/safety heuristics check URL and 1947 context. No new document rows added.

## D8 — Retain free-text `uncertainty`

- **Decision:** Keep `uncertainty` as a meaningful free-text clause (or the string `"none"`).
- **Technical rationale:** Forced categories lose information; naming the specific unknown supports calibrated, verification-first behaviour. A controlled phrase list is future work, never a risk-level encoding.
- **Implementation implications:** Never JSON null; never a risk level (`"high"`); must name an unknown when one exists.
- **Current implementation status:** Validator enforces type and null policy (E007); semantics are human-reviewed. 24 distinct strings exist in the seed.

## D9 — `high` + `verify_first` only with justification

- **Decision:** Permit the combination only when a user-performable check gates the money, with documented justification and an explicit instruction not to proceed before independent verification.
- **Technical rationale:** Some high-risk interactions still have a cheap, independent check that can prevent loss (fd-007 family-emergency, fd-024 likely_scam). Blanket `block_and_report` would discard that teaching signal; unjustified use would erode it.
- **Implementation implications:** Review sheet must record "but for this check, tier would be X". Replies must state the fraud likelihood and forbid proceeding before verification.
- **Current implementation status:** Validator allows the combination and emits W004 (fd-007, fd-024). Justification sentences are not yet recorded in a review sheet.

## D10 — Preserve held-out v0; plan held-out v1

- **Decision:** `heldout_v0.jsonl` is a frozen historical benchmark. Plan an independent 60-example held-out v1; do not generate it yet.
- **Technical rationale:** v0 enables comparability but lacks `verify_first` and `uncertain` coverage and uses a legacy `mix` item. Editing it would destroy comparability; a fresh version closes the gaps deliberately.
- **Implementation implications:** v0 must never be edited (MD5 `429f506112feb597e71730b00c5682ab`). v1 is written after the seed is frozen and checked for contamination by family. Train/test splits are by `scenario` + `group_id`.
- **Current implementation status:** v0 preserved and hash-verified. Validator supports the held-out schema (no `KeyError`) and warns W010 for its coverage gaps. v1 not generated.

---

## Record-keeping

- This register is the governance record; the detailed policy text remains in `annotation_guidelines_v2.md` and `SCHEMA_V3.md`.
- Changes to a ratified decision require a new dated entry and a versioned documentation update, never a silent edit.
- Verification prerequisites still open: GS-012…GS-016 source checks, semantic review of S1–S10, dual-annotation agreement, held-out v1 construction, v3 migration and validator review.
