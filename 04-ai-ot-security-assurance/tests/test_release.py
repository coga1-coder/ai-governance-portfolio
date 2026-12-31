"""V1.1 targeted regression tests. No production interfaces."""
import copy, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import lab

class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model,cls.stats,cls.rows=lab.fit()
        cls.policy=lab.get(lab.ROOT/"policy.json")
        cls.inventory=lab.get(lab.ROOT/"inventory.json")

    def deny(self,**kw):
        self.assertEqual(lab.Gate(self.model,**kw).evaluate(lab.base_event()),
                         {"decision":"BLOCK_ESCALATE","reason":"CONFIG_UNAVAILABLE","score":None})
    def test_config_missing_field(self):
        for k in self.policy:
            p=copy.deepcopy(self.policy);del p[k];self.deny(policy=p)
    def test_config_invalid_type(self):
        for obj in ({},[],True,"bad",1):self.deny(policy=obj)
    def test_policy_widened(self):
        p=copy.deepcopy(self.policy);p["allowed_operations"].append("WRITE");self.deny(policy=p)
    def test_policy_widened_routes(self):
        p=copy.deepcopy(self.policy);p["allowed_routes"].append(["OT_DMZ","SAFETY"]);self.deny(policy=p)
    def test_policy_widened_roles(self):
        p=copy.deepcopy(self.policy);p["allowed_roles"].append("viewer");self.deny(policy=p)
    def test_config_duplicate_key(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"config.json";f.write_text('{"version":"1.0","version":"1.1"}')
            with self.assertRaises(ValueError):lab.strict_config(f)
    def test_config_file_unreadable(self):
        with patch("lab.strict_config",side_effect=OSError("missing")):self.deny()
    def test_config_invalid_json(self):
        with patch("lab.strict_config",side_effect=ValueError("bad json")):self.deny()
    def test_inventory_scope_tampering(self):
        i=copy.deepcopy(self.inventory);i["assets"][3]["monitorable"]=True;self.deny(inventory=i)
    def test_inventory_corrupt(self):
        for i in ({},[],True,"bad"):self.deny(inventory=i)
    def test_inventory_duplicate(self):
        i=copy.deepcopy(self.inventory);i["assets"].append(i["assets"][0]);self.deny(inventory=i)
    def test_config_copied(self):
        p=copy.deepcopy(self.policy);i=copy.deepcopy(self.inventory);g=lab.Gate(self.model,policy=p,inventory=i)
        p.clear();i.clear();g.policy.clear();g.assets.clear()
        self.assertEqual(g.evaluate(lab.base_event())["decision"],"MONITOR")
    def test_shift_reference_matches(self):
        ref=lab.make_data(600,5911,0,True)
        self.assertEqual(lab.assess_reference(ref,self.model,"commissioned_shift"),"REFERENCE_MATCH")
        self.assertIn(lab.Gate(self.model,profile="commissioned_shift",reference=ref,approved=True).evaluate(lab.base_event())["decision"],("MONITOR","REVIEW"))
    def test_shift_approval_required(self):
        ref=lab.make_data(600,5912,0,True)
        for kwargs in ({},{"reference":ref},{"reference":ref,"approved":1},{"approved":True}):
            self.assertEqual(lab.Gate(self.model,profile="commissioned_shift",**kwargs).evaluate(lab.base_event())["reason"],"PROFILE_UNAVAILABLE")
    def test_wrong_profile_denies(self):
        ref=lab.make_data(600,5913,0)
        self.assertEqual(lab.Gate(self.model,profile="commissioned_shift",reference=ref,approved=True).evaluate(lab.base_event())["reason"],"PROFILE_UNAVAILABLE")
    def test_unrecognized_profile(self):
        for name in ("unknown",[],{},None):
            self.assertEqual(lab.Gate(self.model,profile=name).evaluate(lab.base_event())["reason"],"PROFILE_UNAVAILABLE")
    def test_unknown_reference(self):
        ref=lab.make_data(600,5914,0,True)
        for r in ref:r["event_rate"]=250.
        self.assertEqual(lab.assess_reference(ref,self.model,"commissioned_shift"),"UNSUPPORTED_DRIFT")
        self.assertEqual(lab.Gate(self.model,profile="commissioned_shift",reference=ref,approved=True).evaluate(lab.base_event())["reason"],"PROFILE_UNAVAILABLE")
    def test_reference_bad_data(self):
        for r in ([],[{}]*200,[lab.base_event()]*200,None,False):
            self.assertNotEqual(lab.assess_reference(r,self.model,"commissioned_shift"),"REFERENCE_MATCH")
    def test_event_cannot_select_profile(self):
        e=lab.base_event();e["profile"]="commissioned_shift"
        self.assertEqual(lab.Gate(self.model).evaluate(e)["reason"],"SCHEMA_DENIED")
    def test_model_profile_schema(self):
        m=copy.deepcopy(self.model);m["profiles"]["commissioned_shift"]["offset"][0]+=1
        self.assertEqual(lab.Gate(m).evaluate(lab.base_event())["reason"],"MODEL_UNAVAILABLE")
    def test_shift_remains_read_only(self):
        g=lab.Gate(self.model,profile="commissioned_shift",reference=lab.make_data(600,5915,0,True),approved=True)
        e=lab.base_event();e["operation"]="WRITE"
        self.assertEqual(g.evaluate(e)["reason"],"OPERATION_DENIED")
    def test_new_gate_both_sets(self):
        for name in ("holdout","shift"):
            self.assertGreaterEqual(self.stats[name]["recall"],.80)
            self.assertLessEqual(self.stats[name]["fpr"],.20)
    def test_shift_correction_compared_same_set(self):
        self.assertLess(self.stats["shift"]["fpr"],self.stats["shift_unadjusted"]["fpr"])
