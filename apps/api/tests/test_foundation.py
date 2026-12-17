import unittest
import httpx
from fastapi.testclient import TestClient
from axiom.config import Settings
from axiom.main import create_app

TOKEN="test-access-token-32-characters-long"

def make_app(settings):
    return create_app(settings,httpx.MockTransport(lambda _: httpx.Response(500)))
class FoundationTests(unittest.TestCase):
    def test_liveness_and_secretless_readiness(self):
        with TestClient(make_app(Settings(access_token="",supabase_url="",supabase_key=""))) as c:
            self.assertEqual(c.get("/health/live").status_code,200)
            self.assertEqual(c.get("/health/ready").status_code,503)
    def test_access(self):
        with TestClient(make_app(Settings(access_token=TOKEN))) as c:
            self.assertEqual(c.get("/health/ready").status_code,401)
            self.assertEqual(c.get("/health/ready",headers={"Authorization":"Bearer incorrect"}).status_code,401)
            resp=c.get("/health/ready",headers={"Authorization":"Bearer "+TOKEN})
            self.assertEqual(resp.status_code,200)
            self.assertNotIn(TOKEN,resp.text)
    def test_bad_configuration(self):
        with self.assertRaises(ValueError):Settings(access_token="short").validate()
        with self.assertRaises(ValueError):Settings(origins=("*",)).validate()
        with self.assertRaises(ValueError):Settings(supabase_url="https://evil.example").validate()
