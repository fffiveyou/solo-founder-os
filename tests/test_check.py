"""Negative tests use synthetic fixtures; they are not real user evidence."""

from __future__ import annotations

import copy
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("founder_check", Path(__file__).resolve().parents[1] / "scripts" / "check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


def case(real=False):
    claims = [
        {"id": name, "kind": "fact" if real else "simulation", "category": category,
         "statement": "Synthetic test fixture, not real evidence.", "source": "private fixture source",
         "observed_on": "2026-12-03" if real else "", "limitations": "Structure testing only."}
        for name, category in (("D", "demand"), ("C", "commitment"), ("B", "delivery"), ("U", "usage"), ("P", "publication"))
    ]
    approved = {"status": "PASS", "reviewer": "fixture-human", "reviewed_on": "2026-12-03", "evidence": ["D", "C"], "scope": "One test delivery; resource cap is fixture-only."}
    stages = []
    for number in range(1, 7):
        gate = {"status": "NOT_REQUIRED" if number < 3 else "PENDING", "reviewer": "", "reviewed_on": "", "evidence": [], "scope": "Paper exercise only."}
        if real and number >= 3:
            gate = copy.deepcopy(approved)
            if number == 5:
                gate["evidence"] = ["B"]
            if number == 6:
                gate["evidence"] = ["U"]
        decision = {1: "EXPLORE", 2: "PLAN", 3: "GO" if real else "HOLD", 4: "PLAN", 5: "PLAN", 6: "REVIEW"}[number]
        stages.append({"id": number, "status": "DONE" if real else "SIMULATED", "decision": decision, "inputs": ["fixture"], "outputs": ["fixture"], "claims": ["D", "C", "B", "U", "P"], "gate": gate})
    return {"schema_version": 1, "id": "test-only", "mode": "real" if real else "simulation", "route": "go", "decision": "GO" if real else "HOLD", "development_allowed": real, "claims": claims, "stages": stages}


def markdown(record):
    return "# Fixture\n\n事实：仅供测试，非真实证据。\n假设：未验证。\n模拟：构造测试。\n\n```json\n" + json.dumps(record, ensure_ascii=False, indent=2) + "\n```\n"


class RecordTests(unittest.TestCase):
    def invalid(self, record, expected):
        self.assertTrue(any(expected in error for error in check.validate_record(record)), check.validate_record(record))

    def test_simulated_hold_and_structurally_real_go(self):
        self.assertEqual([], check.validate_record(case()))
        self.assertEqual([], check.validate_record(case(real=True)))

    def test_simulation_cannot_authorize_development_or_go(self):
        record = case()
        record.update(decision="GO", development_allowed=True)
        self.invalid(record, "simulation cannot authorize")
        self.invalid(record, "simulation overall decision")

    def test_simulation_cannot_impersonate_reviewer(self):
        record = case()
        record["stages"][2]["gate"]["reviewer"] = "pretend human"
        self.invalid(record, "impersonate")

    def test_early_and_execution_stages_cannot_issue_go(self):
        for number in (1, 2, 4, 5):
            with self.subTest(stage=number):
                record = case()
                record["stages"][number - 1]["decision"] = "GO"
                self.invalid(record, f"stage {number}: invalid decision for this stage")

    def test_stage_three_go_cannot_bypass_pending_gate(self):
        simulated = case()
        simulated["stages"][2].update(decision="GO", status="BLOCKED")
        self.invalid(simulated, "stage 3: GO requires real mode, DONE status and human gate PASS")
        for status, gate_status in (("BLOCKED", "PASS"), ("DONE", "PENDING")):
            with self.subTest(status=status, gate=gate_status):
                record = case(True)
                record["stages"] = record["stages"][:3]
                record.update(decision="HOLD", development_allowed=False)
                record["stages"][2]["status"] = status
                record["stages"][2]["gate"]["status"] = gate_status
                self.invalid(record, "stage 3: GO requires real mode, DONE status and human gate PASS")

    def test_review_go_requires_real_completed_human_review(self):
        simulated = case()
        simulated["stages"][5]["decision"] = "GO"
        self.invalid(simulated, "stage 6: GO requires real mode, DONE status and human gate PASS")
        record = case(True)
        record["stages"][5]["decision"] = "GO"
        self.assertEqual([], check.validate_record(record))
        record["stages"][5].update(status="BLOCKED")
        record["stages"][5]["gate"]["status"] = "PENDING"
        self.invalid(record, "stage 6: GO requires real mode, DONE status and human gate PASS")

    def test_assumptions_cannot_pass_gate(self):
        record = case(True)
        record["claims"][0]["kind"] = "assumption"
        self.invalid(record, "factual evidence only")
        self.invalid(record, "factual demand and commitment")

    def test_price_alone_does_not_prove_demand(self):
        record = case(True)
        record["claims"][0]["category"] = "pricing"
        self.invalid(record, "factual demand and commitment")

    def test_kill_stops_immediately(self):
        record = case()
        record["route"], record["decision"] = "kill", "KILL"
        record["stages"][0]["decision"] = "KILL"
        self.invalid(record, "KILL must terminate")
        record["stages"] = record["stages"][:1]
        self.assertEqual([], check.validate_record(record))

    def test_narrow_cannot_authorize_development(self):
        record = case(True)
        record["decision"] = "NARROW"
        self.invalid(record, "KILL/NARROW cannot authorize")

    def test_real_completion_requires_prior_execution(self):
        record = case(True)
        record["stages"][3]["status"] = "SIMULATED"
        self.invalid(record, "prior stages must be DONE")

    def test_delivery_and_usage_must_be_actual_facts(self):
        record = case(True)
        record["claims"][2]["kind"] = "simulation"
        record["claims"][3]["kind"] = "assumption"
        self.invalid(record, "factual delivery evidence")
        self.invalid(record, "factual usage evidence")

    def test_stage_four_cannot_expand_approval(self):
        record = case(True)
        record["stages"][3]["gate"]["scope"] = "Unlimited publishing budget"
        self.invalid(record, "inherit G1")

    def test_unknown_refs_duplicate_ids_and_stage_gaps_fail(self):
        record = case()
        record["claims"].append(copy.deepcopy(record["claims"][0]))
        record["stages"][0]["claims"] = ["UNKNOWN"]
        record["stages"][1]["id"] = 6
        self.invalid(record, "duplicate claim")
        self.invalid(record, "unknown claim")
        self.invalid(record, "consecutive")

    def test_fact_requires_source_date_and_limitation(self):
        record = case(True)
        record["claims"][0].update(source="", observed_on="2026-02-30", limitations="")
        self.invalid(record, "source is required")
        self.invalid(record, "ISO observation")
        self.invalid(record, "limitations is required")

    def test_malformed_types_return_errors(self):
        for record in (None, [], {}, {**case(), "stages": [None]}, {**case(), "claims": [None]}, {**case(), "schema_version": True}):
            self.assertTrue(check.validate_record(record))
        record = case(True)
        record["claims"][0]["category"] = []
        self.invalid(record, "invalid evidence category")

    def test_stage_three_cannot_finish_before_gate(self):
        record = case(True)
        record.update(decision="HOLD", development_allowed=False)
        record["stages"] = record["stages"][:3]
        record["stages"][2]["gate"]["status"] = "PENDING"
        self.invalid(record, "stage 3 DONE requires G1 PASS")

    def test_real_development_can_be_approved_before_execution(self):
        record = case(True)
        record["stages"] = record["stages"][:4]
        record["stages"][3].update(status="PLANNED", claims=["D", "C"])
        self.assertEqual([], check.validate_record(record))

    def test_real_launch_can_be_approved_before_publication(self):
        record = case(True)
        record["stages"] = record["stages"][:5]
        record["stages"][4].update(status="PLANNED", claims=["B"])
        self.assertEqual([], check.validate_record(record))

    def test_planned_execution_requires_completed_prior_work_and_permission(self):
        for number in (4, 5):
            with self.subTest(stage=number):
                record = case(True)
                record["stages"] = record["stages"][:number]
                record["stages"][-1]["status"] = "PLANNED"
                record["stages"][-1]["gate"]["status"] = "PENDING"
                self.invalid(record, "DONE/PLANNED requires its human gate PASS")
                record["stages"][-2]["status"] = "BLOCKED"
                self.invalid(record, "prior stages must be DONE")

    def test_planned_cannot_label_other_stages_as_approved_work(self):
        for number in (1, 2, 3, 6):
            with self.subTest(stage=number):
                record = case(True)
                record["stages"][number - 1]["status"] = "PLANNED"
                self.invalid(record, "PLANNED is only valid for stages 4 and 5")

    def test_g1_cannot_override_hold_or_incompatible_prior_decisions(self):
        for number, decision, message in ((1, "HOLD", "stage 1 EXPLORE"), (2, "HOLD", "stage 2 PLAN or NARROW"), (3, "HOLD", "stage 3 GO")):
            with self.subTest(stage=number):
                record = case(True)
                record["stages"][number - 1]["decision"] = decision
                self.invalid(record, message)
        narrowed = case(True)
        narrowed["stages"][1]["decision"] = "NARROW"
        self.assertEqual([], check.validate_record(narrowed))

    def test_launch_permission_is_not_publication_evidence(self):
        record = case(True)
        record["stages"][4]["claims"] = ["B"]
        self.invalid(record, "factual publication evidence")
        record["stages"][4]["claims"] = ["P"]
        record["claims"][4]["kind"] = "simulation"
        self.invalid(record, "factual publication evidence")

    def test_launch_gate_requires_delivery_in_its_evidence(self):
        record = case(True)
        record["stages"][4]["gate"]["evidence"] = ["D", "C"]
        self.invalid(record, "G2 PASS requires factual delivery evidence")

    def test_planned_review_and_simulation_cannot_claim_pass(self):
        record = case(True)
        record["stages"][5]["status"] = "PLANNED"
        self.invalid(record, "G3 PASS requires stage 6 DONE")
        simulated = case()
        simulated["stages"][3]["status"] = "PLANNED"
        self.invalid(simulated, "PLANNED is reserved for real records")

    def test_exactly_one_json_record_and_explicit_labels(self):
        valid = markdown(case())
        self.assertEqual([], check.check_record_text(valid))
        self.assertTrue(check.check_record_text(valid + valid))
        self.assertTrue(check.check_record_text(valid.replace("事实：", "已知：")))
        self.assertTrue(check.check_record_text("```json\n{bad}\n```"))
        self.assertTrue(check.check_record_text('```json\n{"mode":"real","mode":"simulation"}\n```'))


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="solo-founder-check-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.files = ["README.md", "examples/case.md", "target.md"]
        for phase in check.PHASES:
            rel = f"skills/{phase}/prompt.md"
            self.files.append(rel)
            self.write(rel, "\n\n".join(f"## {field}\n\nNonempty contract." for field in check.FIELDS))
        self.write("examples/case.md", markdown(case()))
        self.write("target.md", "# Target\n\n## 证据记录\n\nContent.\n")
        self.write_readme()

    def write(self, rel, text):
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def write_readme(self, extra=""):
        self.write("README.md", "# Test\n\n" + extra + "\n<!-- inventory:start -->\n" + "\n".join(f"- [{x}]({x})" for x in self.files) + "\n<!-- inventory:end -->\n")

    def test_valid_inventory_and_internal_anchor(self):
        self.write_readme("[Evidence](target.md#证据记录)")
        self.assertEqual([], check.check_repository(self.root))

    def test_broken_internal_link_and_anchor(self):
        self.write_readme("[Lost](missing.md) [Bad](target.md#absent)")
        errors = check.check_repository(self.root)
        self.assertTrue(any("broken internal link" in x for x in errors))
        self.assertTrue(any("missing anchor" in x for x in errors))

    def test_path_escape_is_rejected(self):
        self.write_readme("[Escape](../outside.md) [Encoded](%2e%2e/outside.md)")
        self.assertEqual(2, sum("escapes repository" in x for x in check.check_repository(self.root)))

    def test_stage_required_field_cannot_be_empty(self):
        self.write("skills/review/prompt.md", "## 输入\n\n## 输出\ntext")
        self.assertTrue(any("missing/empty field 输入" in x for x in check.check_repository(self.root)))

    def test_unindexed_file_is_not_silently_ignored(self):
        self.write("new-feature.txt", "Unindexed product file")
        self.assertTrue(any("unindexed file: new-feature.txt" in x for x in check.check_repository(self.root)))

    def test_reference_links_are_checked_but_code_examples_are_not(self):
        self.write_readme("[Bad][missing]\n\n```md\n[Example](nonexistent.md)\n```\n\n`[Example](nonexistent.md)`")
        errors = check.check_repository(self.root)
        self.assertTrue(any("undefined link reference" in x for x in errors))
        self.assertFalse(any("nonexistent.md" in x for x in errors))

    def test_cli_record_mode_reports_failure(self):
        self.write("bad.md", "```json\nnull\n```\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(1, check.main(["--record", str(self.root / "bad.md")]))


if __name__ == "__main__":
    unittest.main()
