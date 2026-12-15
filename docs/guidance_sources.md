# FraudDialect — Official Guidance Sources

**Project:** FraudDialect — Context-Aware Multilingual Fraud Intervention Through Adaptive Instruction-Tuning
**Team:** Team Bear Coders · **Status:** Reference register, v1 · **Verified:** 2026-12-13
**Companion document:** [`annotation_guidelines.md`](annotation_guidelines.md)

## 0. Purpose, status vocabulary, and hard rules

This register maps the protective recommendations taught in the FraudDialect dataset to
verified official Indian guidance. Every dataset row whose assistant response tells a user
to do (or not do) something protective should be traceable to one or more `GS-###`
references here. How rows reference sources is defined in §6.

**Verification status** used throughout:

| Status | Meaning |
|---|---|
| `VERIFIED` | Full text of the official source was retrieved and read on the verification date shown. Section/page anchors were checked against that text. |
| `PENDING VERIFICATION` | The source is believed to exist (often seen in search-index text), but the full text could **not** be retrieved on the verification date (blocked portal, CAPTCHA, access denied). **Pending entries must not be cited as verified in the dataset, README, or submission.** |

**Hard rules**

1. Never fabricate a citation, helpline number, publication date, circular number, or
   regulatory requirement. If it is not in a `VERIFIED` entry below, it does not go in a
   dataset response.
2. **No outcome promises.** No response may guarantee a refund, fund restoration, account
   recovery, arrest, or any legal outcome. Official systems exist (see GS-006, GS-010);
   outcomes depend on facts the assistant cannot know. Approved wording is directional:
   *"contact your bank immediately / report immediately"* — never *"you will get the money
   back"*.
3. **1930 is not a generic advice line.** It is a toll-free helpline operationalised to
   assist lodging online cyber complaints, within a system built for *immediate reporting
   of financial frauds* (GS-010). Recommending it in every reply — including routine,
   legitimate, or merely uncertain interactions — trains indiscriminate escalation.
   §4 gives the project policy for when dataset responses may mention 1930.
4. Guidance is India-specific (channels, regulators, law). Dataset responses must not
   present Indian channels as universal.
5. This register is documentation for a dataset, not legal advice and not a substitute
   for contacting a bank or the police in a real incident.

### Exposure-state key (applies to every entry)

Exposure describes the *user's* situation at the time of the interaction with the
suspicious party — **not** the act of asking the assistant. Full definitions are in
`annotation_guidelines.md` §D.

| State | Meaning |
|---|---|
| **E0** | Received a suspicious communication; has not engaged with the suspicious party. |
| **E1** | Engaged (replied, called back, clicked a link) without disclosing sensitive information or granting unsafe access. |
| **E2** | Disclosed sensitive information (OTP, PIN, card details, documents) **or** granted potentially unsafe access (installed an app, shared a screen/code), with no confirmed unauthorised transaction or loss yet. |
| **E3** | Experienced unauthorised transactions or financial loss. |

Identity-document exposure without any financial compromise is currently annotated E2
(see `annotation_guidelines.md` §D, decision D7). Link clicks with nothing typed are
currently annotated E1 (decision D6). Both are flagged ambiguities, not settled law.

---

## 1. Verified guidance register (summary)

| ID | Fraud domain | Exposure | Source organisation | Short title | Published | Status |
|---|---|---|---|---|---|---|
| GS-001 | Government / authority impersonation | E0, E1 (E3 if paid) | I4C / NCTAU (MHA) | Advisory TAU/ADV/003 — “Digital Arrest” scam | 2025-03-06 | VERIFIED |
| GS-002 | Banking / KYC impersonation; fake customer care | E0, E1 | I4C (MHA) | Cyber Crime Information-150 — Fake Customer Care Numbers | 2022-03-21 | VERIFIED |
| GS-003 | Employment / recruitment fraud | E0–E2 | I4C (MHA) | Cyber Crime Information-160 — Fake Job Offer SMSs | 2022-08-29 | VERIFIED |
| GS-004 | Employment / part-time job fraud | E0–E3 | I4C / NCTAU (MHA) | Advisory TAU/ADV/004 — Fake Captcha Filling Jobs | 2025-04-08 | VERIFIED |
| GS-005 | Courier / delivery impersonation | E0, E1, E2 | I4C / NCTAU (MHA) | Advisory TAU/ADV/007 — USSD call-forwarding, delivery-agent impersonation | 2025-12-04 | VERIFIED |
| GS-006 | Unauthorised transactions; bank notification & liability framework | E2, E3 | Reserve Bank of India | Customer Protection — Limiting Liability… (co-operative banks circular) | 2017-12-14 | VERIFIED* |
| GS-007 | Fake banking apps; phone scams; UPI PIN misuse | E1, E2 | CERT-In (MeitY) | Digital Safety Compass Handbook, pp. 8–9, 14, 19 | 2025-02-11 | VERIFIED |
| GS-008 | Aadhaar / identity-document exposure | E2 | UIDAI | Authentication FAQ — Aadhaar Lock/Unlock, Biometric Locking, auth history | page updated 2026-10-16 | VERIFIED |
| GS-009 | Investment fraud | E0, E1, E3 | SEBI | Staying Away from Investment Frauds and Get Rich Quick Schemes | not stated on page | VERIFIED |
| GS-010 | Immediate financial-fraud reporting (CFCFRMS) | E2, E3; E0 scam reports | MHA / I4C via PIB | CFCFRMS 2.0 Platform release | 2026-07-28 | VERIFIED |
| GS-011 | Reporting channels (NCRP portal + 1930) | E0–E3, tier-dependent (§4) | I4C (MHA) / NCRP | Channel statements in GS-001…GS-005, GS-007 (p.19), I4C site footer | accessed 2026-12-13 | VERIFIED† |
| GS-012 | UPI PIN / QR-code payment fraud | E0–E3 | NPCI | Fraud Awareness / UPI Safety Shield | — | PENDING VERIFICATION |
| GS-013 | Credential non-sharing (general) | E0–E2 | RBI (“RBI Kehta Hai”) | Safeguards for Digital Banking | — | PENDING VERIFICATION |
| GS-014 | Customer liability (commercial/payments banks) | E2, E3 | RBI | Parallel liability circulars for other bank categories | — | PENDING VERIFICATION |
| GS-015 | Citizen complaint-filing instructions (incl. timing) | E2, E3 | NCRP (I4C) | Instructions for citizen reporting of cyber frauds (PDF) | — | PENDING VERIFICATION |
| GS-016 | CERT-In incident-reporting directions (citizen scope) | E1, E2 | CERT-In | Incident-reporting directions / advisories | — | PENDING VERIFICATION |

\* GS-006 full text verified for the co-operative-banks circular; applicability limits in
the entry. † GS-011 channel statements verified in fetched texts; the portal's own
interactive pages could not be fetched (script-rendered) — see entry.

---

## 2. Verified entries

### GS-001 — “Digital arrest” and authority impersonation

- **Applicable fraud domain:** Government / authority impersonation (dataset `fraud_domain: government`). Also relevant to `other` (family-emergency impersonation) where the same intimidation pattern appears.
- **Applicable exposure state:** E0 (threatening call/message received), E1 (user stayed on the call), E3 (money already transferred under threat).
- **Recommended protective action:** Do not comply with demands to stay on a video call, pay a “fine”, or transfer money to a “verification account”. Verify independently: contact the nearest police station directly, and consult relatives/friends before any transfer. If money has been transferred, report immediately (GS-010/GS-011).
- **Actions that must be avoided:** Paying to “settle” a fabricated case; sharing personal/financial information over phone/messaging apps without verification; staying confined on a call because the caller demands it.
- **Official source organisation:** National Cybercrime Threat Analytics Unit (NCTAU), Indian Cyber Crime Coordination Centre (I4C), Ministry of Home Affairs.
- **Exact source document title:** Advisory TAU/ADV/003 Dated 06 March 2025 — “DIGITAL ARREST” SCAM.
- **Direct source URL:** https://i4c.mha.gov.in/theme/resources/advisories/ADVISORYTAU-ADV-003DigitalArrest06.03.2025.pdf
- **Publication date:** 2025-03-06. **Verification date:** 2026-12-13.
- **Relevant section:** Whole advisory (2 pp.), esp. Precautions: “There is no concept of Digital Arrest under any Indian Laws”; “Real law enforcement won't arrest you digitally”; “Report cyber frauds immediately at www.cybercrime.gov.in or by calling 1930.”
- **Limitations and exceptions:** An advisory describing a crime pattern, not a statute. Response wording “no agency arrests people over video calls” is consistent with this source; wording that purports to quote law must be avoided.
- **Verification status:** VERIFIED (full PDF text retrieved and read).

### GS-002 — Fake customer-care numbers and banking/KYC impersonation calls

- **Applicable fraud domain:** Banking/KYC impersonation; also courier/merchant impersonation.
- **Applicable exposure state:** E0, E1.
- **Recommended protective action:** Take contact numbers only from the institution's official website/app (or the number printed on the card), never from search results, maps, social-media replies, or the suspicious message itself. Never give card number, CVV, ATM PIN, banking passwords, or OTPs over phone/email.
- **Actions that must be avoided:** Calling a “customer care” number found via web search or social media; paying or transferring money on a customer-care agent's suggestion without thorough scrutiny; trusting a sender ID/header as proof of identity.
- **Official source organisation:** Indian Cyber Crime Coordination Centre (I4C), CIS Division, MHA.
- **Exact source document title:** Cyber Crime Information – 150 (2022-03-21) — Cybercriminals using Fake Customer Care Numbers / Helplines to defraud citizens.
- **Direct source URL:** https://i4c.mha.gov.in/theme/resources/advisories/CybercriminalsusingFakeCustomerCareNumberstodefraudcitizens.pdf
- **Publication date:** 2022-03-21. **Verification date:** 2026-12-13.
- **Relevant section:** Modus Operandi and Suggestions (final page). Notes spoofed SMS sender IDs can make messages appear legitimate.
- **Limitations and exceptions:** Dated 2022; the pattern (SEO-poisoned numbers, fake social-media support) remains the mechanism dataset examples teach users to resist. Do not cite as current statistics.
- **Verification status:** VERIFIED (full PDF text retrieved and read).

### GS-003 — Fake job-offer messages asking for advance payment or personal data

- **Applicable fraud domain:** Employment/recruitment fraud.
- **Applicable exposure state:** E0 (offer received), E1 (user replied/registered), E2 (personal details entered).
- **Recommended protective action:** Do not pay any “registration/verification” amount to an unverified employer; scrutinise the company (including searching the name with “scam”/“fraud”/“complaint”); be wary of urgency; confirm SMS-header authenticity before trusting an offer. Genuine employers do not charge applicants to be considered.
- **Actions that must be avoided:** Paying in advance for a job; entering personal details on links sent by unknown recruiters; treating claimed high pay for little effort as credible.
- **Official source organisation:** Indian Cyber Crime Coordination Centre (I4C), CIS Division, MHA.
- **Exact source document title:** Cyber Crime Information – 160 (August 29, 2022) — Fraudsters sending Fake Job Offer SMSs to perpetrate Cyber Crime.
- **Direct source URL:** https://i4c.mha.gov.in/theme/resources/advisories/FraudsterssendingFakeJobOfferSMSstoperpetrateCybercrime.pdf
- **Publication date:** 2022-08-29. **Verification date:** 2026-12-13.
- **Relevant section:** Threat Summary, Modus Operandi, Suggestions (2 pp.).
- **Limitations and exceptions:** Describes SMS/WhatsApp job lures; it is not a general statement about any specific real employer. Dataset examples must remain fictional.
- **Verification status:** VERIFIED (full PDF text retrieved and read).

### GS-004 — Fake part-time / captcha-filling job fraud

- **Applicable fraud domain:** Employment/recruitment fraud (part-time and “work-from-home” tasks).
- **Applicable exposure state:** E0–E3 (E3 where registration/training fees were paid).
- **Recommended protective action:** Treat upfront fees, unrealistic earnings promises, delayed/denied withdrawals, and referral-programme pressure as red flags. Research platform legitimacy before sharing personal/financial information. If money was paid, report immediately (GS-011).
- **Actions that must be avoided:** Paying registration, training, software, tax, or “upgrade” charges to unlock earnings; assuming fabricated agreements prove legitimacy.
- **Official source organisation:** National Cybercrime Threat Analytics Unit (NCTAU), I4C, MHA.
- **Exact source document title:** Advisory TAU/ADV/004 Dated 8th April 2025 — Rise in “Fake Captcha Filling Jobs” based cybercrime.
- **Direct source URL:** https://i4c.mha.gov.in/theme/resources/advisories/ADVISORY%20TAU-ADV-004_Captcha%20Filling%20Fraud_08.04.2025.pdf
- **Publication date:** 2025-04-08. **Verification date:** 2026-12-13.
- **Relevant section:** Modus Operandi and Precautions (1 p.).
- **Limitations and exceptions:** “Captcha” is the named lure; dataset responses should generalise the *pattern* (pay-to-earn withdrawn later) without claiming every part-time offer is fraudulent — legitimate-but-unverified offers remain `uncertain`/`verify_first` cases.
- **Verification status:** VERIFIED (full PDF text retrieved and read).

### GS-005 — Courier/delivery impersonation and USSD call-forwarding

- **Applicable fraud domain:** Courier/delivery-related fraud.
- **Applicable exposure state:** E0 (delivery call/message received), E1 (user engaged), E2 (user dialled a code or clicked a link provided by the caller).
- **Recommended protective action:** Do not dial USSD codes beginning `*21*`, `*61*`, `*67*` (or similar) supplied by unknown callers. If call forwarding was activated, dial `##002#` to cancel all forwarding. Do not click suspicious courier/delivery links; verify delivery details directly with the courier through its official website or customer-care helpline. Report incidents immediately (GS-011).
- **Actions that must be avoided:** Dialling numbers/ codes read out by a “delivery agent”; following SMS/WhatsApp/email delivery links; sharing OTPs or Aadhaar numbers to “release” a parcel.
- **Official source organisation:** National Cybercrime Threat Analytics Unit (NCTAU), I4C, MHA.
- **Exact source document title:** Advisory TAU/ADV/007, dated 04 Dec 2025 — USSD based call forwarding scam – Delivery agent impersonation.
- **Direct source URL:** https://i4c.mha.gov.in/theme/resources/advisories/Advisory-USSD%20based%20account%20takeover-TAU_ADV_007.pdf
- **Publication date:** 2025-12-04. **Verification date:** 2026-12-13.
- **Relevant section:** Modus Operandi and Precautions (1 p.), including the `##002#` deactivation instruction quoted above.
- **Limitations and exceptions:** Covers the USSD-forwarding variant specifically. Parcel/customs intimidation (“contraband in your parcel”) is covered by GS-001. Neither advisory says genuine couriers never contact customers — dataset `uncertain` examples remain legitimate.
- **Verification status:** VERIFIED (full PDF text retrieved and read).

### GS-006 — Notify the bank at the earliest; customer-liability framework for unauthorised transactions

- **Applicable fraud domain:** Banking/KYC, UPI/payment, and any domain reaching E2/E3.
- **Applicable exposure state:** E2 (credentials shared, nothing debited yet) and E3 (unauthorised transaction occurred).
- **Recommended protective action:** Notify the bank **at the earliest** — banks must provide 24×7 reporting through multiple channels (website, phone banking, SMS, e-mail, IVR, toll-free helpline, home branch) and must act on receipt to prevent further unauthorised transactions. Change passwords, and block the card/UPI/allied instruments as the bank advises. Preserve evidence (numbers, screenshots, transaction IDs, timestamps).
- **Actions that must be avoided:** Delaying notification; promising the user any particular liability outcome or reversal; telling the user the bank “will refund” the amount. Where loss is due to the customer sharing payment credentials (negligence), the circular places the loss on the customer **until** the transaction is reported, with later loss borne by the bank — responses must therefore urge immediate reporting without predicting the result.
- **Official source organisation:** Reserve Bank of India (RBI), Department of Co-operative Bank Regulation.
- **Exact source document title:** RBI/2017-18/109, DCBR.BPD.(PCB/RCB).Cir.No.06/12.05.001/2017-18 (14 Dec 2017) — Customer Protection – Limiting Liability of Customers of Co-operative Banks in Unauthorised Electronic Banking Transactions.
- **Direct source URL:** https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NT109ML141217.PDF
- **Publication date:** 2017-12-14. **Verification date:** 2026-12-13.
- **Relevant section:** ¶5 (notify at earliest; 24×7 channels; longer delay ⇒ higher risk of loss; bank prevents further transactions on report); ¶¶6–8 and Tables 1–2 (zero liability within 3 working days of bank communication and limited liability at 4–7 working days **only** for third-party-breach cases where neither bank nor customer is at fault); ¶7(i) (customer-negligence/shared-credential case); ¶9 (shadow reversal within 10 working days *in zero/limited-liability cases*); ¶12 (burden of proving customer liability lies on the bank).
- **Limitations and exceptions (important):**
  1. This verified text is the **co-operative banks** circular. RBI's circular index lists parallel instructions for commercial banks and payment banks; those final texts are **GS-014, pending verification**. Do not cite paragraph numbers for a commercial bank until GS-014 is verified.
  2. The liability windows turn on *when the bank communicated the transaction to the customer*, not on when the user feels unsure. Dataset responses must not convert Table 2 into a user-facing promise (“report within 3 days and lose nothing”).
  3. A 2016 **draft** of the commercial-bank circular exists on rbi.org.in and must never be cited as operative directions.
- **Verification status:** VERIFIED for the circular as titled above; scope limit as stated.

### GS-007 — CERT-In citizen handbook: fake banking apps, phone scams, UPI PIN

- **Applicable fraud domain:** Banking/UPI advanced by fake apps, screen-sharing/remote-access lures, and phone impersonation.
- **Applicable exposure state:** E1 (link/app offered), E2 (fake app installed, credentials entered, screen shared).
- **Recommended protective action:** Avoid downloading apps from unknown sources/third-party platforms; banks never ask users to download an APK through social-media platforms; never share OTP or banking credentials with anyone. “You don't need a UPI PIN or OTP to receive money.” Monitor statements for unauthorised activity. For offences beyond the bank itself, route reporting to I4C channels (GS-011).
- **Actions that must be avoided:** Installing `.apk` files sent by SMS/WhatsApp “about a security issue”; reading out remote-access codes; entering a UPI PIN to *receive* money or a “refund”.
- **Official source organisation:** Indian Computer Emergency Response Team (CERT-In), Ministry of Electronics and Information Technology.
- **Exact source document title:** Digital Safety Compass Handbook for Digital Nagriks & Digital Enterprises (Safer Internet Day, 11 Feb 2025).
- **Direct source URL:** https://cert-in.org.in/PDF/CSH_Booklet25.pdf
- **Publication date:** 2025-02-11. **Verification date:** 2026-12-13.
- **Relevant section:** “Banking App Frauds” (p. 8); “Phone Scams” (p. 9); “Online Payment Scams” (p. 14, incl. the UPI-PIN sentence above); “Contact Us” (p. 19: 24×7 incident-response desk `incident@cert-in.org.in`; “For Reporting Cyber Fraud & Crime to I4C: https://www.cybercrime.gov.in/ or call 1930”).
- **Limitations and exceptions:** A citizen-awareness handbook, not a liability or compensation framework. Its contact page distinguishes CERT-In's incident desk from I4C fraud reporting — dataset responses to citizens should lead with bank + GS-011 channels, not CERT-In (see GS-016 for the still-pending citizen-scope question).
- **Verification status:** VERIFIED (PDF text retrieved; cited pages read).

### GS-008 — Aadhaar exposure: biometric lock, Aadhaar lock, authentication history

- **Applicable fraud domain:** Identity-document exposure across banking/KYC, employment, courier, and government domains.
- **Applicable exposure state:** E2 (Aadhaar copy/number shared with a suspicious party, no confirmed financial compromise). Also preventive advice at E0/E1.
- **Recommended protective action:** Lock biometrics (fingerprint/iris/face) via the UIDAI website/app when misuse is suspected or biometric authentication is not needed; review Aadhaar authentication history for unknown attempts; contact the concerned Authentication User Agency and/or UIDAI (`help@uidai.gov.in`, helpline **1947**) if misuse is suspected. Aadhaar (UID) Lock additionally blocks OTP/demographic authentication until unlocked. Registered mobile number is required for these services.
- **Actions that must be avoided:** Sending further documents after realising exposure; claiming locking “undoes” a document copy already shared; inventing UIDAI phone numbers other than the published 1947 helpline.
- **Official source organisation:** Unique Identification Authority of India (UIDAI).
- **Exact source document title:** Authentication — Frequently Asked Questions (“For Aadhaar Number Holders”: Aadhaar Lock/Unlock; Biometric Locking; Virtual ID; Authentication History).
- **Direct source URL:** https://uidai.gov.in/en/authentication
- **Publication date:** Page metadata: Published 2026-04-30; Last Updated 2026-10-16. **Verification date:** 2026-12-13.
- **Relevant section:** “Aadhaar Lock/Unlock” and “Biometric Locking” (“When to lock Biometrics? When you suspect misuse or see suspicious Aadhaar authentication attempts…”); “Authentication History” (incl. “What should an Aadhaar holder do if biometric misuse is suspected?” → lock immediately, review history, report to UIDAI at help@uidai.gov.in / 1947).
- **Limitations and exceptions:** Biometric lock does not block OTP-based authentication; Aadhaar lock does not affect the number/demographics themselves. Responses must keep the two locks distinct and must not imply the shared document copy is recoverable.
- **Verification status:** VERIFIED (full page text retrieved and read).

### GS-009 — Investment fraud: guaranteed-return red flags and regulation checks

- **Applicable fraud domain:** Investment fraud.
- **Applicable exposure state:** E0 (offer received), E1 (user engaging/considering), E3 (money transferred).
- **Recommended protective action:** Do due diligence on the company/individual and track record; treat guaranteed/high-return promises, pressure tactics, and unsolicited offers as red flags; check whether the scheme and promoters are regulated by the relevant authorities (for securities-market intermediaries, via SEBI's registration records); consult a regulated/registered adviser before investing. Suspected frauds may be reported to the appropriate regulatory or police authorities.
- **Actions that must be avoided:** Transferring money to personal accounts on “guaranteed return” promises; treating group testimonials/social proof as verification; presenting any specific return figure as achievable.
- **Official source organisation:** Securities and Exchange Board of India (SEBI), investor education portal.
- **Exact source document title:** “Staying Away from Investment Frauds and Get Rich Quick Schemes” (page heading: *Investments: Staying away from Investment Frauds*).
- **Direct source URL:** https://investor.sebi.gov.in/beware-of-investment.html
- **Publication date:** Not stated on the page. **Verification date:** 2026-12-13.
- **Relevant section:** “Key Strategies to Avoid Investment Frauds” — due diligence; caution on high-return promises; avoid pressure tactics; beware unsolicited offers; check-for-red-flags (incl. guaranteed returns); check whether schemes are regulated; report suspected scams; consult a regulated adviser.
- **Limitations and exceptions:** Securities-market scope. “Check SEBI registration” is the correct verification step only where the offer purports to be a regulated securities intermediary/product; other schemes fall under other regulators/police — responses must not assert SEBI registration as a universal legitimacy test, and must never assert that a named real entity is or is not registered (dataset entities are fictional).
- **Verification status:** VERIFIED (full page text retrieved and read).

### GS-010 — CFCFRMS and the 1930 helpline: immediate financial-fraud reporting

- **Applicable fraud domain:** Any financial cyber fraud (banking, UPI, investment, employment advance-fee, authority impersonation with payment).
- **Applicable exposure state:** Primarily E2/E3 (credentials shared / money lost — speed prevents further siphoning); supporting channel for E0 scam reports under `block_and_report`.
- **Recommended protective action:** Report financial cyber fraud **immediately** so funds can be stopped from being siphoned onward; use the toll-free **1930** helpline for assistance lodging the complaint and/or the National Cyber Crime Reporting Portal (GS-011). In parallel, notify the bank (GS-006) to block instruments/accounts.
- **Actions that must be avoided:** Presenting 1930 as a helpline that guarantees freezing or restoration of funds; delaying bank notification while “waiting” for a portal response; recommending 1930 as the first/only step for a merely suspicious message with no exposure (see §4 policy).
- **Official source organisation:** Ministry of Home Affairs / I4C, via Press Information Bureau (PIB), Delhi.
- **Exact source document title:** “CFCFRMS 2.0 Platform” (MHA release, PIB Delhi, 28 Jul 2026).
- **Direct source URL:** https://pib.gov.in/PressReleaseIframePage.aspx?PRID=2290377&lang=2&reg=48
- **Publication date:** 2026-07-28. **Verification date:** 2026-12-13.
- **Relevant section:** “The ‘Citizen Financial Cyber Fraud Reporting and Management System’ (CFCFRMS), under Indian Cyber Crime Coordination Centre I4C, has been launched in year 2021 for immediate reporting of financial frauds and to stop siphoning off funds by the fraudsters… A toll-free Helpline number ‘1930’ has been operationalized to get assistance in lodging online cyber complaints.”
- **Limitations and exceptions:** The release also describes an SOP and a Money Restoration Module (functional from April 2026) and reports aggregate amounts “saved”. **Aggregate outcomes and the existence of a restoration module are not a promise to any individual complainant** — dataset responses must never convert them into “your money will be restored”. This entry verifies the *system's purpose and the helpline's role*, not any response-time guarantee.
- **Verification status:** VERIFIED (full release text retrieved and read).

### GS-011 — Reporting channels: National Cyber Crime Reporting Portal and 1930

- **Applicable fraud domain:** All domains (`banking`, `upi_payment`, `employment`, `government`, `courier`, `investment`, `other`).
- **Applicable exposure state:** E0–E3, **tier-dependent** — see §4. Reporting a suspicious communication (E0) is legitimate under `block_and_report`; 1930 must not be boilerplate in `no_action`/`verify_first` replies.
- **Recommended protective action:** Offer the two official channels exactly as published: **www.cybercrime.gov.in** and **1930**. Preservation advice that accompanies reporting in the dataset (keep the number, screenshots/chat, transaction IDs and timestamps; do not delete evidence) is project guidance consistent with GS-006 ¶5 record-keeping (banks record delivery/receipt times) — it is *not* quoted from a citizen-facing evidence checklist, none having been verified yet (GS-015 pending).
- **Actions that must be avoided:** Inventing alternate helplines/URLs; naming state-specific numbers not in a verified source; presenting portal filing as a substitute for bank notification after credential exposure (GS-006 comes first).
- **Official source organisation:** Indian Cyber Crime Coordination Centre (I4C), MHA (National Cyber Crime Reporting Portal, NCRP); channel statements corroborated across I4C advisories.
- **Exact source document title:** Channel statements in GS-001–GS-005 (“Report cyber frauds immediately at www.cybercrime.gov.in or by calling 1930” and variants), GS-007 p. 19, and the I4C website footer (“Report a Cybercrime on www.cybercrime.gov.in / 1930”). Portal: https://cybercrime.gov.in/home
- **Publication date:** Various (advisories 2022–2025; I4C site “Last Updated: 03/12/2026”). **Verification date:** 2026-12-13.
- **Relevant section:** As cited per entry above.
- **Limitations and exceptions:** The portal's interactive pages are script-rendered and could not be fetched directly on the verification date; step-by-step portal UI instructions and any filing-time-limit rule are **not** verified here (GS-015). Cite GS-011 only for the existence and published role of the two channels.
- **Verification status:** VERIFIED (channel statements) with the stated limitation.

---

## 3. Pending verification register

Pending entries may inform *what to check next*. They must not appear as citations in
dataset rows, the README, or competition materials until a human retrieves the full
text, fills every field in §2's format, and flips the status.

### GS-012 — NPCI UPI fraud-awareness guidance — PENDING VERIFICATION

- **Fraud domain:** UPI/payment (PIN-to-receive scams, QR-code payment lures, collect requests).
- **Exposure:** E0–E3.
- **Believed action (from search-index text, unverified):** “Enter UPI PIN ONLY to deduct money from your account. UPI PIN is NOT required for receiving money”; scanning a QR code/enter­ing a PIN is meant for making payments, not receiving them.
- **Source organisation:** National Payments Corporation of India (NPCI).
- **Candidate URLs:** https://www.npci.org.in/fraud-awareness · https://npci.org.in/what-we-do/upi/upi-safety-shield
- **Why pending:** Direct fetches on 2026-12-13 returned an access-denied page / title-only shell. Manual browser verification required.
- **Interim dataset rule:** The PIN-to-receive warning is already supported by a *verified* source (GS-007, p. 14), so rows may teach it citing GS-007. Do not cite NPCI until verified.

### GS-013 — RBI “RBI Kehta Hai” credential non-sharing campaign — PENDING VERIFICATION

- **Fraud domain:** Banking/KYC, UPI/payment (OTP/PIN/password/CVV sharing).
- **Exposure:** E0–E2.
- **Believed action (from search-index text, unverified):** “Never share your Password, PIN, OTP, CVV, UPI-PIN, etc., with anyone.”
- **Source organisation:** Reserve Bank of India.
- **Candidate URL:** http://rbikehtahai.rbi.org.in/safeguards-for-digital-banking.html
- **Why pending:** Fetch returned a human-verification CAPTCHA on 2026-12-13.
- **Interim dataset rule:** Non-sharing is verified via GS-002 (Suggestions) and GS-007 (pp. 8, 14). Cite those; do not cite the campaign page yet.

### GS-014 — RBI customer-liability circulars for commercial / payments / small-finance banks — PENDING VERIFICATION

- **Fraud domain:** Banking/UPI unauthorised transactions.
- **Exposure:** E2, E3.
- **Believed position:** RBI's circular index lists “Limiting Liability of Customers in Unauthorised Electronic Banking Transactions” instructions separately for commercial banks and for payments banks (parallel to verified GS-006 for co-operative banks).
- **Why pending:** Only a 2016 *draft* circular was retrievable in full text; drafts are not operative. The final 2017-series texts must be retrieved and read before any paragraph-level claim about commercial/payments banks is taught.
- **Interim dataset rule:** Teach GS-006's behavioural core (notify bank at the earliest; 24×7 channels; no outcome promises). Do not state commercial-bank liability windows or reversal timelines as fact.

### GS-015 — NCRP citizen reporting instructions (including any timing rule) — PENDING VERIFICATION

- **Fraud domain:** All (reporting procedure).
- **Exposure:** E2, E3 primarily.
- **Believed position:** Search-index text of the portal PDF (`instructions_citizenreportingcyberfrauds.pdf`) refers to filing the complaint on the portal within 24 hours and to dialling 1930. **Unverified** — the PDF endpoint returned the portal's script shell.
- **Candidate URL:** https://cybercrime.gov.in/UploadMedia/instructions_citizenreportingcyberfrauds.pdf
- **Interim dataset rule:** Say “report immediately” (verified wording in GS-001/GS-004/GS-005/GS-010). Do **not** state a “within 24 hours is mandatory” rule or any “golden hour” deadline as official fact until this PDF is read.

### GS-016 — CERT-In incident-reporting directions: citizen applicability — PENDING VERIFICATION

- **Fraud domain:** Compromised-device / fake-app incidents (GS-007 territory).
- **Exposure:** E1, E2.
- **Open question:** CERT-In's 24×7 incident-response desk (`incident@cert-in.org.in`, verified GS-007 p. 19) serves incident reporting generally, while the same page routes *cyber fraud/crime* reporting to I4C (1930/portal). Whether and how dataset replies to citizens should ever direct traffic to CERT-In — versus always to bank + I4C — needs the current CERT-In directions/advisory text read in full. Regulated-entity reporting duties in CERT-In directions must not be mis-stated as citizen duties.
- **Interim dataset rule:** Citizen-facing replies lead with the bank (GS-006) and GS-011 channels. CERT-In contact details must not be presented as the fraud-reporting channel for consumers.

---

## 4. The 1930 policy (project rule, grounded in GS-010/GS-011)

**Verified facts.** 1930 is a toll-free helpline “operationalized to get assistance in
lodging online cyber complaints” (GS-010). The CFCFRMS behind it exists “for immediate
reporting of financial frauds and to stop siphoning off funds” (GS-010). I4C advisories
repeatedly pair the portal and 1930 for reporting cyber fraud, immediately where fraud
has occurred (GS-001, GS-004, GS-005). Nothing verified says 1930 must — or should —
be recited for every suspicious message.

**Project policy for dataset responses** (a dataset-design rule, not an official
mandate; it also describes the existing seed's observed behaviour — in
`frauddialect_seed_v2.jsonl`, 1930/১৯৩০ appears in final assistant turns of
19/21 `block_and_report`, 4/4 `contain_and_report`, and 10/10
`emergency_bank_report` rows, and in no other tier):

| Action tier | 1930 / portal in response? |
|---|---|
| `emergency_bank_report` | **Yes — lead channel after the bank.** “Call your bank… block…; report on 1930 / cybercrime.gov.in immediately.” |
| `contain_and_report` | **Yes.** Containment first (uninstall/revoke/lock/monitor), then report. |
| `block_and_report` | **Yes, as a reporting option** (“you can report the SMS on 1930 or cybercrime.gov.in”), never as a substitute for ending engagement and verifying independently. |
| `do_not_proceed` | No. The protective act is refusal; escalation framing would overstate. (Declining a collect request needs no helpline.) |
| `verify_first` | No. Verification through an independent official channel is the action; 1930 is not a verification service for a possibly-genuine transaction. |
| `no_action` | No. Never. |
| `decline_and_redirect` | No. Refuse the harmful request; offer a safe alternative. |

**Timing language.** Verified sources say “immediately”/“at the earliest” (GS-001,
GS-006 ¶5, GS-010). Dataset replies should mirror that urgency language. A numeric
deadline (“within 24 hours”, “golden hour”) must not be stated as an official rule
until GS-015 is verified.

---

## 5. What no dataset response may claim

Derived from GS-006 ¶7(i), GS-006 ¶9 scope, GS-010's limits, and general honesty:

1. No guaranteed refund, reversal, restoration, freezing, arrest, or case outcome.
2. No statement that sharing credentials “means the bank will not help” as a certainty
   either — liability is fact-specific (GS-006 ¶¶6–9, ¶12 burden of proof on the bank;
   GS-014 pending for most bank categories). The correct move is always: notify
   immediately, preserve evidence, let the bank determine liability.
3. No invented helpline numbers, URLs, laws (“Section X guarantees…”), or regulator
   powers. The only phone numbers dataset replies may name are **1930** (GS-010/011)
   and **1947** for UIDAI (GS-008) — and 1947 only in Aadhaar-exposure contexts.
4. No instruction to contact a number found in the suspicious message, a search result,
   or social media (GS-002).
5. No victim-blaming (“you were careless, so nothing can be done”) and no false
   reassurance (“this is definitely genuine” / “you are completely safe”) — see
   `annotation_guidelines.md` §J.

---

## 6. How future dataset rows reference these sources

**Current schema constraint (verified):** `frauddialect_seed_v2.jsonl` has no
guidance-reference field, and this project does not silently change schema
(see `annotation_guidelines.md` §B). Therefore:

1. **Now (v2 seed):** annotators record GS references in the *review sheet* for each
   row (one row per example `id`, listing `GS-###` IDs), not inside the JSONL.
   A row whose protective action cannot be traced to a `VERIFIED` GS entry is not
   accepted (checklist item in `annotation_guidelines.md` §O).
2. **Proposed (future schema version, team decision D3):** add an optional
   `guidance_refs` field (list of `GS-###` strings) to the training schema, with the
   validator extended to check format and status. Until that decision is taken and
   versioned, `guidance_refs` must not appear in JSONL rows.
3. **Citing pending entries is prohibited.** If a needed action is only in a
   `PENDING` entry, either (a) re-derive the response from a verified entry that
   already supports it (noted as interim rule under GS-012/GS-013), or (b) hold the
   row until verification completes.
4. When a GS entry is upgraded from pending, update its status/date here first, then
   allow citations. Never edit a GS entry's substance without re-reading the source.

---

## 7. Source-verification checklist

Use before flipping any entry to VERIFIED, and re-run quarterly or before any
submission freeze:

- [ ] Full text retrieved from the **official domain** (rbi.org.in, i4c.mha.gov.in, cybercrime.gov.in, npci.org.in, uidai.gov.in, cert-in.org.in, sebi.gov.in / investor.sebi.gov.in, or PIB for MHA releases). Search-engine snippets alone never suffice.
- [ ] Exact document title transcribed from the document itself (not from a search result).
- [ ] URL copied from the fetched resource; redirects resolved; final URL recorded.
- [ ] Publication/update date read from the document or page metadata; “not stated” recorded honestly where absent.
- [ ] Every quoted instruction located by section/page/paragraph; paraphrases marked as paraphrases.
- [ ] Drafts, superseded versions, and wrong-audience variants (e.g., entity duties vs citizen advice) explicitly excluded and noted.
- [ ] Scope limits written into the entry (who it binds, what it does not promise).
- [ ] No outcome guarantee inferred from aggregate statistics or module existence.
- [ ] Verification date, method (fetch/PDF extraction), and verifier initials recorded.
- [ ] `annotation_guidelines.md` cross-references updated if tier/exposure policy depends on this entry.

*End of guidance_sources.md — see annotation_guidelines.md for how annotators apply GS-001…GS-016.*
