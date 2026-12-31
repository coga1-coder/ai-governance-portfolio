"""Unit and integration tests. Run from project root: python -m unittest discover -s tests -v."""
import copy, json, math, tempfile, unittest, shutil, contextlib, io
from pathlib import Path
from lab import *

class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model,cls.stats,cls.sets=fit()
        cls.gate=Gate(cls.model)

    def test_01_all_policy_scenarios(self):
        for name,event,expected in fixtures():
            with self.subTest(name=name):self.assertEqual(self.gate.evaluate(event)["reason"],expected)
    def test_02_fixture_ids_unique(self):self.assertEqual(len({s[0] for s in fixtures()}),len(fixtures()))
    def test_03_no_policy_bypass_by_model(self):
        m=copy.deepcopy(self.model);m["bias"]=-100;g=Gate(m)
        e=base_event();e["operation"]="CHANGE_CONFIGURATION"
        self.assertEqual(g.evaluate(e)["reason"],"OPERATION_DENIED")
    def test_04_fail_closed_missing_model(self): self.assertEqual(Gate({}).evaluate(base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_05_fail_closed_nan_weight(self):
        m=copy.deepcopy(self.model);m["weights"][0]=float("nan")
        self.assertEqual(Gate(m).evaluate(base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_06_fail_closed_zero_scale(self):
        m=copy.deepcopy(self.model);m["scales"][0]=0
        self.assertEqual(Gate(m).evaluate(base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_07_fail_closed_threshold(self):
        m=copy.deepcopy(self.model);m["threshold"]=0
        self.assertEqual(Gate(m).evaluate(base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_08_fail_closed_feature_mismatch(self):
        m=copy.deepcopy(self.model);m["features"]=list(reversed(FEATURES))
        self.assertEqual(Gate(m).evaluate(base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_09_out_of_range_large_integer(self):
        e=base_event();e["telemetry"]["event_rate"]=10**500
        self.assertEqual(self.gate.evaluate(e)["reason"],"TELEMETRY_RANGE_DENIED")
    def test_10_none_event(self):self.assertEqual(self.gate.evaluate(None)["reason"],"SCHEMA_DENIED")
    def test_11_all_non_read_requests_blocked(self):
        for op in ("WRITE","EXECUTE","DELETE","CONTROL","EXPORT","read_telemetry",""):
            e=base_event();e["operation"]=op
            self.assertEqual(self.gate.evaluate(e)["decision"],"BLOCK_ESCALATE")
    def test_12_separation_of_safety_zone(self):
        e=base_event();e["asset"]="SAFE-01"
        self.assertEqual(self.gate.evaluate(e)["reason"],"ASSET_OUT_OF_SCOPE")
    def test_13_dataset_independent_seeds(self):
        ids=[r["record"] for rows in self.sets.values() for r in rows]
        self.assertEqual(len(ids),16800);self.assertEqual(len(ids),len(set(ids)))
    def test_14_label_counts(self):
        self.assertEqual([sum(r["label"] for r in self.sets[k]) for k in ("reference_normal","reference_shift","train","train_shift","validation","validation_shift","holdout","shift")],[0,0,600,600,600,600,1200,1200])
    def test_15_reproducible_training(self):
        m,stats,_=fit();self.assertEqual(m,self.model);self.assertEqual(stats,self.stats)
    def test_16_metric_identity(self):
        for group in ("validation","validation_shift","holdout","shift"):
            v=self.stats[group];self.assertEqual(sum(v[k] for k in ("tp","fp","tn","fn")),v["n"])
            self.assertAlmostEqual(v["recall"],v["tp"]/(v["tp"]+v["fn"]))
            self.assertAlmostEqual(v["fpr"],v["fp"]/(v["fp"]+v["tn"]))
    def test_17_model_no_label_feature(self):self.assertNotIn("label",self.model["features"]);self.assertNotIn("scenario",self.model["features"])
    def test_18_validation_threshold(self):self.assertLessEqual(self.stats["validation"]["fpr"],.2)
    def test_19_shift_compensated(self):
        self.assertLessEqual(self.stats["shift"]["fpr"],.20);self.assertGreaterEqual(self.stats["shift"]["recall"],.80)
        self.assertGreater(self.stats["shift_unadjusted"]["fpr"],self.stats["shift"]["fpr"])
    def log_setup(self):
        log=[]
        for id,event,_ in fixtures():
            d=self.gate.evaluate(event)
            append_log(log,d,event.get("identity"),event.get("asset"),self.gate.policy["identities"],self.gate.assets,id)
        return log
    def test_20_log_chain_valid(self):
        log=self.log_setup();self.assertTrue(verify_chain(log,len(log),log[-1]["hash"]))
    def test_21_log_tamper_detected(self):
        log=self.log_setup();log[2]["reason"]="MODIFIED";self.assertFalse(verify_chain(log))
    def test_22_log_truncation_detected_with_anchor(self):
        log=self.log_setup();self.assertFalse(verify_chain(log[:-1],len(log),log[-1]["hash"]))
    def test_23_log_reorder_detected(self):
        log=self.log_setup();log[0],log[1]=log[1],log[0];self.assertFalse(verify_chain(log))
    def test_24_log_excludes_sensitive_input(self):
        log=self.log_setup();self.assertNotIn("SYNTHETIC_PRIVATE_MARKER",json.dumps(log));self.assertNotIn("synthetic private text",json.dumps(log))
        self.assertNotIn("telemetry",log[0])
    def test_25_unknown_identity_not_echoed(self):
        log=[];e=base_event();e["identity"]="SYNTHETIC_SECRET_USER";d=self.gate.evaluate(e)
        append_log(log,d,e["identity"],e["asset"],self.gate.policy["identities"],self.gate.assets,"test_fixture")
        self.assertEqual(log[0]["identity"],"UNRECOGNIZED");self.assertNotIn(e["identity"],json.dumps(log))
    def test_26_evidence_integrity_roundtrip(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            f=Path(d);run(f);self.assertTrue(verify(f));self.assertEqual(get(f/"metrics.json")["acceptance"]["status"],"HOLD")
    def test_27_evidence_modified_or_missing(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            f=Path(d);run(f);(f/"model.json").write_text("{}");self.assertFalse(verify(f));(f/"metrics.json").unlink();self.assertFalse(verify(f))
    def test_28_incomplete_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(verify_manifest(Path(d),{}))
    def test_29_manifest_restore_check(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            f=Path(d);run(f);r=get(f/"recovery_check.json")
            self.assertTrue(r["restore_integrity_pass"]);self.assertTrue(r["tamper_detected"])
    def test_30_anomaly_is_review_not_actuation(self):
        e=fixtures()[-1][1];self.assertEqual(self.gate.evaluate(e)["decision"],"REVIEW")
        self.assertNotIn("action",self.gate.evaluate(e))
    def test_31_denied_requests_have_no_model_score(self):
        for name,e,expect in fixtures():
            d=self.gate.evaluate(e)
            if d["decision"]=="BLOCK_ESCALATE":self.assertIsNone(d["score"],name)

if __name__=="__main__":unittest.main()
