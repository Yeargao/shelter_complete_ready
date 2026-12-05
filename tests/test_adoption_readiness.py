"""Readiness tests; not model or adoption outcome acceptance."""
import sys
import unittest
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "research" / "adoption"))
from adoption_routes import router
from audit_manydogs import audit

class ReadinessTests(unittest.TestCase):
    def test_missing_and_zero_like_valid_responses(self):
        raw = b"subject_id,cbarq_train_1,cbarq_aggression_1\na,Never,No aggression\nb,Not Observed,No aggression\nc,NA,No aggression\n"
        result = audit(raw)
        self.assertEqual(result["complete_rows"], 1)
        self.assertEqual(result["missing_by_item"]["cbarq_train_1"], 2)
        self.assertFalse(result["at_least_80"])
        self.assertFalse(result["model_compatibility_verified"])
        self.assertEqual(audit(raw, ["cbarq_aggression_1"])["complete_rows"], 3)

    def test_duplicate_unknown_and_ragged(self):
        for raw in (
            b"subject_id,cbarq_train_1\na,Never\na,Always\n",
            b"subject_id,cbarq_train_1\na,0\n",
            b"subject_id,cbarq_train_1\na\n",
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                audit(raw)
        with self.assertRaises(ValueError):
            audit(b"subject_id,cbarq_train_1\na,Never\n", ["unknown"])

    def test_routes_fail_closed(self):
        app = FastAPI()
        @app.middleware("http")
        async def identity(request: Request, call_next):
            request.state.user_id = int(request.headers.get("x-test-id", "0"))
            return await call_next(request)
        app.include_router(router)
        client = TestClient(app)
        payload = {"questionnaire_version": "unverified", "answers": {"item": 3}}
        for uid in ("0", "2"):
            headers = {"x-test-id": uid}
            self.assertEqual(client.get("/api/adoption/questionnaire", headers=headers).status_code, 403)
            self.assertEqual(client.post("/api/adoption/recommendations", headers=headers, json=payload).status_code, 403)
        headers = {"x-test-id": "1"}
        self.assertEqual(client.get("/api/adoption/questionnaire", headers=headers).status_code, 503)
        self.assertEqual(client.post("/api/adoption/recommendations", headers=headers, json=payload).status_code, 503)
        for bad in (True, "3", 0, 6):
            self.assertEqual(client.post("/api/adoption/recommendations", headers=headers,
                json={"questionnaire_version": "v", "answers": {"item": bad}}).status_code, 422)

if __name__ == "__main__":
    unittest.main()
