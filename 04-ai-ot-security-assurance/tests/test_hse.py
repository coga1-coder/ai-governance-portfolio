import unittest, tempfile
from pathlib import Path
from hse import assess, closure, fixtures, run
class HSETests(unittest.TestCase):
    def test_01_all_routing_scenarios(self):
        for report,expected in fixtures():
            with self.subTest(id=report["case_id"]):self.assertEqual(assess(report)["disposition"],expected)
    def test_02_missing_report(self):self.assertEqual(assess(None)["reason"],"INVALID_REPORT")
    def test_03_no_ml_override(self):
        r=dict(fixtures()[0][0],model_score=0)
        self.assertEqual(assess(r)["disposition"],"ESCALATE_HSE")
    def test_04_invalid_asset(self):
        self.assertEqual(assess(dict(fixtures()[0][0],asset="unknown"))["reason"],"INVALID_REPORT")
    def test_05_severity_floor(self):
        self.assertEqual(assess(dict(fixtures()[3][0],severity=5,likelihood=1))["disposition"],"ESCALATE_HSE")
    def test_06_active_hazard_priority(self):
        self.assertEqual(assess(dict(fixtures()[3][0],active_hazard=True))["disposition"],"ESCALATE_HSE")
    def base(self):return dict(owner="maintenance",reviewer="HSE",verification_ref="SIM-001",action_complete=True,worker_feedback_reviewed=True,environment_reviewed=True)
    def test_07_closure_independent(self):self.assertEqual(closure(self.base()),"RECORD_REVIEW_COMPLETE")
    def test_08_self_approval_denied(self):self.assertEqual(closure(dict(self.base(),reviewer=" MAINTENANCE ")),"OPEN")
    def test_09_evidence_required(self):self.assertEqual(closure(dict(self.base(),verification_ref=" ")),"OPEN")
    def test_10_worker_feedback_required(self):self.assertEqual(closure(dict(self.base(),worker_feedback_reviewed=False)),"OPEN")
    def test_11_environment_review_required(self):self.assertEqual(closure(dict(self.base(),environment_reviewed=False)),"OPEN")
    def test_12_full_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            r,c=run(Path(d));self.assertEqual(len(r),12);self.assertEqual(len(c),6);self.assertTrue(all(x["pass"] for x in r+c))
