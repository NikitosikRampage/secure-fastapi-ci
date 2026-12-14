import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app import app


class HealthTests(unittest.TestCase):
    def test_health(self):
        response = TestClient(app).get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_unknown_route(self):
        self.assertEqual(TestClient(app).get("/missing").status_code, 404)


class GateTests(unittest.TestCase):
    def run_gate(self, data):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trivy.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run(
                [sys.executable, "ci/gate.py", str(path)], capture_output=True, text=True
            )

    def test_clean_report_allows_publication(self):
        result = self.run_gate({"SchemaVersion": 2, "Results": [{"Target": "fixture"}]})
        self.assertEqual(result.returncode, 0)
        self.assertIn("PASS", result.stdout)

    def test_critical_finding_blocks_publication(self):
        result = self.run_gate({
            "SchemaVersion": 2,
            "Results": [{"Vulnerabilities": [
                {"VulnerabilityID": "DEMO-CRITICAL", "Severity": "CRITICAL"}
            ]}],
        })
        self.assertEqual(result.returncode, 1)
        self.assertIn("DEMO-CRITICAL", result.stdout)

    def test_invalid_report_blocks_publication(self):
        self.assertEqual(self.run_gate({"SchemaVersion": 2, "Results": []}).returncode, 2)
