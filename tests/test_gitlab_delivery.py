"""Offline checks for the GitLab delivery graph and retained SMTP evidence."""
import hashlib
import json
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]


class GitLabDelivery(unittest.TestCase):
    def test_package_gates(self):
        ci = yaml.safe_load((ROOT / ".gitlab-ci.yml").read_text())
        for job in ("delivery", "semester-package"):
            needs = {n["job"]: n["artifacts"] for n in ci[job]["needs"]}
            self.assertEqual(needs, {"portable": False, "configuration": False,
                                     "bpf-build": job == "delivery"})
            for name in needs:
                self.assertFalse(ci[name].get("allow_failure", False))
        deploy = ci["deploy-staging"]
        self.assertTrue({"delivery", "semester-package"} <= {n["job"] for n in deploy["needs"]})
        for job in (deploy, ci["live_acceptance"]):
            rule, fallback = job["rules"]
            self.assertEqual(rule["when"], "manual")
            self.assertIn('$CI_COMMIT_REF_PROTECTED == "true"', rule["if"])
            self.assertIn("$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH", rule["if"])
            self.assertEqual(fallback, {"when": "never"})

    def test_saved_local_delivery(self):
        path = ROOT / "release-artifacts/evidence/zabbix-action-67c6c468b249.json"
        digest, name = path.with_suffix(".json.sha256").read_text().split()
        self.assertEqual(name, path.name)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
        run = json.loads(path.read_bytes())
        for field in ("status", "event_lifecycle", "action_delivery", "cleanup"):
            self.assertEqual(run[field], "PASS")
        self.assertEqual(run["cleanup_errors"], [])
        self.assertIs(run["persistent_media_unchanged"], True)
        self.assertEqual(len(run["smtp_receipts"]), 2)
        for phase, msg in zip(("PROBLEM", "RECOVERY"), run["smtp_receipts"]):
            alert, = run["alerts"][phase]
            self.assertEqual(msg["phase"], phase)
            self.assertEqual(msg["run_id"], run["run_id"])
            self.assertEqual(msg["eventid"], run[phase.lower()+"_event"]["eventid"])
            self.assertEqual(msg["eventid"], alert["eventid"])
            self.assertEqual(alert["status"], "1")
            self.assertEqual(alert["error"], "")
            for key, value in run["notification_objects"].items():
                self.assertEqual(alert[key], value)
