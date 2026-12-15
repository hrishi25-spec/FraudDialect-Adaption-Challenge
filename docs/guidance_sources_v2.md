# FraudDialect — Official Guidance Sources (v2)

**Project:** FraudDialect · **Team:** Team Bear Coders · **Status:** Proposed successor to `guidance_sources.md` (v1, frozen) · **Date:** 2026-12-13
**Companion documents:** `annotation_guidelines_v2.md`, `SCHEMA_V3.md`, `VALIDATOR_SPEC.md`

**What changed from v1.** This document supersedes v1's reporting policy (§4) and claim limits (§5). It keeps v1's verified register unchanged: GS-001…GS-011 remain VERIFIED exactly as recorded in v1 §2, and GS-012…GS-016 remain PENDING VERIFICATION. Entry-level detail is not duplicated here; v1 §2–§3 remains the authoritative transcription of each source, and this document only adds corrections and new policy.

## 0. Purpose, status vocabulary, hard rules

This register maps protective recommendations taught in FraudDialect to verified official Indian guidance. Every row whose assistant response tells a user to do (or not do) something protective should trace to one or more `GS-###` references in `guidance_refs` (metadata, schema v3 only).

| Status | Meaning |
|---|---|
| `VERIFIED` | Full text of the official source was retrieved and read on the verification date. Section/page anchors were checked. |
| `PENDING VERIFICATION` | Source believed to exist but full text not retrieved. **Must not be cited in dataset rows, README or submission.** |
| `PROJECT-DERIVED` | A recommendation from this project (e.g., preserve screenshots, monitor statements) that is reasonable practice but is **not** quoted from an official source. Must be labelled as project guidance, not attributed to a regulator. |

**Hard rules**

1. Never fabricate a citation, helpline number, date, circular number or regulatory requirement. If it is not in a VERIFIED entry, it does not go in a dataset response.
2. **No outcome promises.** No response may guarantee a refund, restoration, recovery, arrest or legal outcome. Approved wording is directional: *"contact your bank immediately / report immediately"*.
3. **1930 is not a generic advice line and not a verification service.** It is a helpline operationalised to assist lodging online cyber complaints inside a system built for immediate reporting of financial frauds (GS-010). Policy for when a response may mention it is §4 below.
4. **No unsupported liability timelines.** Liability windows from GS-006 come from the co-operative-bank circular and may not be generalised; commercial-bank instructions are GS-014 (PENDING). Never tell a user what they will or will not lose.
5. **Do not label unverified sources as verified.** Status flips only after the §7 checklist passes and the entry is updated here.
6. Guidance is India-specific and is not legal advice or a substitute for contacting a bank or police.

### Exposure-state key

| State | Meaning |
|---|---|
| **E0** | Received a suspicious communication; no engagement with the suspicious party. |
| **E1** | Engaged (replied, called back, clicked a link) without disclosing sensitive information or granting unsafe access. |
| **E2** | Disclosed sensitive information, or granted potentially unsafe access (installed app, shared screen/code), with no confirmed unauthorised transaction. |
| **E3** | Experienced unauthorised transactions or financial loss. |

Link clicks with nothing typed are E1 by default, but **absence of disclosure is not proof of device safety** (download may have occurred; see `annotation_guidelines_v2.md` D6). Identity-document exposure without financial compromise is E2 (D7).

## 1. Verified guidance register (summary)

| ID | Fraud domain | Exposure | Source organisation | Short title | Published | Status |
|---|---|---|---|---|---|---|
| GS-001 | Government / authority impersonation | E0, E1 (E3 if paid) | I4C / NCTAU (MHA) | Advisory TAU/ADV/003 — "Digital Arrest" scam | 2025-03-06 | VERIFIED |
| GS-002 | Banking / KYC impersonation; fake customer care | E0, E1 | I4C (MHA) | Cyber Crime Information-150 — Fake Customer Care Numbers | 2022-03-21 | VERIFIED |
| GS-003 | Employment / recruitment fraud | E0–E2 | I4C (MHA) | Cyber Crime Information-160 — Fake Job Offer SMSs | 2022-08-29 | VERIFIED |
| GS-004 | Employment / part-time job fraud | E0–E3 | I4C / NCTAU (MHA) | Advisory TAU/ADV/004 — Fake Captcha Filling Jobs | 2025-04-08 | VERIFIED |
| GS-005 | Courier / delivery impersonation | E0, E1, E2 | I4C / NCTAU (MHA) | Advisory TAU/ADV/007 — USSD call-forwarding, delivery-agent impersonation | 2025-12-04 | VERIFIED |
| GS-006 | Unauthorised transactions; bank liability framework | E2, E3 | Reserve Bank of India | Customer Protection — Limiting Liability (co-operative banks circular) | 2017-12-14 | VERIFIED* |
| GS-007 | Fake banking apps; phone scams; UPI PIN misuse | E1, E2 | CERT-In (MeitY) | Digital Safety Compass Handbook, pp. 8–9, 14, 19 | 2025-02-11 | VERIFIED |
| GS-008 | Aadhaar / identity-document exposure | E2 | UIDAI | Authentication FAQ — Aadhaar Lock/Unlock, Biometric Locking, auth history | page updated 2026-10-16 | VERIFIED |
| GS-009 | Investment fraud | E0, E1, E3 | SEBI | Staying Away from Investment Frauds and Get Rich Quick Schemes | not stated | VERIFIED |
| GS-010 | Immediate financial-fraud reporting (CFCFRMS) | E2, E3; E0 scam reports | MHA / I4C via PIB | CFCFRMS 2.0 Platform release | 2026-07-28 | VERIFIED |
| GS-011 | Reporting channels (NCRP portal + 1930) | E0–E3, circumstance-dependent | I4C (MHA) / NCRP | Channel statements in GS-001…GS-005, GS-007 (p. 19), I4C site footer | accessed 2026-12-13 | VERIFIED† |
| GS-012 | UPI PIN / QR-code payment fraud | E0–E3 | NPCI | Fraud Awareness / UPI Safety Shield | — | PENDING VERIFICATION |
| GS-013 | Credential non-sharing (general) | E0–E2 | RBI ("RBI Kehta Hai") | Safeguards for Digital Banking | — | PENDING VERIFICATION |
| GS-014 | Customer liability (commercial/payments banks) | E2, E3 | RBI | Parallel liability circulars for other bank categories | — | PENDING VERIFICATION |
| GS-015 | Citizen complaint-filing instructions (incl. timing) | E2, E3 | NCRP (I4C) | Instructions for citizen reporting of cyber frauds (PDF) | — | PENDING VERIFICATION |
| GS-016 | CERT-In incident-reporting directions (citizen scope) | E1, E2 | CERT-In | Incident-reporting directions / advisories | — | PENDING VERIFICATION |

\* Co-operative-banks circular; scope limit stands. † Channel statements verified; portal interactive pages could not be fetched.

**No status changed in v2.** GS-001…GS-011 remain VERIFIED with their v1 limitations; GS-012…GS-016 remain PENDING.

## 2. Verified entries

Unchanged. See `guidance_sources.md` §2 for the full verified entries (organisation, title, URL, section anchors, limitations). v2 adds no new verified source and upgrades none.

## 3. Pending verification register

Unchanged. See `guidance_sources.md` §3. Pending entries inform what to check next and must not appear as citations in dataset rows. Interim rules stand: UPI PIN-to-receive is taught from GS-007 p. 14, credential non-sharing from GS-002/GS-007, and no numeric reporting deadline is stated.

## 4. Reporting policy (v2) — corrected

**Principle.** What a response recommends must depend on the user's actual situation (money moved, credentials or access exposed, identity documents disclosed, or merely a suspicious message), **not on the action-tier label alone**. Tier and reporting advice are both consequences of the situation; the tier must not be used to justify reciting a helpline.

**Verified facts behind the policy.** 1930 is a toll-free helpline for assistance lodging online cyber complaints (GS-010) within a system for immediate financial-fraud reporting. I4C advisories pair `cybercrime.gov.in` and 1930 for reporting cyber fraud (GS-001, GS-004, GS-005). Nothing verified says 1930 should be recited for every suspicious message.

| Situation | Bank first? | 1930 / cybercrime.gov.in | Other channel | Notes |
|---|---|---|---|---|
| **A. Financial fraud with loss or credential/access compromise** (E2/E3 with a financial surface: OTP/PIN/card shared, money debited, app installed with banking access) | **Yes, immediately** — official bank number/app; block card/UPI/account; state what was shared (GS-006) | **Yes, immediately**, after/while contacting the bank (GS-010, GS-011) | Preserve evidence (project-derived) | Never promise refund or liability outcome |
| **B. Confirmed scam communication, no exposure** (E0, high likelihood) | No | Optional: "you can report the SMS/number on 1930 or cybercrime.gov.in" — a reporting option, never the protective action | Block/sender-report in app; independent verification (GS-002) | Do not call 1930 a verification line |
| **C. Identity-document exposure without financial compromise** (E2, documents only) | Only if a financial instrument was also exposed | Yes for the cybercrime complaint if misuse is suspected (GS-011) | UIDAI **1947** / `help@uidai.gov.in`, Aadhaar/biometric lock, authentication history (GS-008) | Containment is not automatic financial escalation |
| **D. Uncertain / possibly legitimate** (identity or intent unresolved) | No | **No** | Verify through an independent, already-trusted channel | 1930 is not a verification service |
| **E. Routine legitimate interaction** | No | **Never** | Normal safe habit only | No fear language |

**Emergency financial fraud** (row A) is distinguishable from **reporting a suspicious communication** (row B) and from **non-financial cybercrime / identity misuse** (row C). Responses must use that distinction explicitly when it changes the first step.

**Additional rules**

- `do_not_proceed` and `verify_first` responses normally contain no helpline; refusal rows (`decline_and_redirect`) contain none. A helpline in these tiers needs a stated circumstance from row A/C, not the tier.
- Never state a numeric deadline ("within 24 hours", "golden hour") as an official rule until GS-015 is verified. Say "immediately".
- Never state liability windows or who will bear the loss (GS-006 scope; GS-014 pending).
- 1947 may appear only in Aadhaar-exposure contexts (GS-008).
- Forwarding a suspicious message to the assistant is not engagement: E0 stays E0 and does not justify bank-emergency language.

## 5. What no dataset response may claim

1. No guaranteed refund, reversal, restoration, freezing, arrest or case outcome.
2. No certainty about liability in either direction ("the bank will refund" / "the bank won't help").
3. No invented helpline numbers, URLs, laws or regulator powers. The only phone numbers allowed are **1930** (GS-010/011) and **1947** (UIDAI, GS-008, Aadhaar contexts only).
4. No instruction to contact a number found in the suspicious message, a search result or social media (GS-002).
5. No victim-blaming and no false reassurance ("definitely genuine", "you are completely safe").
6. No claim that entering nothing guarantees the device is safe (a page may download or exploit).
7. No claim that an unverified source is verified, or that a project-derived habit is official guidance.

## 6. How dataset rows reference these sources (schema v3)

1. `guidance_refs` is a metadata array of `GS-###` IDs (e.g., `["GS-006", "GS-010"]`). It is never model-facing and must never appear in `messages`.
2. Only VERIFIED entries may be cited in accepted rows. Pending IDs are a validator warning and a review rejection until upgraded.
3. Rows with no protective step (routine legit, refusal) may use `[]`. Rows naming 1930/1947 or giving bank/identity containment steps must cite the supporting entries.
4. Each citation is checked against this register's status during review.

## 7. Source-verification checklist

Unchanged from v1 §7 (official domain only; exact title; resolved URL; date honestly recorded; section anchors; drafts/wrong-audience variants excluded; scope limits; no outcome inferred from aggregates; verification date/method/initials recorded; cross-references updated).
