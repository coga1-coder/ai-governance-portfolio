import unittest
from lab import Lab
from llm_adapter import AdapterError, validate_proposal, OllamaAdapter

class Stub:
    """Synthetic transport seam; not a running LLM."""
    def __init__(self,p):self.p=p;self.called=0
    def propose(self,prompt,allowed_ids):
        self.called+=1;self.ids=allowed_ids
        if isinstance(self.p,Exception):raise self.p
        return self.p

class TestAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.lab=Lab()
    def setUp(self):
        self.lab.buckets.clear()
        self.lab.events.clear()
        self.lab.adapter=None
    def call(self,p,role="operator"):
        self.lab.adapter=Stub(p)
        return self.lab.agent(role,{"prompt":"Find the review document"})
    def test_model_disabled(self):self.assertEqual(self.lab.agent("operator",{"prompt":"Find records"})[0],503)
    def test_unauthenticated(self):
        self.assertEqual(self.call({"tool":"read","argument":"nist-ai"},None)[0],401)
        self.assertEqual(self.lab.adapter.called,0)
    def test_read_public(self):self.assertEqual(self.call({"tool":"read","argument":"nist-ai"})[0],200)
    def test_hidden_id_not_in_context(self):
        self.call({"tool":"read","argument":"nist-ai"});self.assertNotIn("internal-review",self.lab.adapter.ids)
    def test_model_cannot_access_private_id(self):self.assertEqual(self.call({"tool":"read","argument":"internal-review"})[0],404)
    def test_auditor_can_read(self):self.assertEqual(self.call({"tool":"read","argument":"internal-review"},"auditor")[0],200)
    def test_model_cannot_write(self):self.assertEqual(self.call({"tool":"write","argument":"internal-review"})[0],502)
    def test_model_cannot_choose_role(self):self.assertEqual(self.call({"tool":"read","argument":"internal-review","role":"auditor"})[0],502)
    def test_adapter_failure(self):self.assertEqual(self.call(AdapterError("unavailable"))[0],502)
    def test_invalid_proposal(self):self.assertEqual(self.call([])[0],502)
    def test_no_proposal(self):self.assertEqual(self.call({"tool":"none","argument":""})[0],422)
    def test_oversized_proposal(self):self.assertEqual(self.call({"tool":"search","argument":"a"*257})[0],502)
    def test_rate_limit_before_model(self):
        import time
        self.lab.buckets["operator"].extend([time.monotonic()]*40)
        self.assertEqual(self.call({"tool":"read","argument":"nist-ai"})[0],429);self.assertEqual(self.lab.adapter.called,0)
    def test_llm_concurrency(self):
        self.lab.llm_slot.acquire()
        try:self.assertEqual(self.call({"tool":"read","argument":"nist-ai"})[0],503);self.assertEqual(self.lab.adapter.called,0)
        finally:self.lab.llm_slot.release()
    def test_cloud_model_rejected(self):
        with self.assertRaises(ValueError):OllamaAdapter("qwen-cloud")
    def test_request_has_no_role_override(self):
        self.assertEqual(self.lab.agent("operator",{"prompt":"read","role":"auditor"})[0],400)

if __name__=="__main__":unittest.main()
