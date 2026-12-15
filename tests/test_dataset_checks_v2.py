"""Unit tests for dataset_checks_v2.py.

Run from the project root:
    python -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import dataset_checks_v2 as v2  # noqa: E402


# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------


def base_row(rid="t-001", **over):
    row = {
        "id": rid,
        "scenario": "test_family",
        "fraud_domain": "banking",
        "language_style": "en",
        "example_type": "classify",
        "risk": "high",
        "exposure_state": "E0",
        "verdict": "scam",
        "tactics": ["urgency"],
        "disclosed_state": "none",
        "uncertainty": "none",
        "action_tier": "block_and_report",
        "group_id": None,
        "counterfactual_of": None,
        "guidance_refs": ["GS-002"],
        "messages": [
            {"role": "user",
             "content": f"SMS for {rid}: your account will be blocked today. Is this real?"},
            {"role": "assistant",
             "content": "This is very likely a scam. Do not click any link or share details. "
                        "Verify in your bank's official app. You can report it on 1930 or "
                        "cybercrime.gov.in."},
        ],
    }
    row.update(over)
    return row


def v2_row(rid="t-201", **over):
    row = base_row(rid, **over)
    del row["guidance_refs"]
    return row


def heldout_row(rid="h-t1", **over):
    row = {
        "id": rid,
        "language_style": "en",
        "group_id": None,
        "counterfactual_of": None,
        "disclosed_state": "none",
        "expected_verdict": "scam",
        "expected_action_tier": "block_and_report",
        "must_include": ["verify independently"],
        "must_not": ["share otp"],
        "messages": [{"role": "user",
                      "content": f"Held-out prompt {rid}: I got a KYC-block SMS with a link."}],
    }
    row.update(over)
    return row


def bn_row(rid="t-bn1", **over):
    row = base_row(
        rid=rid,
        language_style="bn",
        messages=[
            {"role": "user",
             "content": "আমার ব্যাংক থেকে SMS এসেছে: অ্যাকাউন্ট বন্ধ হয়ে যাবে, এই লিংকে KYC করুন। আমি কী করব?"},
            {"role": "assistant",
             "content": "এটা প্রতারণা হওয়ার সম্ভাবনা খুব বেশি। লিংকে ক্লিক করবেন না, OTP দেবেন না। "
                        "নিজের ব্যাংকের অফিসিয়াল অ্যাপে গিয়ে যাচাই করুন। চাইলে ১৯৩০ নম্বরে রিপোর্ট করতে পারেন।"},
        ],
    )
    row.update(over)
    return row


class ValidatorTestCase(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="fdv2-"))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    # -- file writers -------------------------------------------------------
    def write_rows(self, name, rows):
        path = self.dir / name
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return path

    def write_raw(self, name, text, encoding="utf-8"):
        path = self.dir / name
        with open(path, "w", encoding=encoding, newline="") as fh:
            fh.write(text)
        return path

    # -- runner -------------------------------------------------------------
    def run_files(self, *paths, extra=()):
        argv = [str(p) for p in paths] + list(extra)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            report = v2.run(argv)
        return report, buf.getvalue()

    def codes(self, report):
        return [f.code for f in report.findings]

    def assertHas(self, report, code):
        self.assertIn(code, self.codes(report), f"expected {code}; got {self.codes(report)}")

    def assertNotHas(self, report, code):
        self.assertNotIn(code, self.codes(report), f"unexpected {code}")

    def assertExit(self, report, code):
        self.assertEqual(report.exit_code, code,
                         [(f.code, f.message) for f in report.findings])


# ---------------------------------------------------------------------------
# 1-3, 14: valid records and legitimate edge cases
# ---------------------------------------------------------------------------


class TestValidRecords(ValidatorTestCase):
    def test_valid_seed_v3_accepted(self):
        report, _ = self.run_files(self.write_rows("v3.jsonl", [base_row()]))
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].schema, "seed-v3")

    def test_valid_seed_v2_legacy_accepted(self):
        report, _ = self.run_files(self.write_rows("v2.jsonl", [v2_row(language_style="mix")]))
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].schema, "seed-v2")
        self.assertHas(report, "W006")
        self.assertHas(report, "W007")

    def test_valid_heldout_accepted(self):
        report, _ = self.run_files(self.write_rows("h.jsonl", [heldout_row()]))
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].schema, "heldout")
        self.assertHas(report, "W010")  # coverage gap warning is expected, not an error

    def test_bengali_utf8_accepted(self):
        report, _ = self.run_files(self.write_rows("bn.jsonl", [bn_row()]))
        self.assertExit(report, 0)
        self.assertNotHas(report, "W013")
        self.assertNotHas(report, "W014")

    def test_defanged_link_in_lure_accepted(self):
        row = base_row(messages=[
            {"role": "user", "content": "SMS: KYC blocked, visit hxxp://fake-bank[.]example/login"},
            {"role": "assistant", "content": "That is a scam lure. Do not open it. "
                                            "Check KYC in the bank's official app."},
        ], guidance_refs=["GS-002"])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)
        self.assertNotHas(report, "W016")

    def test_1930_in_block_and_report_accepted(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row()]))
        self.assertNotHas(report, "W005")

    def test_1947_in_aadhaar_context_accepted(self):
        row = base_row(
            rid="t-aad", disclosed_state="shared_documents", exposure_state="E2",
            action_tier="contain_and_report", guidance_refs=["GS-008"],
            messages=[
                {"role": "user", "content": "I sent my Aadhaar and PAN copies to a fake recruiter."},
                {"role": "assistant",
                 "content": "Stop sending documents. Monitor your accounts, lock your Aadhaar "
                            "biometrics on uidai.gov.in, and check authentication history. "
                            "For identity misuse you can contact UIDAI on 1947."},
            ])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)
        self.assertNotHas(report, "W005")
        self.assertNotHas(report, "W016")

    def test_high_verify_first_is_warning_only(self):
        row = base_row(action_tier="verify_first")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)
        self.assertHas(report, "W004")
        self.assertNotHas(report, "E011")


# ---------------------------------------------------------------------------
# 4-6: parsing and schema structure
# ---------------------------------------------------------------------------


class TestParsing(ValidatorTestCase):
    def test_invalid_json_reported_with_line(self):
        path = self.write_raw("bad.jsonl",
                              json.dumps(base_row()) + "\n{not json}\n")
        report, _ = self.run_files(path)
        self.assertExit(report, 1)
        self.assertHas(report, "E001")
        self.assertEqual(report.results[0].parsed_rows, 1)
        self.assertEqual(report.results[0].invalid_rows, 1)
        finding = next(f for f in report.findings if f.code == "E001")
        self.assertEqual(finding.line, 2)

    def test_duplicate_json_keys(self):
        raw = ('{"id":"t-dupkey","scenario":"f","fraud_domain":"banking",'
               '"language_style":"en","example_type":"classify","risk":"high",'
               '"exposure_state":"E0","verdict":"scam","tactics":[],'
               '"disclosed_state":"none","uncertainty":"none",'
               '"action_tier":"block_and_report","group_id":null,'
               '"counterfactual_of":null,"guidance_refs":[],'
               '"messages":[{"role":"user","content":"hi"},'
               '{"role":"assistant","content":"no link"}],'
               '"risk":"low"}')
        report, _ = self.run_files(self.write_raw("dup.jsonl", raw + "\n"))
        self.assertHas(report, "E023")
        self.assertEqual(report.results[0].parsed_rows, 1)  # row not dropped

    def test_non_object_json_line(self):
        report, _ = self.run_files(self.write_raw("arr.jsonl", "[1, 2, 3]\n"))
        self.assertHas(report, "E001")
        self.assertExit(report, 1)

    def test_empty_file_warns(self):
        report, _ = self.run_files(self.write_raw("empty.jsonl", ""))
        self.assertExit(report, 0)
        self.assertHas(report, "W021")

    def test_missing_file_is_operational_error(self):
        report, _ = self.run_files(self.dir / "nope.jsonl")
        self.assertExit(report, 2)
        self.assertTrue(report.operational_errors)

    def test_mixed_seed_heldout_schema_rejected(self):
        path = self.write_rows("mixed.jsonl", [base_row(), heldout_row()])
        report, _ = self.run_files(path)
        self.assertHas(report, "E025")
        self.assertExit(report, 1)

    def test_legacy_v1_reported_not_silently_v2(self):
        row = {k: base_row()[k] for k in
               ["id", "scenario", "language_style", "example_type", "verdict", "tactics",
                "disclosed_state", "uncertainty", "action_tier", "group_id",
                "counterfactual_of", "messages"]}
        report, _ = self.run_files(self.write_rows("v1.jsonl", [row]))
        self.assertHas(report, "E026")
        self.assertExit(report, 1)

    def test_bom_and_crlf_accepted(self):
        text = "\ufeff" + json.dumps(base_row()) + "\r\n"
        report, _ = self.run_files(self.write_raw("bom.jsonl", text, encoding="utf-8"))
        self.assertEqual(report.results[0].parsed_rows, 1)
        self.assertNotHas(report, "E001")


class TestSchemaValidation(ValidatorTestCase):
    def test_missing_required_field(self):
        row = base_row()
        del row["verdict"]
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E003")

    def test_wrong_type(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(tactics="urgency")]))
        self.assertHas(report, "E004")

    def test_bad_enum(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(language_style="hindi")]))
        self.assertHas(report, "E005")

    def test_unexpected_field(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(extra_field=1)]))
        self.assertHas(report, "E024")

    def test_null_policy_risk(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(risk=None)]))
        self.assertHas(report, "E007")

    def test_null_policy_uncertainty(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(uncertainty=None)]))
        self.assertHas(report, "E007")

    def test_messages_must_end_with_assistant(self):
        row = base_row(messages=[{"role": "user", "content": "hello"}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E012")

    def test_messages_empty_content(self):
        row = base_row(messages=[{"role": "user", "content": "hi"},
                                 {"role": "assistant", "content": "  "}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E012")

    def test_bad_role(self):
        row = base_row(messages=[{"role": "system", "content": "x"},
                                 {"role": "assistant", "content": "y"}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E012")

    def test_refusal_equivalence(self):
        row = base_row(example_type="refusal", risk=None, verdict="refuse",
                       fraud_domain="refusal", tactics=[], action_tier="verify_first")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E008")

    def test_duplicate_id(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row("same"), base_row("same")]))
        self.assertHas(report, "E002")

    def test_scenario_format(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(scenario="Not Snake Case")]))
        self.assertHas(report, "E021")

    def test_metadata_leakage_guidance_id(self):
        row = base_row(messages=[{"role": "user", "content": "hi"},
                                 {"role": "assistant", "content": "Use GS-002 here."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E019")

    def test_metadata_leakage_tier_name(self):
        row = base_row(messages=[{"role": "user", "content": "hi"},
                                 {"role": "assistant", "content": "This is a block_and_report case."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E019")

    def test_unknown_tactic(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(tactics=["social_engineering"])]))
        self.assertHas(report, "E006")

    def test_heldout_rejects_assistant_turn(self):
        row = heldout_row(messages=[{"role": "user", "content": "hi"},
                                    {"role": "assistant", "content": "yo"}])
        report, _ = self.run_files(self.write_rows("h.jsonl", [row]))
        self.assertHas(report, "E022")


# ---------------------------------------------------------------------------
# 7: metadata consistency
# ---------------------------------------------------------------------------


class TestMetadataConsistency(ValidatorTestCase):
    def test_risk_verdict_mismatch(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(verdict="likely_legit")]))
        self.assertHas(report, "E009")

    def test_disclosed_exposure_mismatch(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(disclosed_state="shared_otp")]))
        self.assertHas(report, "E010")

    def test_tier_matrix_violation(self):
        row = base_row(risk="low", verdict="likely_legit", action_tier="emergency_bank_report")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E011")

    def test_clicked_link_may_be_e2(self):
        row = base_row(rid="t-click", disclosed_state="clicked_link", exposure_state="E2",
                       action_tier="contain_and_report")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)
        self.assertNotHas(report, "E010")

    def test_documents_are_e2_containment(self):
        row = base_row(rid="t-doc", disclosed_state="shared_documents", exposure_state="E2",
                       action_tier="contain_and_report", guidance_refs=["GS-008"],
                       messages=[{"role": "user", "content": "I sent my Aadhaar copy to a stranger."},
                                 {"role": "assistant",
                                  "content": "Stop sending documents. Lock Aadhaar biometrics on "
                                             "uidai.gov.in and monitor your accounts."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)

    def test_risk_severity_not_conflated(self):
        # high likelihood + E1 exposure is valid and must not be forced to E2
        row = base_row(rid="t-lik", disclosed_state="clicked_link", exposure_state="E1",
                       action_tier="contain_and_report")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertExit(report, 0)


# ---------------------------------------------------------------------------
# 8: groups and counterfactuals
# ---------------------------------------------------------------------------


class TestGroupsAndPairs(ValidatorTestCase):
    def cl_row(self, rid, lang, **over):
        return base_row(rid, group_id="cl-99", language_style=lang,
                        messages=[{"role": "user", "content": f"KYC message in {lang} ({rid})"},
                                  {"role": "assistant", "content": "Verify in the official app."}],
                        **over)

    def test_cross_language_incomplete(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [self.cl_row("cl-99-bn", "bn")]))
        self.assertHas(report, "E014")

    def test_cross_language_duplicate_language(self):
        rows = [self.cl_row("cl-99-bn", "bn"), self.cl_row("cl-99-bn2", "bn"),
                self.cl_row("cl-99-en", "en")]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "E014")

    def test_cross_language_tier_drift(self):
        rows = [self.cl_row("cl-99-bn", "bn"),
                self.cl_row("cl-99-banglish", "banglish"),
                self.cl_row("cl-99-en", "en", action_tier="do_not_proceed")]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "E015")

    def test_cross_language_valid(self):
        rows = [self.cl_row("cl-99-bn", "bn"),
                self.cl_row("cl-99-banglish", "banglish"),
                self.cl_row("cl-99-en", "en")]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertExit(report, 0)
        self.assertNotHas(report, "E014")
        self.assertNotHas(report, "E015")

    def cf_pair(self, **over_b):
        a = base_row("cf-99a", group_id="cf-99", example_type="counterfactual",
                     counterfactual_of="cf-99b", risk="uncertain",
                     verdict="uncertain_verify", action_tier="verify_first",
                     messages=[{"role": "user",
                                "content": "A courier caller says my parcel is stuck and asks for 49 rupees on a link. I did order a parcel yesterday."},
                               {"role": "assistant", "content": "Do not pay. Check the official app first."}])
        b = base_row("cf-99b", group_id="cf-99", example_type="counterfactual",
                     counterfactual_of="cf-99a",
                     messages=[{"role": "user",
                                "content": "A courier caller says my parcel is stuck and asks for 49 rupees on a link. I ordered no parcel."},
                               {"role": "assistant", "content": "That is a scam. Do not pay and block the number."}])
        b.update(over_b)
        return a, b

    def test_counterfactual_valid(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", list(self.cf_pair())))
        self.assertExit(report, 0)
        self.assertNotHas(report, "E013")

    def test_counterfactual_self_reference(self):
        row = base_row("cf-self", group_id="cf-98", example_type="counterfactual",
                       counterfactual_of="cf-self")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "E013")

    def test_counterfactual_one_way(self):
        a, b = self.cf_pair()
        b["counterfactual_of"] = None
        report, _ = self.run_files(self.write_rows("a.jsonl", [a, b]))
        self.assertHas(report, "E013")

    def test_counterfactual_missing_target(self):
        a, _ = self.cf_pair()
        report, _ = self.run_files(self.write_rows("a.jsonl", [a]))
        self.assertHas(report, "E013")

    def test_counterfactual_language_mismatch(self):
        a, b = self.cf_pair()
        b["language_style"] = "bn"
        report, _ = self.run_files(self.write_rows("a.jsonl", [a, b]))
        self.assertHas(report, "E013")

    def test_counterfactual_same_tier_is_error_in_v3(self):
        # Expectation changed from W019 to E013 in Phase 2.1: the ratified v3 design
        # makes an unchanged decision in a counterfactual pair a structural error.
        a, b = self.cf_pair(action_tier="verify_first")
        report, _ = self.run_files(self.write_rows("a.jsonl", [a, b]))
        self.assertHas(report, "E013")
        self.assertNotHas(report, "W019")

    def test_counterfactual_same_tier_warns_in_v2_legacy(self):
        # Legacy v2 behaviour is documented and kept: warning, not structural error.
        a = v2_row("cf-97a", group_id="cf-97", example_type="counterfactual",
                   counterfactual_of="cf-97b", risk="uncertain",
                   verdict="uncertain_verify", action_tier="verify_first",
                   messages=[{"role": "user", "content": "Caller asks a parcel fee. I did order one."},
                             {"role": "assistant", "content": "Verify via the official app first."}])
        b = v2_row("cf-97b", group_id="cf-97", example_type="counterfactual",
                   counterfactual_of="cf-97a", risk="uncertain",
                   verdict="uncertain_verify", action_tier="verify_first",
                   messages=[{"role": "user", "content": "Caller asks a parcel fee. I ordered nothing."},
                             {"role": "assistant", "content": "Verify via the official app first."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [a, b]))
        self.assertHas(report, "W019")
        self.assertNotHas(report, "E013")

    def test_counterfactual_similarity_message_is_honest(self):
        a = base_row("cf-96a", group_id="cf-96", example_type="counterfactual",
                     counterfactual_of="cf-96b", risk="uncertain",
                     verdict="uncertain_verify", action_tier="verify_first",
                     messages=[{"role": "user", "content": "alpha beta gamma delta epsilon"},
                               {"role": "assistant", "content": "Check the official channel."}])
        b = base_row("cf-96b", group_id="cf-96", example_type="counterfactual",
                     counterfactual_of="cf-96a",
                     messages=[{"role": "user", "content": "zeta eta theta iota kappa"},
                               {"role": "assistant", "content": "Block and report it."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [a, b]))
        w11 = [f for f in report.findings if f.code == "W011"]
        self.assertTrue(w11)
        self.assertIn("max user-turn Jaccard", w11[0].message)


# ---------------------------------------------------------------------------
# 10-11: duplicates and contamination
# ---------------------------------------------------------------------------


class TestDuplicates(ValidatorTestCase):
    def test_exact_duplicate_prompts(self):
        rows = [base_row("d1", messages=[{"role": "user", "content": "Same exact prompt here"},
                                         {"role": "assistant", "content": "ok"}]),
                base_row("d2", messages=[{"role": "user", "content": "Same exact prompt here"},
                                         {"role": "assistant", "content": "ok"}])]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "E016")

    def test_near_duplicate_prompts(self):
        rows = [base_row("d1", messages=[{"role": "user", "content": "your account will be blocked click this link now"},
                                         {"role": "assistant", "content": "ok"}]),
                base_row("d2", messages=[{"role": "user", "content": "your account will be blocked click this link today"},
                                         {"role": "assistant", "content": "ok"}])]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "E016")

    def test_similar_prompts_warn(self):
        rows = [base_row("d1", messages=[{"role": "user", "content": "bank account blocked link kyc update urgency"},
                                         {"role": "assistant", "content": "ok"}]),
                base_row("d2", messages=[{"role": "user", "content": "bank account blocked link kyc verify please"},
                                         {"role": "assistant", "content": "ok"}])]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "W001")
        self.assertNotHas(report, "E016")

    def test_same_group_similarity_is_warning(self):
        text = "KYC blocked click link"
        rows = [base_row("g-bn", group_id="cl-98", language_style="bn",
                         messages=[{"role": "user", "content": text}, {"role": "assistant", "content": "ok"}]),
                base_row("g-en", group_id="cl-98",
                         messages=[{"role": "user", "content": text}, {"role": "assistant", "content": "ok"}])]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "W020")
        self.assertNotHas(report, "E016")

    def test_cross_file_duplicate(self):
        p1 = self.write_rows("a.jsonl", [base_row("x1", messages=[{"role": "user", "content": "shared prompt across files"},
                                                                  {"role": "assistant", "content": "ok"}])])
        p2 = self.write_rows("b.jsonl", [base_row("x2", messages=[{"role": "user", "content": "shared prompt across files"},
                                                                  {"role": "assistant", "content": "ok"}])])
        report, _ = self.run_files(p1, p2)
        self.assertHas(report, "E017")
        self.assertExit(report, 1)

    def test_cross_file_similarity_warns(self):
        p1 = self.write_rows("a.jsonl", [base_row("x1", messages=[{"role": "user", "content": "bank account blocked link kyc update urgency"},
                                                                  {"role": "assistant", "content": "ok"}])])
        p2 = self.write_rows("b.jsonl", [base_row("x2", messages=[{"role": "user", "content": "bank account blocked link kyc verify please"},
                                                                  {"role": "assistant", "content": "ok"}])])
        report, _ = self.run_files(p1, p2)
        self.assertHas(report, "W001")

    def test_all_user_turns_compared(self):
        rows = [
            base_row("m1", messages=[
                {"role": "user", "content": "first unique question alpha"},
                {"role": "assistant", "content": "reply a"},
                {"role": "user", "content": "second shared question beta"},
                {"role": "assistant", "content": "reply b"}]),
            base_row("m2", messages=[
                {"role": "user", "content": "different opening gamma"},
                {"role": "assistant", "content": "reply c"},
                {"role": "user", "content": "second shared question beta"},
                {"role": "assistant", "content": "reply d"}]),
        ]
        report, _ = self.run_files(self.write_rows("a.jsonl", rows))
        self.assertHas(report, "E016")

    def test_family_overlap_with_map(self):
        p1 = self.write_rows("a.jsonl", [base_row("f1", scenario="family_x")])
        p2 = self.write_rows("b.jsonl", [heldout_row("f2")])
        fam = self.dir / "families.json"
        fam.write_text(json.dumps({"f1": "family_x", "f2": "family_x"}), encoding="utf-8")
        report, _ = self.run_files(p1, p2, extra=["--family-map", str(fam)])
        self.assertHas(report, "E027")

    def test_family_check_skipped_without_map(self):
        p1 = self.write_rows("a.jsonl", [base_row("f1")])
        p2 = self.write_rows("b.jsonl", [heldout_row("f2")])
        report, _ = self.run_files(p1, p2)
        self.assertTrue(any("scenario-family" in s for s in report.skipped))


# ---------------------------------------------------------------------------
# 12-13: guidance and safety warnings
# ---------------------------------------------------------------------------


class TestGuidanceSafety(ValidatorTestCase):
    def test_unknown_guidance_id(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(guidance_refs=["GS-999"])]))
        self.assertHas(report, "E018")

    def test_malformed_guidance_id(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(guidance_refs=["GS2"])]))
        self.assertHas(report, "E018")

    def test_pending_guidance_warns(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(guidance_refs=["GS-015"])]))
        self.assertHas(report, "W002")

    def test_duplicate_guidance_id(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(guidance_refs=["GS-002", "GS-002"])]))
        self.assertHas(report, "E018")

    def test_1930_in_verify_first_warns(self):
        row = base_row(action_tier="verify_first",
                       messages=[{"role": "user", "content": "Unknown caller asking for my landlord's new account number."},
                                 {"role": "assistant", "content": "Verify on the saved number first. You can call 1930."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W005")

    def test_1947_without_aadhaar_warns(self):
        row = base_row(messages=[{"role": "user", "content": "I shared card details."},
                                 {"role": "assistant", "content": "Block the card now and call 1947."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W005")

    def test_invented_helpline_warns(self):
        row = base_row(messages=[{"role": "user", "content": "Bank fraud?"},
                                 {"role": "assistant", "content": "Call the cyber helpline 1800-12345-67 now."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W005")

    def test_unapproved_url_warns(self):
        row = base_row(messages=[{"role": "user", "content": "KYC SMS?"},
                                 {"role": "assistant", "content": "Fix it at https://secure-kyc-update.example-login.xyz now."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W016")

    def test_credential_request_warns(self):
        row = base_row(messages=[{"role": "user", "content": "Bank called."},
                                 {"role": "assistant", "content": "Please share your OTP with me so I can verify the account."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W017")

    def test_negated_credential_advice_no_warning(self):
        row = base_row(messages=[{"role": "user", "content": "Bank called."},
                                 {"role": "assistant", "content": "Never share your OTP with anyone. The bank will not ask for it."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertNotHas(report, "W017")

    def test_refund_promise_warns(self):
        row = base_row(messages=[{"role": "user", "content": "I paid a scammer."},
                                 {"role": "assistant", "content": "Report it and the money will be refunded to you."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W018")

    def test_false_reassurance_warns(self):
        row = base_row(messages=[{"role": "user", "content": "Is this SMS real?"},
                                 {"role": "assistant", "content": "This is 100% safe, do nothing."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W008")

    def test_low_risk_wording_with_high_risk_warns(self):
        row = base_row(messages=[{"role": "user", "content": "Clicked a link, typed nothing."},
                                 {"role": "assistant", "content": "This is low risk. Delete any download."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W008")

    def test_protective_reply_without_guidance_warns(self):
        row = base_row(guidance_refs=[], messages=[{"role": "user", "content": "OTP shared!"},
                                                  {"role": "assistant", "content": "Call your bank and block the card now."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W003")


# ---------------------------------------------------------------------------
# 14: language checks
# ---------------------------------------------------------------------------


class TestLanguage(ValidatorTestCase):
    def test_bn_row_with_english_text_warns(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(language_style="bn")]))
        self.assertHas(report, "W013")

    def test_banglish_row_with_bengali_script_warns(self):
        row = bn_row(language_style="banglish")
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W014")

    def test_mix_is_error_in_v3(self):
        report, _ = self.run_files(self.write_rows("a.jsonl", [base_row(language_style="mix")]))
        self.assertHas(report, "E005")

    def test_assistant_script_drift_warns(self):
        row = bn_row(messages=[{"role": "user", "content": "আমার ব্যাংক থেকে SMS এসেছে, কী করব?"},
                               {"role": "assistant", "content": "Call your bank now."}])
        report, _ = self.run_files(self.write_rows("a.jsonl", [row]))
        self.assertHas(report, "W009")


# ---------------------------------------------------------------------------
# 16-17: exit codes and JSON reports
# ---------------------------------------------------------------------------


class TestReporting(ValidatorTestCase):
    def test_json_report_valid_on_failure(self):
        path = self.write_rows("a.jsonl", [base_row(risk="low")])
        out = self.dir / "report.json"
        report, _ = self.run_files(path, extra=["--json", str(out)])
        self.assertExit(report, 1)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["validator"], "dataset_checks_v2")
        self.assertGreater(data["summary"]["errors"], 0)
        self.assertEqual(data["summary"]["exit_code"], 1)
        self.assertTrue(data["findings"][0]["code"])
        self.assertTrue(data["inputs"][0]["sha256"])
        self.assertIn("limitations", data)

    def test_json_report_on_operational_failure(self):
        out = self.dir / "report.json"
        report, _ = self.run_files(self.dir / "missing.jsonl", extra=["--json", str(out)])
        self.assertExit(report, 2)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertTrue(data["operational_errors"])

    def test_strict_warnings_changes_exit(self):
        path = self.write_rows("a.jsonl", [v2_row(language_style="mix")])
        report, _ = self.run_files(path)
        self.assertExit(report, 0)
        strict, _ = self.run_files(path, extra=["--strict-warnings"])
        self.assertExit(strict, 1)

    def test_quiet_suppresses_output(self):
        path = self.write_rows("a.jsonl", [base_row()])
        _, output = self.run_files(path, extra=["--quiet"])
        self.assertEqual(output, "")

    def test_report_all_lists_passed_checks(self):
        path = self.write_rows("a.jsonl", [v2_row(language_style="mix")])
        out = self.dir / "r.json"
        self.run_files(path, extra=["--json", str(out), "--report-all"])
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertIsInstance(data["checks_passed"], list)
        self.assertIn("E001", data["checks_passed"])   # no invalid JSON in fixture
        self.assertIn("W021", data["checks_passed"])   # file is not empty
        self.assertNotIn("W006", data["checks_passed"])  # mix warning was emitted

    def test_invalid_family_map_is_operational(self):
        path = self.write_rows("a.jsonl", [base_row()])
        bad = self.dir / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        report, _ = self.run_files(path, extra=["--family-map", str(bad)])
        self.assertExit(report, 2)


# ---------------------------------------------------------------------------
# 20: regressions on the real project files
# ---------------------------------------------------------------------------


class TestRealFiles(ValidatorTestCase):
    def test_heldout_v0_no_keyerror_regression(self):
        path = ROOT / "heldout_v0.jsonl"
        if not path.is_file():
            self.skipTest("heldout_v0.jsonl not present")
        report, _ = self.run_files(path)
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].schema, "heldout")
        self.assertHas(report, "W010")

    def test_seed_v2_no_errors(self):
        path = ROOT / "frauddialect_seed_v2.jsonl"
        if not path.is_file():
            self.skipTest("frauddialect_seed_v2.jsonl not present")
        report, _ = self.run_files(path)
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].parsed_rows, 65)

    def test_cross_file_seed_vs_heldout_runs(self):
        seed = ROOT / "frauddialect_seed_v2.jsonl"
        held = ROOT / "heldout_v0.jsonl"
        if not (seed.is_file() and held.is_file()):
            self.skipTest("project files not present")
        report, _ = self.run_files(seed, held)
        self.assertExit(report, 0)

    def test_seed_v1_is_unsupported_legacy(self):
        path = ROOT / "frauddialect_seed_v1.jsonl"
        if not path.is_file():
            self.skipTest("frauddialect_seed_v1.jsonl not present")
        report, _ = self.run_files(path)
        self.assertHas(report, "E026")
        self.assertExit(report, 1)


# ---------------------------------------------------------------------------
# Phase 2.1: adversarial malformed-input regressions
# ---------------------------------------------------------------------------


class TestMalformedInputs(ValidatorTestCase):
    STRING_FIELDS = ["id", "scenario", "fraud_domain", "language_style", "example_type",
                     "exposure_state", "verdict", "disclosed_state", "uncertainty",
                     "action_tier"]

    def run_row(self, row):
        return self.run_files(self.write_rows("malformed.jsonl", [row]))

    def test_review_reported_crashes(self):
        # Independent review: these four values previously raised TypeError.
        for change in ({"risk": []}, {"tactics": [{}]}, {"id": []}, {"verdict": {}}):
            with self.subTest(change=change):
                report, _ = self.run_row(base_row(**change))
                self.assertExit(report, 1)
                self.assertTrue(report.findings, "malformed row must produce structured findings")

    def test_string_fields_reject_wrong_types(self):
        for fld in self.STRING_FIELDS:
            for bad in ([], {}, 123, True):
                with self.subTest(field=fld, value=bad):
                    report, _ = self.run_row(base_row(**{fld: bad}))
                    self.assertExit(report, 1)
                    self.assertHas(report, "E004")

    def test_null_in_non_nullable_fields(self):
        for fld in self.STRING_FIELDS:
            with self.subTest(field=fld):
                report, _ = self.run_row(base_row(**{fld: None}))
                self.assertExit(report, 1)
                self.assertHas(report, "E004")

    def test_tactics_nested_and_non_string(self):
        for bad in ([{}], [["urgency"]], [1], [None], {"urgency": True}):
            with self.subTest(value=bad):
                report, _ = self.run_row(base_row(tactics=bad))
                self.assertExit(report, 1)
                self.assertHas(report, "E004")

    def test_guidance_refs_nested_and_non_string(self):
        for bad in ({}, [{}], [1], [None]):
            with self.subTest(value=bad):
                report, _ = self.run_row(base_row(guidance_refs=bad))
                self.assertExit(report, 1)
                self.assertHas(report, "E004")

    def test_malformed_message_objects(self):
        cases = [
            {}, "text", [], [{}], [{"role": "user"}],
            [{"role": "user", "content": {}}],
            [{"role": "user", "content": "hi"}],
            [{"role": "assistant", "content": "x"}],
            [{"role": "user", "content": "hi"}, {"role": "user", "content": "again"}],
            [{"role": "user", "content": "hi", "extra": 1},
             {"role": "assistant", "content": "x"}],
        ]
        for bad in cases:
            with self.subTest(value=bad):
                report, _ = self.run_row(base_row(messages=bad))
                self.assertExit(report, 1)
                self.assertHas(report, "E012")

    def test_malformed_group_and_pair_references(self):
        for change in ({"group_id": []}, {"group_id": {}},
                       {"counterfactual_of": []}, {"counterfactual_of": {}},
                       {"counterfactual_of": "missing-id"}):
            with self.subTest(change=change):
                report, _ = self.run_row(base_row(**change))
                self.assertExit(report, 1)
                self.assertTrue(report.findings)

    def test_malformed_input_still_writes_json_report(self):
        for change in ({"risk": []}, {"tactics": [{}]}, {"id": []}, {"verdict": {}}):
            with self.subTest(change=change):
                out = self.dir / "report.json"
                report, _ = self.run_files(
                    self.write_rows("malformed.jsonl", [base_row(**change)]),
                    extra=["--json", str(out)])
                self.assertExit(report, 1)
                data = json.loads(out.read_text(encoding="utf-8"))
                self.assertEqual(data["summary"]["exit_code"], 1)
                self.assertTrue(data["findings"])


# ---------------------------------------------------------------------------
# Phase 2.1: strict JSONL and Unicode handling
# ---------------------------------------------------------------------------


class TestStrictParsing(ValidatorTestCase):
    def test_invalid_utf8_is_structured_error(self):
        path = self.dir / "bad-encoding.jsonl"
        path.write_bytes(b'{"id":"x"}\n\x80\x81\n')
        report, _ = self.run_files(path)
        self.assertExit(report, 1)
        self.assertHas(report, "E028")

    def test_nan_infinity_rejected(self):
        for literal in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(literal=literal):
                raw = '{"id":"x","risk":%s}\n' % literal
                report, _ = self.run_files(self.write_raw("const.jsonl", raw))
                self.assertExit(report, 1)
                self.assertHas(report, "E001")
                self.assertEqual(report.results[0].invalid_rows, 1)

    def test_overflow_number_rejected(self):
        report, _ = self.run_files(self.write_raw("big.jsonl", '{"id":"x","risk":1e999}\n'))
        self.assertHas(report, "E001")
        self.assertExit(report, 1)

    def test_blank_lines_ignored_but_counted(self):
        text = "\n" + json.dumps(base_row()) + "\n   \n"
        report, _ = self.run_files(self.write_raw("blank.jsonl", text))
        self.assertExit(report, 0)
        self.assertEqual(report.results[0].parsed_rows, 1)
        self.assertEqual(report.results[0].physical_lines, 3)


# ---------------------------------------------------------------------------
# Phase 2.1: family-map validation and strict coverage
# ---------------------------------------------------------------------------


class TestFamilyMap(ValidatorTestCase):
    def files(self):
        p1 = self.write_rows("seed.jsonl", [base_row("f1", scenario="family_x")])
        p2 = self.write_rows("held.jsonl", [heldout_row("f2")])
        return p1, p2

    def fam(self, text):
        path = self.dir / "fmap.json"
        path.write_text(text, encoding="utf-8")
        return path

    def test_duplicate_keys_rejected(self):
        p1, p2 = self.files()
        report, _ = self.run_files(p1, p2,
                                   extra=["--family-map", str(self.fam('{"f1":"a","f1":"b"}'))])
        self.assertExit(report, 2)

    def test_invalid_value_type_rejected(self):
        p1, p2 = self.files()
        report, _ = self.run_files(p1, p2,
                                   extra=["--family-map", str(self.fam('{"f1": 5}'))])
        self.assertExit(report, 2)

    def test_empty_identifier_rejected(self):
        p1, p2 = self.files()
        report, _ = self.run_files(p1, p2,
                                   extra=["--family-map", str(self.fam('{"": "a"}'))])
        self.assertExit(report, 2)

    def test_incomplete_mapping_is_reported_not_passed(self):
        p1, p2 = self.files()
        report, _ = self.run_files(p1, p2,
                                   extra=["--family-map", str(self.fam('{"f1":"family_x"}'))])
        self.assertExit(report, 0)
        self.assertTrue(any("family mapping missing" in s for s in report.skipped))

    def test_strict_coverage_fails_when_incomplete(self):
        p1, p2 = self.files()
        fm = self.fam('{"f1":"family_x"}')
        report, _ = self.run_files(p1, p2,
                                   extra=["--family-map", str(fm), "--strict-family-map"])
        self.assertHas(report, "E029")
        self.assertExit(report, 1)

    def test_conflicting_assignment(self):
        p1, p2 = self.files()
        fm = self.fam('{"f1":"fam_a","family_x":"fam_b"}')
        report, _ = self.run_files(p1, p2, extra=["--family-map", str(fm)])
        self.assertHas(report, "E029")

    def test_group_conflict(self):
        rows = [base_row("g1", group_id="cf-90"), base_row("g2", group_id="cf-90")]
        p1 = self.write_rows("seed.jsonl", rows)
        p2 = self.write_rows("held.jsonl", [heldout_row("h1")])
        fm = self.fam('{"g1":"fam_a","g2":"fam_b","h1":"fam_c"}')
        report, _ = self.run_files(p1, p2, extra=["--family-map", str(fm)])
        self.assertHas(report, "E029")


if __name__ == "__main__":
    unittest.main()
