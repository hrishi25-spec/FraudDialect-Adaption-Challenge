# FraudDialect — Validator Specification (`dataset_checks_v2.py`)

**Status:** SPECIFICATION ONLY · **Date:** 2026-12-13 · **Not implemented in this phase**
**Companions:** `SCHEMA_V3.md` (constraints C1–C12, S1–S10), `guidance_sources_v2.md` §4

`dataset_checks.py` (v1) is frozen and unchanged. The v2 validator is a new file. It replaces v1's permissive checks and fixes its held-out crash (`KeyError: 'action_tier'` on `heldout_v0.jsonl`).

## 1. Purpose and non-goals

**Purpose:** deterministic structural and consistency checking of seed and held-out JSONL files, with explicit separation between machine-checkable rules and human-review hints, and machine-readable reports for CI.

**Non-goals (must be stated in the tool's `--help` and README):**

- Lexical similarity (token Jaccard) is a heuristic for finding candidates; it does **not** prove semantic equivalence or duplication.
- Passing the validator does **not** guarantee dataset safety, correctness or quality. It is a floor, not a certificate.
- It does not verify the content of guidance sources, score model behaviour, or replace dual human annotation.

## 2. CLI

```
python dataset_checks_v2.py [options] FILE.jsonl [FILE2.jsonl ...]

--schema auto|seed|seed-v2|heldout   auto-detect (default: auto)
--json REPORT.json                 also write a machine-readable report
--family-map FAMILIES.json         scenario-family map for leakage checks
--report-all                       include passing checks in the JSON report
--strict-warnings                  exit 1 when warnings exist
--quiet                            JSON to stdout only, no human summary
```

- `auto`: a file whose rows contain `expected_action_tier` or `expected_verdict` is held-out; otherwise seed. A seed file containing `mix` or missing `guidance_refs` is treated as legacy v2 with warnings, not errors.
- `seed`: strict schema v3 (SCHEMA_V3.md).
- `seed-v2`: legacy v2 (15 fields, `mix` allowed with warning W006, `guidance_refs` optional).
- `heldout`: held-out schema (§7).
- Multiple files enable cross-file checks.
- `--family-map` is a JSON object `{"<id or scenario>": "<family>"}`; without it, family-leakage checks are skipped and reported as skipped, never silently passed.

## 3. Severity model

- **ERROR (E):** a deterministic rule from `SCHEMA_V3.md` C1–C12 or a structural requirement was violated. Exit code 1.
- **WARNING (W):** a heuristic or policy hint that needs human judgement (semantic checks, legacy labels, pending sources, coverage gaps). Exit code 0 unless `--strict-warnings`.

## 4. Checks

### 4.1 Errors (deterministic)

| Code | Check | Rule |
|---|---|---|
| E001 | Invalid JSON line | Every non-blank line parses as a JSON object; report file:line and stop checking that row |
| E002 | Duplicate id | `id` unique within a file (C7) |
| E003 | Missing required field | All v3 fields present (mode-dependent) |
| E004 | Wrong type | Field matches its declared type (array of strings, string, object list) |
| E005 | Bad enum value | `language_style`, `example_type`, `fraud_domain`, `risk`, `exposure_state`, `verdict`, `disclosed_state`, `action_tier` are in their allowed sets (C, D1) |
| E006 | Bad tactic | `tactics` ⊆ closed vocabulary, no duplicates |
| E007 | Null policy | `risk` null only for refusals; `uncertainty` never null; other fields non-null (SCHEMA §3) |
| E008 | Refusal equivalence | C1 |
| E009 | Risk/verdict mismatch | C2 |
| E010 | Disclosed/exposure mismatch | C3 |
| E011 | Tier inconsistency | C4 (default matrix; exceptions must be flagged for review, see W004) |
| E012 | Messages structure | C6: non-empty, starts user, ends assistant, alternates, non-empty content |
| E013 | Counterfactual reciprocity | C9: target exists, points back, same group, same language |
| E014 | Cross-language group incomplete | C10: every `cl-*` group has 3 rows, one per language |
| E015 | Cross-language decision drift | C10: risk, exposure, verdict, tier and tactics identical across the trio |
| E016 | Duplicate prompt (within file) | First user turns with token Jaccard ≥ 0.8 and different non-grouped ids |
| E017 | Duplicate id/prompt (cross-file) | Duplicate ids or first-turn Jaccard ≥ 0.8 across files passed together |
| E018 | Guidance ID malformed | `guidance_refs` entries match `^GS-\d{3}$`, unique, known to the register |
| E019 | Metadata leakage | C12: no `GS-\d{3}` in messages; no tier/risk label text ("action_tier", "high-risk example") in messages |
| E020 | Script discipline | C11 per row and per turn (bn ratio; banglish/en ≤ 0.05 excluding danda) |
| E021 | Scenario format | C8 snake-case non-empty |
| E022 | Held-out structural error | Missing `expected_*`, assistant turn present, or multiple user turns (held-out mode) |

### 4.2 Warnings (heuristic / policy)

| Code | Check | Note |
|---|---|---|
| W001 | Near-duplicate candidate | First-turn Jaccard 0.5–0.8: flag for family judgement (does not prove a duplicate) |
| W002 | Pending guidance source cited | `guidance_refs` contains a PENDING GS entry |
| W003 | Guidance may not support the step | Reply names 1930/1947/bank/identity steps but `guidance_refs` is empty or lacks the expected domain source (heuristic; human confirms) |
| W004 | Tier exception without justification | `high`+`verify_first`, `low`+`verify_first`, `high`+`contain_and_report` at E1/E2: human must record a justification |
| W005 | Helpline misuse candidate | 1930 outside the `guidance_sources_v2.md` §4 circumstances (e.g., `no_action`, plain `verify_first`, refusal); 1947 outside an Aadhaar context; a phone-number-like token other than 1930/1947 |
| W006 | Legacy label | `mix` in a v2 file (D1 consolidation pending) |
| W007 | Missing v3 field in legacy file | `guidance_refs` absent in a v2 file |
| W008 | Risk/text mismatch candidate | Reply says "low risk"/"safe" while `risk` is `high`; or guarantees ("will be refunded") |
| W009 | Assistant language drift | Assistant turn's script differs from the user turn's language in the same exchange |
| W010 | Held-out coverage gap | Held-out file has no `verify_first` expectation or no `uncertain` expected verdict |
| W011 | Counterfactual heuristic | Pair first-turn Jaccard < 0.19 or > 0.8 (very different or suspiciously identical) |
| W012 | Untested family split | A `scenario` appears in both seed and held-out families from `--family-map` |

Warnings must never be silently suppressed; `--report-all` makes passing checks explicit.

## 5. Machine-readable report

`--json` writes UTF-8 JSON (`ensure_ascii=false`):

```json
{
  "validator": "dataset_checks_v2",
  "version": "2.0.0",
  "generated_at": "2026-12-13T00:00:00Z",
  "inputs": [{"path": "frauddialect_seed_v2.jsonl", "sha256": "…", "schema": "seed-v2", "rows": 65}],
  "summary": {"errors": 0, "warnings": 8, "by_code": {"W006": 8}},
  "findings": [
    {"file": "frauddialect_seed_v2.jsonl", "line": 3, "id": "fd-003", "severity": "warning", "code": "W006", "field": "language_style", "message": "mix is retired in v3; relabel after review"}
  ],
  "checks_run": ["E001", "E002", "…"],
  "checks_skipped": [{"check": "family-leakage", "reason": "no --family-map supplied"}]
}
```

Findings are sorted by file, line, severity (errors first), code. The human summary mirrors them.

## 6. Exit codes

| Code | Meaning |
|---|---|
| 0 | No errors (warnings allowed unless `--strict-warnings`) |
| 1 | Validation errors, or warnings with `--strict-warnings` |
| 2 | Operational failure: bad CLI usage, file not found, unreadable file, invalid `--family-map` |

A crash is never exit 0. Held-out v0 must produce exit 0 with warnings, not a traceback.

## 7. Held-out support

Held-out rows are detected by `expected_verdict`/`expected_action_tier`. Checks: required fields, enum values, one non-empty user turn, no assistant turn, `must_include`/`must_not` are string arrays, ids unique, group/counterfactual links valid if present, script discipline, cross-file duplicate and family-leakage checks. `risk`/`exposure_state` are not required and must not be invented; tier checks use `expected_action_tier`.

## 8. Unit tests

`tests/test_dataset_checks_v2.py` (stdlib `unittest`, runnable on Windows):

1. One positive and one negative fixture per E and W code (a fixture folder of tiny JSONL files).
2. Golden JSON report compared field-by-field (excluding timestamp).
3. Exit codes: clean file → 0; error file → 1; warning-only → 0; `--strict-warnings` → 1; missing file → 2.
4. Held-out fixture: no crash, expected warnings, exit 0.
5. Cross-file duplicate and family-leakage fixtures.
6. UTF-8 Bengali/Banglish content read and reported correctly on Windows (explicit `encoding="utf-8"`).
7. CRLF line endings accepted.
8. `heldout_v0.jsonl` regression: exit 0, warnings only, no `KeyError`.
9. `frauddialect_seed_v1.jsonl`/`v2.jsonl` regression in `seed-v2` mode: no errors.
10. Malformed JSON line reported with exact file:line and does not abort the whole run.

## 9. Windows and Python 3.11 compatibility

- Standard library only; `pathlib` for paths; explicit UTF-8 on every file open.
- No POSIX-only assumptions (no `fcntl`, symlinks, `/dev/stdin`); handle CRLF and LF.
- Console output must not crash on Bengali text (configure UTF-8 stdout or write JSON to file with `ensure_ascii=false`).
- Tested on Windows 11 with Python 3.11.9 (`python` on PATH) and 3.11.3 (`py`); report which interpreter ran.

## 10. Acceptance criteria

- All E/W codes implemented with tests; report schema covered by a golden test.
- Exit codes correct in every scenario above.
- `heldout_v0.jsonl`, `frauddialect_seed_v1.jsonl`, `frauddialect_seed_v2.jsonl` all run without crashing.
- Every check either runs or is explicitly reported as skipped with a reason.
- Help text and README state the limits in §1.
