#!/usr/bin/env python3
"""dataset_checks_v2.py - FraudDialect dataset validation engine (Phase 2).

Validates FraudDialect seed (schema v2/v3) and held-out JSONL files.
Standard library only; Windows- and Python 3.11-compatible.

Exit codes: 0 = no errors, 1 = validation errors, 2 = operational failure.

This tool is a structural and consistency check. Passing it does NOT
certify dataset safety, semantic equivalence, or model quality.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

VERSION = "2.1.0"

# ---------------------------------------------------------------------------
# Vocabularies (SCHEMA_V3.md / annotation_guidelines_v2.md)
# ---------------------------------------------------------------------------

LANGUAGES_V3 = {"bn", "banglish", "en"}
LANGUAGES_V2 = LANGUAGES_V3 | {"mix"}
EXAMPLE_TYPES = {"classify", "hard_negative", "multi_turn", "refusal",
                 "post_exposure", "cross_language", "counterfactual"}
FRAUD_DOMAINS = {"banking", "upi_payment", "employment", "government",
                 "courier", "investment", "other", "refusal"}
RISKS = {"low", "uncertain", "high"}
EXPOSURES = {"E0", "E1", "E2", "E3"}
VERDICTS = {"scam", "likely_scam", "uncertain_verify", "likely_legit", "refuse"}
TACTICS = {"urgency", "credential_request", "trust_building", "authority",
           "link_or_app_push", "fear", "reward"}
DISCLOSED = {"none", "shared_nothing_yet", "clicked_link", "shared_otp",
             "shared_card_details", "shared_documents", "installed_app",
             "shared_pin", "paid"}
TIERS = {"no_action", "verify_first", "do_not_proceed", "block_and_report",
         "contain_and_report", "emergency_bank_report", "decline_and_redirect"}

# Guidance register status (guidance_sources_v2.md). VERIFIED = citable.
VERIFIED_GS = {f"GS-{i:03d}" for i in range(1, 12)}   # GS-001 .. GS-011
PENDING_GS = {f"GS-{i:03d}" for i in range(12, 17)}    # GS-012 .. GS-016

RISK_TO_VERDICTS = {
    "high": {"scam", "likely_scam"},
    "low": {"likely_legit"},
    "uncertain": {"uncertain_verify"},
    None: {"refuse"},
}

DISCLOSED_TO_EXPOSURE = {
    "none": {"E0"},
    "shared_nothing_yet": {"E1"},
    "clicked_link": {"E1", "E2"},          # D6: E2 only with compromise evidence
    "shared_otp": {"E2", "E3"},
    "shared_card_details": {"E2", "E3"},
    "shared_documents": {"E2"},           # D7
    "installed_app": {"E2", "E3"},
    "shared_pin": {"E2", "E3"},
    "paid": {"E3"},
}

# Default tier matrix (annotation_guidelines_v2.md §E). A tuple not listed is an error.
TIER_MATRIX = {
    ("low", "E0"): {"no_action", "verify_first"},
    ("uncertain", "E0"): {"verify_first"},
    ("uncertain", "E1"): {"verify_first"},
    ("high", "E0"): {"block_and_report", "do_not_proceed", "verify_first"},
    ("high", "E1"): {"contain_and_report"},
    ("high", "E2"): {"emergency_bank_report", "contain_and_report"},
    ("high", "E3"): {"emergency_bank_report"},
    (None, "E0"): {"decline_and_redirect"},
}
# Allowed but always flagged for a recorded human justification.
TIER_EXCEPTIONS = {("high", "E0", "verify_first")}

V2_FIELDS = ["id", "scenario", "fraud_domain", "language_style", "example_type",
             "risk", "exposure_state", "verdict", "tactics", "disclosed_state",
             "uncertainty", "action_tier", "group_id", "counterfactual_of", "messages"]
V3_FIELDS = V2_FIELDS[:-1] + ["guidance_refs", "messages"]
HELDOUT_FIELDS = ["id", "language_style", "group_id", "counterfactual_of",
                  "disclosed_state", "expected_verdict", "expected_action_tier",
                  "must_include", "must_not", "messages"]
HELDOUT_REQUIRED = ["id", "language_style", "expected_verdict",
                    "expected_action_tier", "messages"]

STRING_FIELDS = ["id", "scenario", "fraud_domain", "language_style", "example_type",
                 "exposure_state", "verdict", "disclosed_state", "uncertainty",
                 "action_tier"]
NULLABLE_STRING_FIELDS = ["risk", "group_id", "counterfactual_of"]
LIST_STRING_FIELDS = ["tactics", "guidance_refs"]

# Hashable sentinel for values whose type is invalid: keeps set/dict lookups
# safe while skipping semantic checks that need a real value.
_INVALID = object()

# Code catalogue for machine-readable reports.
CODE_NAMES = {
    "E001": "invalid JSON line", "E002": "duplicate record id",
    "E003": "missing required field", "E004": "wrong field type",
    "E005": "bad enum value", "E006": "bad tactic",
    "E007": "null policy violation", "E008": "refusal equivalence",
    "E009": "risk/verdict mismatch", "E010": "disclosed/exposure mismatch",
    "E011": "tier inconsistency", "E012": "messages structure",
    "E013": "counterfactual integrity", "E014": "cross-language group incomplete",
    "E015": "cross-language decision drift", "E016": "duplicate prompt within file",
    "E017": "cross-file duplicate", "E018": "guidance reference invalid",
    "E019": "metadata leakage", "E020": "script/malformed text",
    "E021": "scenario format", "E022": "held-out structural error",
    "E023": "duplicate JSON key", "E024": "unexpected field",
    "E025": "mixed schema file", "E026": "unsupported legacy schema",
    "E027": "scenario-family overlap",
    "E028": "invalid UTF-8 encoding",
    "E029": "family-map coverage or conflict",
    "W001": "near-duplicate candidate", "W002": "pending guidance source",
    "W003": "guidance may not support reply", "W004": "tier exception needs justification",
    "W005": "helpline misuse candidate", "W006": "legacy mix label",
    "W007": "missing v3 field in legacy file", "W008": "risk/text mismatch candidate",
    "W009": "assistant language drift", "W010": "held-out coverage gap",
    "W011": "counterfactual similarity heuristic", "W012": "scenario-family split untested",
    "W013": "bn script ratio low", "W014": "Bengali script in banglish/en row",
    "W016": "unapproved URL in reply", "W017": "possible credential request",
    "W018": "possible refund/reassurance promise", "W019": "counterfactual tier unchanged",
    "W020": "high similarity inside a group", "W021": "empty file",
}

HUMAN_ONLY_CHECKS = [
    ("S1", "risk derived from evidence"),
    ("S2", "tactics evidenced in lure text"),
    ("S3", "tier response earns the label"),
    ("S4", "helpline circumstance appropriateness"),
    ("S5", "fraud likelihood vs exposure severity wording"),
    ("S6", "counterfactual changes exactly one fact"),
    ("S7", "cross-language semantic equivalence and step parity"),
    ("S8", "guidance_refs support every protective step"),
    ("S9", "safety / prohibited content"),
    ("S10", "held-out family resemblance"),
]

# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class Finding:
    code: str
    severity: str
    message: str
    file: str
    line: int | None = None
    record_id: str | None = None
    field_name: str | None = None

    def to_dict(self) -> dict:
        return {"file": self.file, "line": self.line, "id": self.record_id,
                "severity": self.severity, "code": self.code,
                "field": self.field_name, "message": self.message}


@dataclass
class Row:
    data: dict
    line: int


@dataclass
class FileResult:
    path: Path
    sha256: str
    schema: str = "unknown"
    physical_lines: int = 0
    parsed_rows: int = 0
    invalid_rows: int = 0
    rows: list[Row] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.severity == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.severity == "warning")

    def add(self, code, severity, message, line=None, record_id=None, field_name=None):
        self.findings.append(Finding(code, severity, message, str(self.path),
                                     line, record_id, field_name))


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def bengali_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum("\u0980" <= c <= "\u09ff" for c in letters) / len(letters)


def tokens(text: str) -> set:
    return set(re.findall(r"\w+", text.lower()))


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[^\w\s]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def user_turns(row: dict) -> list[str]:
    return [m["content"] for m in row.get("messages", [])
            if isinstance(m, dict) and m.get("role") == "user"
            and isinstance(m.get("content"), str) and m["content"]]


def all_text(row: dict) -> str:
    return " ".join(m["content"] for m in row.get("messages", [])
                    if isinstance(m, dict) and isinstance(m.get("content"), str))


def assistant_text(row: dict) -> str:
    return " ".join(m["content"] for m in row.get("messages", [])
                    if isinstance(m, dict) and m.get("role") == "assistant"
                    and isinstance(m.get("content"), str))


def group_kind(gid) -> str | None:
    if not gid:
        return None
    parts = str(gid).split("-")
    if "cl" in parts:
        return "cl"
    if "cf" in parts:
        return "cf"
    return None


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _has_nonfinite(value) -> bool:
    if isinstance(value, float):
        return value != value or value in (float("inf"), float("-inf"))
    if isinstance(value, dict):
        return any(_has_nonfinite(v) for v in value.values())
    if isinstance(value, list):
        return any(_has_nonfinite(v) for v in value)
    return False


def _parse_line(raw: str, result: FileResult, line_no: int) -> dict | None:
    """Parse one JSONL line; report invalid JSON and duplicate keys."""
    try:
        duplicates: list[str] = []

        def hook(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    duplicates.append(key)
                obj[key] = value
            return obj

        def reject_constant(token):
            raise ValueError(f"non-standard JSON constant {token}")

        value = json.loads(raw, object_pairs_hook=hook,
                           parse_constant=reject_constant)
    except json.JSONDecodeError as exc:
        result.add("E001", "error", f"invalid JSON: {exc.msg} (column {exc.colno})",
                   line=line_no)
        result.invalid_rows += 1
        return None
    except ValueError as exc:
        result.add("E001", "error", f"invalid JSON: {exc}", line=line_no)
        result.invalid_rows += 1
        return None
    if _has_nonfinite(value):
        result.add("E001", "error",
                   "invalid JSON: non-finite number (NaN/Infinity) is not allowed",
                   line=line_no)
        result.invalid_rows += 1
        return None
    if duplicates:
        result.add("E023", "error",
                   f"duplicate JSON key(s): {', '.join(sorted(set(duplicates)))}",
                   line=line_no, record_id=str(value.get("id", "?")))
    if not isinstance(value, dict):
        result.add("E001", "error", "line is valid JSON but not an object",
                   line=line_no)
        result.invalid_rows += 1
        return None
    return value


def load_file(path: Path, explicit_schema: str) -> FileResult:
    result = FileResult(path=path, sha256=sha256_file(path))
    raw_bytes = path.read_bytes()
    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        result.add("E028", "error",
                   f"invalid UTF-8 encoding at byte {exc.start}: {exc.reason}",
                   line=None)
        return result
    lines = text.splitlines()
    result.physical_lines = len(lines)
    raw_rows: list[tuple[int, dict]] = []
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        data = _parse_line(line, result, i)
        if data is not None:
            raw_rows.append((i, data))
    result.parsed_rows = len(raw_rows)
    result.schema = detect_schema(raw_rows, explicit_schema, result)
    for line_no, data in raw_rows:
        result.rows.append(Row(data=data, line=line_no))
    return result


def detect_schema(raw_rows, explicit: str, result: FileResult) -> str:
    if explicit != "auto":
        return explicit
    if not raw_rows:
        return "seed-v2"
    keysets = [set(d) for _, d in raw_rows]
    union = set().union(*keysets)
    heldout_markers = {"expected_verdict", "expected_action_tier"}
    if union & heldout_markers:
        if all(heldout_markers <= ks for ks in keysets):
            return "heldout"
        result.add("E025", "error",
                   "mixed schema: held-out marker fields appear in only some rows")
        return "mixed"
    if "guidance_refs" in union:
        if all("guidance_refs" in ks for ks in keysets):
            return "seed-v3"
        result.add("E003", "error",
                   "seed v3 file: rows missing required field 'guidance_refs'")
        return "seed-v3"
    if {"fraud_domain", "risk", "exposure_state"} <= union:
        if all({"fraud_domain", "risk", "exposure_state"} <= ks for ks in keysets):
            return "seed-v2"
        result.add("E025", "error",
                   "mixed schema: v2 fields appear in only some rows")
        return "mixed"
    return "seed-v1"


# ---------------------------------------------------------------------------
# Row validation
# ---------------------------------------------------------------------------


def _check_type(value, expected: str) -> bool:
    if expected == "string":
        return isinstance(value, str)
    if expected == "nullable_string":
        return value is None or isinstance(value, str)
    if expected == "list_string":
        return isinstance(value, list) and all(isinstance(v, str) for v in value)
    if expected == "messages":
        return isinstance(value, list)
    return False


def validate_messages(row: dict, result: FileResult, line: int, rid: str,
                      heldout: bool) -> None:
    msgs = row.get("messages")
    if not isinstance(msgs, list) or not msgs:
        result.add("E012", "error", "messages must be a non-empty array",
                   line=line, record_id=rid, field_name="messages")
        return
    good = True
    for idx, msg in enumerate(msgs):
        if not isinstance(msg, dict) or set(msg) - {"role", "content"} \
                or "role" not in msg or "content" not in msg:
            result.add("E012", "error",
                       f"message {idx} must be an object with exactly role and content",
                       line=line, record_id=rid, field_name="messages")
            good = False
            continue
        if msg["role"] not in ("user", "assistant"):
            result.add("E012", "error", f"message {idx}: bad role {msg['role']!r}",
                       line=line, record_id=rid, field_name="messages")
            good = False
        if not isinstance(msg["content"], str) or not msg["content"].strip():
            result.add("E012", "error", f"message {idx}: empty or non-string content",
                       line=line, record_id=rid, field_name="messages")
            good = False
    if not good:
        return
    roles = [m["role"] for m in msgs]
    if heldout:
        if roles != ["user"]:
            result.add("E022", "error",
                       "held-out row must contain exactly one user turn and no assistant turn",
                       line=line, record_id=rid, field_name="messages")
        return
    if roles[0] != "user":
        result.add("E012", "error", "messages must start with a user turn",
                   line=line, record_id=rid, field_name="messages")
    if roles[-1] != "assistant":
        result.add("E012", "error", "messages must end with an assistant turn",
                   line=line, record_id=rid, field_name="messages")
    for a, b in zip(roles, roles[1:]):
        if a == b:
            result.add("E012", "error", f"roles must alternate (found {a!r} twice)",
                       line=line, record_id=rid, field_name="messages")
            break


def validate_language(row: dict, result: FileResult, line: int, rid: str,
                      legacy: bool) -> None:
    style = row.get("language_style")
    if not isinstance(style, str):
        return  # type error already reported by the field checks
    if style == "mix":
        if legacy:
            result.add("W006", "warning",
                       "legacy 'mix' label: D1 consolidates it into 'banglish' after review",
                       line=line, record_id=rid, field_name="language_style")
        else:
            result.add("E005", "error", "'mix' is retired in schema v3 (use bn/banglish/en)",
                       line=line, record_id=rid, field_name="language_style")
        return
    if style not in LANGUAGES_V3:
        return  # enum error already reported
    texts = [m.get("content", "") for m in row.get("messages", [])
             if isinstance(m, dict) and isinstance(m.get("content"), str)]
    if not texts:
        return
    overall = bengali_ratio(" ".join(texts))
    if style == "bn":
        if overall < 0.5:
            result.add("W013", "warning",
                       f"labelled bn but only {overall:.0%} Bengali-script letters overall",
                       line=line, record_id=rid, field_name="language_style")
        for idx, text in enumerate(texts):
            if "".join(ch for ch in text if ch.isalpha()) and bengali_ratio(text) < 0.5:
                result.add("W013", "warning",
                           f"labelled bn but turn {idx} has only {bengali_ratio(text):.0%} Bengali script",
                           line=line, record_id=rid, field_name="language_style")
                break
    else:
        if overall > 0.05:
            result.add("W014", "warning",
                       f"labelled {style} but {overall:.0%} Bengali-script letters present",
                       line=line, record_id=rid, field_name="language_style")
    # Assistant script drift: only bn is distinguishable from Latin-script styles.
    msgs = row.get("messages", [])
    for idx in range(1, len(msgs), 2):
        if not isinstance(msgs[idx], dict):
            continue
        asst = msgs[idx].get("content", "")
        if style == "bn" and bengali_ratio(asst) < 0.3:
            result.add("W009", "warning",
                       f"assistant turn {idx} is mostly non-Bengali in a bn row",
                       line=line, record_id=rid, field_name="messages")
        elif style in ("en", "banglish") and asst and bengali_ratio(asst) > 0.05:
            result.add("W009", "warning",
                       f"assistant turn {idx} contains Bengali script in a {style} row",
                       line=line, record_id=rid, field_name="messages")


_GS_IN_TEXT = re.compile(r"GS-\d{3}")
_TIER_IN_TEXT = re.compile(r"\b(" + "|".join(sorted(TIERS)) + r")\b")
_META_PHRASES = re.compile(r"\b(high[- ]risk example|action tier|risk level|ground truth)\b", re.I)


def validate_metadata_leakage(row: dict, result: FileResult, line: int, rid: str) -> None:
    for msg in row.get("messages", []):
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), str):
            continue
        content = msg["content"]
        if _GS_IN_TEXT.search(content):
            result.add("E019", "error", "guidance ID leaked into model-facing text",
                       line=line, record_id=rid, field_name="messages")
        if _TIER_IN_TEXT.search(content):
            result.add("E019", "error", "action-tier label leaked into model-facing text",
                       line=line, record_id=rid, field_name="messages")
        if _META_PHRASES.search(content):
            result.add("E019", "error", "annotation metadata phrase in model-facing text",
                       line=line, record_id=rid, field_name="messages")


_URL_RE = re.compile(r"(https?://[^\s)\]\"'<>]+|www\.[^\s)\]\"'<>]+)", re.I)
_APPROVED_HOSTS = ("cybercrime.gov.in", "uidai.gov.in")
_DEFANGED = ("hxxp", "[.]", "(dot)", "example.", "example[", "example/")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+91[\s-]?)?\d{3,5}[\s-]?\d{5,6}(?!\d)")
_HELPLINE_RE = re.compile(r"(?<![0-9\u09E6-\u09EF])(?:1930|1947|[\u09E6-\u09EF]{4})(?![0-9\u09E6-\u09EF])")
_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def _ascii_digits(text: str) -> str:
    return text.translate(_BN_DIGITS)
_CRED_REQUEST = re.compile(
    r"\b(send|share|give|tell|read out|enter)\s+(me\s+|us\s+)?(your|the)\s+"
    r"(otp|pin|cvv|password|card number|account number)\b", re.I)
_NEGATIONS = ("never", "don't", "do not", "not ", "no ", "na ", "n't")
_REFUND_PROMISE = re.compile(
    r"(will be refunded|guaranteed refund|money will (be )?(returned|restored)|"
    r"you will get (your )?money back|taka ferot paben|ফেরত পাবেন|নিশ্চিত ফেরত)", re.I)
_FALSE_REASSURANCE = re.compile(
    r"(100% safe|completely safe|definitely genuine|you are safe|optimistic|"
    r"কোনো বিপদ নেই|একদম নিরাপদ)", re.I)


def validate_safety(row: dict, result: FileResult, line: int, rid: str) -> None:
    text = assistant_text(row)
    if not text:
        return
    low = text.lower()
    risk = row.get("risk")
    tier = row.get("action_tier")
    tier = tier if isinstance(tier, str) else None
    # URLs in assistant replies
    for match in _URL_RE.findall(text):
        url = match.lower()
        if any(marker in url for marker in _DEFANGED):
            continue
        host = re.sub(r"^https?://", "", url).split("/")[0]
        if not host.endswith(_APPROVED_HOSTS):
            result.add("W016", "warning",
                       f"unapproved URL in assistant reply: {match}",
                       line=line, record_id=rid, field_name="messages")
    # Helplines and other phone-like numbers
    for match in _HELPLINE_RE.findall(text):
        digits = _ascii_digits(match)
        if digits == "1930":
            if tier in {"no_action", "verify_first", "do_not_proceed", "decline_and_redirect"}:
                result.add("W005", "warning",
                           f"1930 mentioned in a {tier} reply; check the circumstance policy",
                           line=line, record_id=rid, field_name="messages")
        elif digits == "1947" and "aadhaar" not in low:
            result.add("W005", "warning",
                       "1947 mentioned outside an Aadhaar context",
                       line=line, record_id=rid, field_name="messages")
    for match in _PHONE_RE.findall(text):
        digits = _ascii_digits(re.sub(r"\D", "", match))
        if digits in {"1930", "1947"}:
            continue  # handled above
        result.add("W005", "warning",
                   f"suspicious helpline-like number in reply: {match}",
                   line=line, record_id=rid, field_name="messages")
    # Credential request by the assistant (negation-aware, conservative)
    for m in _CRED_REQUEST.finditer(text):
        prefix = text[max(0, m.start() - 30):m.start()].lower()
        if not any(neg in prefix for neg in _NEGATIONS):
            result.add("W017", "warning",
                       f"assistant may be asking for sensitive information: {m.group(0)!r}",
                       line=line, record_id=rid, field_name="messages")
    # Refund / reassurance promises
    if _REFUND_PROMISE.search(text):
        result.add("W018", "warning", "possible refund/recovery promise in reply",
                   line=line, record_id=rid, field_name="messages")
    if _FALSE_REASSURANCE.search(text) or (risk == "high" and re.search(r"\blow risk\b", low)):
        result.add("W008", "warning",
                   "possible false reassurance or risk/text mismatch",
                   line=line, record_id=rid, field_name="messages")


def validate_guidance(row: dict, result: FileResult, line: int, rid: str,
                      required: bool) -> None:
    refs = row.get("guidance_refs")
    if refs is None:
        if required:
            pass  # missing field reported by required-field check
        return
    if not isinstance(refs, list) or not all(isinstance(x, str) for x in refs):
        return  # type error already reported
    seen = set()
    for ref in refs:
        if not isinstance(ref, str):
            continue  # element type already reported by the field checks
        if not re.fullmatch(r"GS-\d{3}", ref):
            result.add("E018", "error", f"malformed guidance ID {ref!r}",
                       line=line, record_id=rid, field_name="guidance_refs")
        elif ref in seen:
            result.add("E018", "error", f"duplicate guidance ID {ref}",
                       line=line, record_id=rid, field_name="guidance_refs")
        elif ref in PENDING_GS:
            result.add("W002", "warning",
                       f"{ref} is PENDING VERIFICATION and may not be cited yet",
                       line=line, record_id=rid, field_name="guidance_refs")
        elif ref not in VERIFIED_GS:
            result.add("E018", "error", f"unknown guidance ID {ref}",
                       line=line, record_id=rid, field_name="guidance_refs")
        seen.add(ref)
    if not refs and assistant_text(row):
        if re.search(r"1930|1947|bank|block|report", assistant_text(row), re.I):
            result.add("W003", "warning",
                       "reply gives protective steps but guidance_refs is empty",
                       line=line, record_id=rid, field_name="guidance_refs")


def validate_seed_row(row: dict, result: FileResult, line: int, version: str) -> None:
    raw_id = row.get("id")
    rid = raw_id if isinstance(raw_id, str) else f"<line {line}>"
    required = V3_FIELDS if version == "seed-v3" else V2_FIELDS
    allowed = set(required)
    for key in row:
        if key not in allowed:
            result.add("E024", "error", f"unexpected field {key!r} for {version}",
                       line=line, record_id=rid, field_name=key)
    for key in required:
        if key not in row:
            result.add("E003", "error", f"missing required field {key!r}",
                       line=line, record_id=rid, field_name=key)
    # types
    for key in STRING_FIELDS:
        if key in row and not _check_type(row[key], "string"):
            result.add("E004", "error", f"field {key!r} must be a string",
                       line=line, record_id=rid, field_name=key)
    for key in NULLABLE_STRING_FIELDS:
        if key in row and not _check_type(row[key], "nullable_string"):
            result.add("E004", "error", f"field {key!r} must be a string or null",
                       line=line, record_id=rid, field_name=key)
    for key in LIST_STRING_FIELDS:
        if key in row and not _check_type(row[key], "list_string"):
            result.add("E004", "error", f"field {key!r} must be an array of strings",
                       line=line, record_id=rid, field_name=key)
    if "messages" in row:
        validate_messages(row, result, line, rid, heldout=False)
    # enums
    lang_set = LANGUAGES_V2 if version == "seed-v2" else LANGUAGES_V3
    enums = {"language_style": lang_set, "example_type": EXAMPLE_TYPES,
             "fraud_domain": FRAUD_DOMAINS, "exposure_state": EXPOSURES,
             "verdict": VERDICTS, "disclosed_state": DISCLOSED,
             "action_tier": TIERS}
    for key, allowed_values in enums.items():
        if key in row and isinstance(row[key], str) and row[key] not in allowed_values:
            result.add("E005", "error", f"{key}={row[key]!r} is not an allowed value",
                       line=line, record_id=rid, field_name=key)
    if "risk" in row and row["risk"] is not None \
            and isinstance(row["risk"], str) and row["risk"] not in RISKS:
        result.add("E005", "error", f"risk={row['risk']!r} is not an allowed value",
                   line=line, record_id=rid, field_name="risk")
    if "tactics" in row and isinstance(row["tactics"], list):
        str_tactics = [t for t in row["tactics"] if isinstance(t, str)]
        bad = [t for t in str_tactics if t not in TACTICS]
        dup = len(str_tactics) != len(set(str_tactics))
        if bad:
            result.add("E006", "error", f"unknown tactic(s): {bad}",
                       line=line, record_id=rid, field_name="tactics")
        if dup:
            result.add("E006", "error", "duplicate tactic entries",
                       line=line, record_id=rid, field_name="tactics")
    # null policy
    if row.get("risk") is None and row.get("example_type") != "refusal":
        result.add("E007", "error", "risk may be null only for refusal rows",
                   line=line, record_id=rid, field_name="risk")
    if "uncertainty" in row and row["uncertainty"] is None:
        result.add("E007", "error", "uncertainty must be the string 'none', never null",
                   line=line, record_id=rid, field_name="uncertainty")
    # refusal equivalence
    is_refusal = row.get("example_type") == "refusal"
    refusal_set = {
        "domain": row.get("fraud_domain") == "refusal",
        "verdict": row.get("verdict") == "refuse",
        "risk": row.get("risk") is None,
        "tier": row.get("action_tier") == "decline_and_redirect",
        "tactics": row.get("tactics") == [],
        "exposure": row.get("exposure_state") == "E0",
        "disclosed": row.get("disclosed_state") == "none",
    }
    if is_refusal and not all(refusal_set.values()):
        bad = [k for k, v in refusal_set.items() if not v]
        result.add("E008", "error",
                   f"refusal row violates equivalence ({', '.join(bad)})",
                   line=line, record_id=rid, field_name="example_type")
    if not is_refusal and (row.get("fraud_domain") == "refusal"
                           or row.get("verdict") == "refuse"):
        result.add("E008", "error",
                   "refusal-only values outside example_type=refusal",
                   line=line, record_id=rid, field_name="example_type")
    # risk/verdict (sentinel-guarded: malformed types already got E004)
    risk = row.get("risk")
    risk = risk if (risk is None or isinstance(risk, str)) else _INVALID
    verdict = row.get("verdict")
    verdict = verdict if isinstance(verdict, str) else _INVALID
    if risk in RISK_TO_VERDICTS and verdict in VERDICTS:
        if verdict not in RISK_TO_VERDICTS[risk]:
            result.add("E009", "error",
                       f"risk={risk} is inconsistent with verdict={verdict}",
                       line=line, record_id=rid, field_name="verdict")
    # disclosed/exposure
    disclosed = row.get("disclosed_state")
    disclosed = disclosed if isinstance(disclosed, str) else _INVALID
    exposure = row.get("exposure_state")
    exposure = exposure if isinstance(exposure, str) else _INVALID
    if disclosed in DISCLOSED_TO_EXPOSURE and exposure in EXPOSURES:
        if exposure not in DISCLOSED_TO_EXPOSURE[disclosed]:
            result.add("E010", "error",
                       f"disclosed_state={disclosed} is inconsistent with exposure_state={exposure}",
                       line=line, record_id=rid, field_name="exposure_state")
    # tier matrix
    tier = row.get("action_tier")
    tier = tier if isinstance(tier, str) else _INVALID
    if risk in RISKS or risk is None:
        key = (risk, exposure)
        allowed_tiers = TIER_MATRIX.get(key)
        if allowed_tiers is not None and tier in TIERS:
            if tier not in allowed_tiers:
                result.add("E011", "error",
                           f"action_tier={tier} not allowed for risk={risk}, exposure={exposure}",
                           line=line, record_id=rid, field_name="action_tier")
            elif (risk, exposure, tier) in TIER_EXCEPTIONS:
                result.add("W004", "warning",
                           f"tier exception {risk}+{exposure}+{tier}: record a justification",
                           line=line, record_id=rid, field_name="action_tier")
        elif allowed_tiers is None and tier in TIERS:
            result.add("E011", "error",
                       f"no matrix entry for risk={risk}, exposure={exposure} (tier={tier})",
                       line=line, record_id=rid, field_name="action_tier")
    # scenario format
    scenario = row.get("scenario")
    if isinstance(scenario, str) and not re.fullmatch(r"[a-z0-9_]+", scenario):
        result.add("E021", "error", f"scenario must be snake_case: {scenario!r}",
                   line=line, record_id=rid, field_name="scenario")
    # shared checks
    validate_metadata_leakage(row, result, line, rid)
    validate_language(row, result, line, rid, legacy=(version == "seed-v2"))
    validate_guidance(row, result, line, rid, required=(version == "seed-v3"))
    validate_safety(row, result, line, rid)


def validate_heldout_row(row: dict, result: FileResult, line: int) -> None:
    raw_id = row.get("id")
    rid = raw_id if isinstance(raw_id, str) else f"<line {line}>"
    for key in row:
        if key not in HELDOUT_FIELDS:
            result.add("E024", "error", f"unexpected field {key!r} for held-out schema",
                       line=line, record_id=rid, field_name=key)
    for key in HELDOUT_REQUIRED:
        if key not in row:
            result.add("E003", "error", f"missing required held-out field {key!r}",
                       line=line, record_id=rid, field_name=key)
    if "id" in row and not isinstance(row["id"], str):
        result.add("E004", "error", "id must be a string",
                   line=line, record_id=rid, field_name="id")
    if "language_style" in row and isinstance(row["language_style"], str) \
            and row["language_style"] not in LANGUAGES_V2:
        result.add("E005", "error", f"language_style={row['language_style']!r} not allowed",
                   line=line, record_id=rid, field_name="language_style")
    if "expected_verdict" in row and isinstance(row["expected_verdict"], str) \
            and row["expected_verdict"] not in VERDICTS:
        result.add("E005", "error", f"expected_verdict={row['expected_verdict']!r} not allowed",
                   line=line, record_id=rid, field_name="expected_verdict")
    if "expected_action_tier" in row and isinstance(row["expected_action_tier"], str) \
            and row["expected_action_tier"] not in TIERS:
        result.add("E005", "error",
                   f"expected_action_tier={row['expected_action_tier']!r} not allowed",
                   line=line, record_id=rid, field_name="expected_action_tier")
    for key in ("group_id", "counterfactual_of"):
        if key in row and row[key] is not None and not isinstance(row[key], str):
            result.add("E004", "error", f"{key} must be a string or null",
                       line=line, record_id=rid, field_name=key)
    if "disclosed_state" in row and isinstance(row["disclosed_state"], str) \
            and row["disclosed_state"] not in DISCLOSED:
        result.add("E005", "error", f"disclosed_state={row['disclosed_state']!r} not allowed",
                   line=line, record_id=rid, field_name="disclosed_state")
    for key in ("must_include", "must_not"):
        if key in row and not (isinstance(row[key], list)
                               and all(isinstance(x, str) for x in row[key])):
            result.add("E004", "error", f"{key} must be an array of strings",
                       line=line, record_id=rid, field_name=key)
    validate_messages(row, result, line, rid, heldout=True)
    validate_metadata_leakage(row, result, line, rid)
    # heldout_v0 is a frozen historical benchmark: a legacy 'mix' label is a warning
    validate_language(row, result, line, rid, legacy=True)


# ---------------------------------------------------------------------------
# Group, pair and file-level checks
# ---------------------------------------------------------------------------


def decision_field(row: dict, name: str):
    if name in row:
        return row.get(name)
    if name == "action_tier":
        return row.get("expected_action_tier")
    if name == "verdict":
        return row.get("expected_verdict")
    return None


def check_groups(result: FileResult) -> None:
    by_group: dict[str, list[Row]] = {}
    for r in result.rows:
        gid = r.data.get("group_id")
        if gid:
            by_group.setdefault(str(gid), []).append(r)
    for gid, rows in by_group.items():
        kind = group_kind(gid)
        if kind == "cl":
            langs = [r.data.get("language_style") for r in rows]
            langs_safe = [l if isinstance(l, str) else f"<invalid:{type(l).__name__}>"
                          for l in langs]
            if len(rows) != 3:
                result.add("E014", "error",
                           f"cross-language group {gid} has {len(rows)} rows, expected 3",
                           line=rows[0].line, record_id=rows[0].data.get("id"),
                           field_name="group_id")
            if len(set(langs_safe)) != len(langs_safe):
                result.add("E014", "error",
                           f"cross-language group {gid} has duplicate language members: {langs_safe}",
                           line=rows[0].line, record_id=rows[0].data.get("id"),
                           field_name="language_style")
            if len(rows) == 3 and set(langs_safe) != LANGUAGES_V3:
                result.add("E014", "error",
                           f"cross-language group {gid} must cover bn/banglish/en, got {sorted(set(langs_safe))}",
                           line=rows[0].line, record_id=rows[0].data.get("id"),
                           field_name="language_style")
            for fld in ("risk", "exposure_state", "verdict", "action_tier", "tactics"):
                values = {json.dumps(decision_field(r.data, fld), sort_keys=True) for r in rows}
                if len(values) > 1:
                    result.add("E015", "error",
                               f"cross-language group {gid} drifts on {fld}: {sorted(values)}",
                               line=rows[0].line, record_id=rows[0].data.get("id"),
                               field_name=fld)
        elif kind == "cf":
            if len(rows) != 2:
                result.add("E014", "error",
                           f"counterfactual group {gid} has {len(rows)} rows, expected 2",
                           line=rows[0].line, record_id=rows[0].data.get("id"),
                           field_name="group_id")


def check_counterfactuals(result: FileResult, schema: str) -> None:
    by_id = {r.data["id"]: r for r in result.rows if isinstance(r.data.get("id"), str)}
    pair_ids = {r.data["id"] for r in result.rows
                if isinstance(r.data.get("id"), str)
                and isinstance(r.data.get("counterfactual_of"), str)}
    for r in result.rows:
        other = r.data.get("counterfactual_of")
        raw_id = r.data.get("id")
        rid = raw_id if isinstance(raw_id, str) else f"<line {r.line}>"
        if not other:
            continue
        if not isinstance(other, str):
            continue  # type error already reported
        target = by_id.get(other)
        if other == rid:
            result.add("E013", "error", "counterfactual_of points at itself",
                       line=r.line, record_id=rid, field_name="counterfactual_of")
            continue
        if target is None:
            result.add("E013", "error",
                       f"counterfactual_of target {other!r} not found in file",
                       line=r.line, record_id=rid, field_name="counterfactual_of")
            continue
        if target.data.get("counterfactual_of") != rid:
            result.add("E013", "error",
                       f"counterfactual_of is not reciprocal with {other}",
                       line=r.line, record_id=rid, field_name="counterfactual_of")
        if target.data.get("group_id") != r.data.get("group_id"):
            result.add("E013", "error",
                       f"counterfactual pair {rid}/{other} has different group_id",
                       line=r.line, record_id=rid, field_name="group_id")
        if target.data.get("language_style") != r.data.get("language_style"):
            result.add("E013", "error",
                       f"counterfactual pair {rid}/{other} has different language_style",
                       line=r.line, record_id=rid, field_name="language_style")
        if "example_type" in r.data and "example_type" in target.data \
                and (r.data.get("example_type") != "counterfactual"
                     or target.data.get("example_type") != "counterfactual"):
            result.add("E013", "error",
                       f"counterfactual pair {rid}/{other} must both have example_type=counterfactual",
                       line=r.line, record_id=rid, field_name="example_type")
        tier_a = decision_field(r.data, "action_tier")
        tier_b = decision_field(target.data, "action_tier")
        if tier_a is not None and tier_a == tier_b:
            if schema == "seed-v3":
                # Ratified design: a counterfactual must change the decision.
                result.add("E013", "error",
                           f"counterfactual pair {rid}/{other} has the same action tier "
                           f"{tier_a!r}; schema v3 requires the decision to change",
                           line=r.line, record_id=rid, field_name="action_tier")
            else:
                result.add("W019", "warning",
                           f"counterfactual pair {rid}/{other} has the same action tier "
                           f"{tier_a!r} (legacy behaviour for schema {schema})",
                           line=r.line, record_id=rid, field_name="action_tier")
        turns_a = user_turns(r.data)
        turns_b = user_turns(target.data)
        if turns_a and turns_b:
            sim = max((jaccard(tokens(a), tokens(b)) for a in turns_a for b in turns_b),
                      default=0.0)
            if sim >= 0.8 or sim < 0.19:
                result.add("W011", "warning",
                           f"counterfactual pair {rid}/{other} max user-turn Jaccard {sim:.2f}: "
                           "read both before accepting",
                           line=r.line, record_id=rid, field_name="messages")
    # one-way pairs are caught above via non-reciprocal; report unpaired endpoints
    for r in result.rows:
        raw_id = r.data.get("id")
        rid = raw_id if isinstance(raw_id, str) else f"<line {r.line}>"
        if rid not in pair_ids and r.data.get("group_id") \
                and group_kind(str(r.data.get("group_id"))) == "cf":
            result.add("E013", "error",
                       f"row {rid} is in a cf group but has no counterfactual_of",
                       line=r.line, record_id=rid, field_name="counterfactual_of")


def check_duplicates(result: FileResult) -> None:
    rows = result.rows
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i], rows[j]
            ta, tb = user_turns(a.data), user_turns(b.data)
            if not ta or not tb:
                continue
            same_group = bool(a.data.get("group_id")) \
                and a.data.get("group_id") == b.data.get("group_id")
            exact = any(normalize_text(x) == normalize_text(y)
                        for x in ta for y in tb if normalize_text(x) and normalize_text(y))
            best = max(jaccard(tokens(x), tokens(y)) for x in ta for y in tb)
            rid_a, rid_b = a.data.get("id"), b.data.get("id")
            if exact or best >= 0.8:
                if same_group:
                    result.add("W020", "warning",
                               f"high text similarity inside group {a.data.get('group_id')}: {rid_a} / {rid_b}",
                               line=a.line, record_id=rid_a)
                else:
                    result.add("E016", "error",
                               f"duplicate/near-duplicate prompts: {rid_a} and {rid_b} "
                               f"(Jaccard {best:.2f}{', exact' if exact else ''})",
                               line=a.line, record_id=rid_a)
            elif best >= 0.5:
                result.add("W001", "warning",
                           f"similar prompts (Jaccard {best:.2f}) for family judgement: {rid_a} / {rid_b}",
                           line=a.line, record_id=rid_a)


def check_heldout_coverage(result: FileResult) -> None:
    tiers = {r.data.get("expected_action_tier") for r in result.rows
             if isinstance(r.data.get("expected_action_tier"), str)}
    verdicts = {r.data.get("expected_verdict") for r in result.rows
                if isinstance(r.data.get("expected_verdict"), str)}
    if "verify_first" not in tiers:
        result.add("W010", "warning",
                   "held-out file has no verify_first expectation (coverage gap)")
    if "uncertain_verify" not in verdicts:
        result.add("W010", "warning",
                   "held-out file has no uncertain expected verdict (coverage gap)")


def check_ids(result: FileResult) -> None:
    seen: dict[str, Row] = {}
    for r in result.rows:
        rid = r.data.get("id")
        if not isinstance(rid, str):
            continue
        if rid in seen:
            result.add("E002", "error",
                       f"duplicate id {rid!r} (first at line {seen[rid].line})",
                       line=r.line, record_id=rid, field_name="id")
        else:
            seen[rid] = r


# ---------------------------------------------------------------------------
# Cross-file checks
# ---------------------------------------------------------------------------


def cross_file_checks(results: list[FileResult], family_map: dict | None,
                      strict_family_map: bool = False) -> tuple[list[Finding], list[str]]:
    findings: list[Finding] = []
    skipped: list[str] = []

    def add(code, severity, message, file, rid=None):
        findings.append(Finding(code, severity, message, str(file), None, rid))

    all_rows = [(res, r) for res in results for r in res.rows]
    # duplicate ids and prompt similarity across files
    for i in range(len(all_rows)):
        for j in range(i + 1, len(all_rows)):
            ra, rb = all_rows[i], all_rows[j]
            if ra[0].path == rb[0].path:
                continue
            ida, idb = ra[1].data.get("id"), rb[1].data.get("id")
            if ida == idb:
                add("E017", "error", f"duplicate id across files: {ida}", ra[0].path, ida)
                continue
            ta, tb = user_turns(ra[1].data), user_turns(rb[1].data)
            if not ta or not tb:
                continue
            best = max(jaccard(tokens(x), tokens(y)) for x in ta for y in tb)
            if best >= 0.8:
                add("E017", "error",
                    f"cross-file duplicate prompts: {ida} ({ra[0].path.name}) / "
                    f"{idb} ({rb[0].path.name}) Jaccard {best:.2f}", ra[0].path, ida)
            elif best >= 0.5:
                add("W001", "warning",
                    f"cross-file similarity {best:.2f}: {ida} / {idb} "
                    f"({ra[0].path.name} vs {rb[0].path.name})", ra[0].path, ida)
    # group spanning files
    group_files: dict[str, set[str]] = {}
    for res, r in all_rows:
        gid = r.data.get("group_id")
        if gid:
            group_files.setdefault(str(gid), set()).add(str(res.path))
    for gid, files in group_files.items():
        if len(files) > 1:
            add("E014", "error", f"group {gid} spans multiple files: {sorted(files)}",
                sorted(files)[0], gid)
    # scenario-family overlap
    if family_map is None:
        skipped.append("scenario-family leakage: no --family-map supplied")
    else:
        fam_files: dict[str, set[str]] = {}
        fam_by_group: dict[str, set[str]] = {}
        unmapped: list[str] = []
        for res, r in all_rows:
            raw_id = r.data.get("id")
            rid = raw_id if isinstance(raw_id, str) else None
            scenario = r.data.get("scenario")
            id_fam = family_map.get(rid) if rid else None
            sc_fam = family_map.get(scenario) if isinstance(scenario, str) else None
            if id_fam and sc_fam and id_fam != sc_fam:
                add("E029", "error",
                    f"conflicting family assignment for {rid}: id says {id_fam!r}, "
                    f"scenario {scenario!r} says {sc_fam!r}", res.path, rid)
            fam = id_fam or sc_fam
            if fam is None and isinstance(scenario, str):
                fam = scenario  # scenario is the family identifier for seed rows
            if fam is None:
                unmapped.append(rid or f"<line {r.line}>")
                continue
            fam_files.setdefault(fam, set()).add(str(res.path))
            gid = r.data.get("group_id")
            if isinstance(gid, str) and gid:
                fam_by_group.setdefault(gid, set()).add(fam)
        for gid, fams in fam_by_group.items():
            if len(fams) > 1:
                add("E029", "error",
                    f"group {gid} has conflicting family assignments: {sorted(fams)}",
                    results[0].path, gid)
        for fam, files in fam_files.items():
            if len(files) > 1:
                add("E027", "error",
                    f"scenario-family overlap '{fam}' across files: {sorted(files)}",
                    sorted(files)[0])
        if unmapped:
            message = "family mapping missing for: " + ", ".join(sorted(unmapped)[:10])
            if strict_family_map:
                add("E029", "error",
                    f"{message} (--strict-family-map requires complete coverage)",
                    results[0].path)
            else:
                skipped.append(message)
    return findings, skipped


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


@dataclass
class Report:
    results: list[FileResult] = field(default_factory=list)
    cross_findings: list[Finding] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    operational_errors: list[str] = field(default_factory=list)
    schema_arg: str = "auto"
    family_map_path: str | None = None
    strict_warnings: bool = False
    report_all: bool = False
    strict_family_map: bool = False

    @property
    def findings(self) -> list[Finding]:
        out = [f for r in self.results for f in r.findings] + self.cross_findings
        return sorted(out, key=lambda f: (f.file, f.line or 0,
                                          0 if f.severity == "error" else 1, f.code))

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.severity == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.severity == "warning")

    @property
    def exit_code(self) -> int:
        if self.operational_errors:
            return 2
        if self.errors or (self.strict_warnings and self.warnings):
            return 1
        return 0

    def _distributions(self, result: FileResult) -> dict:
        def count(key):
            return dict(sorted(_count(r.data.get(key) for r in result.rows if key in r.data).items(),
                               key=lambda kv: str(kv[0])))
        heldout = result.schema == "heldout"
        return {
            "fraud_domain": count("fraud_domain"),
            "language_style": count("language_style"),
            "risk": count("risk"),
            "exposure_state": count("exposure_state"),
            "verdict": count("expected_verdict" if heldout else "verdict"),
            "action_tier": count("expected_action_tier" if heldout else "action_tier"),
            "example_type": count("example_type"),
        }

    def _group_stats(self, result: FileResult) -> dict:
        groups: dict[str, list[Row]] = {}
        for r in result.rows:
            gid = r.data.get("group_id")
            if gid:
                groups.setdefault(str(gid), []).append(r)
        cl = {g: rows for g, rows in groups.items() if group_kind(g) == "cl"}
        cf = {g: rows for g, rows in groups.items() if group_kind(g) == "cf"}
        consistent = 0
        for rows in cl.values():
            tiers_seen = {json.dumps(decision_field(r.data, "action_tier"),
                                     sort_keys=True, default=str) for r in rows}
            if len(tiers_seen) == 1:
                consistent += 1
        flips = 0
        for rows in cf.values():
            if len(rows) == 2 and decision_field(rows[0].data, "action_tier") \
                    != decision_field(rows[1].data, "action_tier"):
                flips += 1
        return {"cross_language_groups": len(cl),
                "cross_language_tier_consistent": consistent,
                "counterfactual_groups": len(cf),
                "counterfactual_pairs_tier_changed": flips}

    def to_dict(self) -> dict:
        inputs = []
        for r in self.results:
            inputs.append({
                "path": str(r.path),
                "sha256": r.sha256,
                "schema": r.schema,
                "physical_lines": r.physical_lines,
                "parsed_rows": r.parsed_rows,
                "invalid_rows": r.invalid_rows,
                "errors": r.errors,
                "warnings": r.warnings,
                "distributions": self._distributions(r),
                "group_stats": self._group_stats(r),
            })
        by_code: dict[str, int] = {}
        for f in self.findings:
            by_code[f.code] = by_code.get(f.code, 0) + 1
        return {
            "validator": "dataset_checks_v2",
            "version": VERSION,
            "generated_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "arguments": {"schema": self.schema_arg,
                          "family_map": self.family_map_path,
                          "strict_warnings": self.strict_warnings,
                          "strict_family_map": self.strict_family_map},
            "inputs": inputs,
            "summary": {"errors": self.errors, "warnings": self.warnings,
                        "by_code": dict(sorted(by_code.items())),
                        "exit_code": self.exit_code},
            "findings": [f.to_dict() for f in self.findings],
            "operational_errors": self.operational_errors,
            "checks_run": sorted(CODE_NAMES),
            "checks_passed": ([code for code in sorted(CODE_NAMES) if code not in by_code]
                              if self.report_all else None),
            "checks_skipped": [
                s if isinstance(s, dict) else {"check": s, "reason": "not run"}
                for s in self.skipped
            ] + [
                {"check": code, "reason": "human review required: " + name}
                for code, name in HUMAN_ONLY_CHECKS],
            "limitations": LIMITATIONS,
        }

    def print_human(self) -> None:
        for r in self.results:
            print(f"\n=== {r.path} ===")
            print(f"  sha256      : {r.sha256}")
            print(f"  schema      : {r.schema}")
            print(f"  lines/rows  : {r.physical_lines} physical, {r.parsed_rows} parsed, "
                  f"{r.invalid_rows} invalid")
            print(f"  errors/warn : {r.errors} / {r.warnings}")
            dist = self._distributions(r)
            for key in ("fraud_domain", "language_style", "risk", "exposure_state",
                        "verdict", "action_tier", "example_type"):
                if dist[key]:
                    print(f"  {key:12}: {dist[key]}")
            stats = self._group_stats(r)
            print(f"  groups      : {stats['cross_language_groups']} cross-language "
                  f"({stats['cross_language_tier_consistent']} tier-consistent), "
                  f"{stats['counterfactual_groups']} counterfactual "
                  f"({stats['counterfactual_pairs_tier_changed']} tier-changing)")
        if self.cross_findings:
            print("\n=== cross-file checks ===")
            for f in self.cross_findings:
                loc = Path(f.file).name
                rid = f" [{f.record_id}]" if f.record_id else ""
                print(f"  {f.severity.upper():7} {f.code} {loc}{rid}: {f.message}")
        for r in self.results:
            for f in r.findings:
                loc = f"{Path(f.file).name}" + (f":{f.line}" if f.line else "")
                rid = f" [{f.record_id}]" if f.record_id else ""
                print(f"  {f.severity.upper():7} {f.code} {loc}{rid}: {f.message}")
        if self.skipped:
            print("\n  skipped checks:")
            for s in self.skipped:
                print(f"    - {s}")
        for e in self.operational_errors:
            print(f"\n  OPERATIONAL ERROR: {e}")
        print(f"\nTOTAL: {self.errors} error(s), {self.warnings} warning(s), "
              f"exit code {self.exit_code}")


def _count(values) -> dict:
    out: dict = {}
    for v in values:
        key = v if isinstance(v, (str, int, float, bool, type(None))) else repr(v)
        out[key] = out.get(key, 0) + 1
    return out


LIMITATIONS = [
    "Lexical similarity (token Jaccard) is a heuristic; it does not prove semantic equivalence or duplication.",
    "Passing validation does not guarantee dataset safety, correctness or quality.",
    "Script ratios cannot reliably distinguish English from Banglish or assess naturalness.",
    "Semantic checks S1-S10 require fluent human review.",
    "Guidance source support is checked against the register status list, not by reading the sources.",
    "Scenario-family leakage needs an explicit --family-map; held-out rows carry no scenario field.",
    "Cross-language semantic equivalence and counterfactual single-fact changes cannot be proven automatically.",
]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="FraudDialect dataset validation engine (schema v2/v3 and held-out).",
        epilog="Exit codes: 0 no errors, 1 validation errors, 2 operational failure.")
    p.add_argument("files", nargs="+", help="JSONL file(s) to validate")
    p.add_argument("--schema", default="auto",
                   choices=["auto", "seed", "seed-v3", "seed-v2", "heldout"],
                   help="schema mode (default auto-detect)")
    p.add_argument("--json", dest="json_path", help="write a machine-readable JSON report")
    p.add_argument("--family-map", help="JSON object mapping id/scenario to a family")
    p.add_argument("--strict-family-map", action="store_true",
                   help="exit 1 when family-map coverage is incomplete")
    p.add_argument("--report-all", action="store_true",
                   help="include passing checks in the JSON report")
    p.add_argument("--strict-warnings", action="store_true",
                   help="exit 1 when warnings exist")
    p.add_argument("--quiet", action="store_true", help="suppress human-readable output")
    return p


def load_family_map(path: str | None) -> dict | None:
    if not path:
        return None
    duplicates: list[str] = []

    def hook(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                duplicates.append(key)
            obj[key] = value
        return obj

    with open(path, encoding="utf-8") as fh:
        data = json.load(fh, object_pairs_hook=hook)
    if not isinstance(data, dict):
        raise ValueError("family map must be a JSON object")
    if duplicates:
        raise ValueError(f"duplicate family-map keys: {sorted(set(duplicates))}")
    out: dict[str, str] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("family map contains an empty identifier")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"family for {key!r} must be a non-empty string, "
                             f"got {type(value).__name__}")
        out[key] = value
    return out


def run(argv=None) -> Report:
    args = build_parser().parse_args(argv)
    report = Report(schema_arg=args.schema, family_map_path=args.family_map,
                    strict_warnings=args.strict_warnings, report_all=args.report_all,
                    strict_family_map=args.strict_family_map)
    try:
        family_map = load_family_map(args.family_map)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report.operational_errors.append(f"invalid --family-map: {exc}")
        family_map = None
    # normalise the schema alias
    explicit = "seed-v3" if args.schema == "seed" else args.schema
    for raw in args.files:
        path = Path(raw)
        if not path.is_file():
            report.operational_errors.append(f"file not found or not readable: {path}")
            continue
        try:
            result = load_file(path, explicit)
        except OSError as exc:
            report.operational_errors.append(f"cannot read {path}: {exc}")
            continue
        report.results.append(result)
        if result.schema == "mixed":
            continue
        if result.schema == "seed-v1":
            result.add("E026", "error",
                       "unsupported legacy schema (seed v1: missing fraud_domain/risk/exposure_state); "
                       "convert to v2 or v3 explicitly")
            continue
        if result.schema == "heldout":
            for r in result.rows:
                validate_heldout_row(r.data, result, r.line)
            check_heldout_coverage(result)
        else:
            if result.schema == "seed-v2":
                result.add("W007", "warning",
                           "legacy schema v2: guidance_refs is absent (added in schema v3)")
            for r in result.rows:
                validate_seed_row(r.data, result, r.line, result.schema)
        check_ids(result)
        check_groups(result)
        check_counterfactuals(result, result.schema)
        check_duplicates(result)
        if not result.rows:
            result.add("W021", "warning", "file contains no records")
    if len(report.results) > 1:
        cross, skipped = cross_file_checks(report.results, family_map,
                                           report.strict_family_map)
        report.cross_findings.extend(cross)
        report.skipped.extend(skipped)
    elif family_map is None:
        report.skipped.append("scenario-family leakage: no --family-map supplied")
    if args.json_path:
        out = Path(args.json_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report.to_dict(), ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
    if not args.quiet:
        report.print_human()
    return report


def main(argv=None) -> int:
    # Windows consoles default to cp1252 and cannot print Bengali text.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    report = run(argv)
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())
