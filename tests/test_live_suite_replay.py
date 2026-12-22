"""Replay only: no QEMU, privilege or network."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "docs/evidence/full-20261222"


class LiveSuiteReplay(unittest.TestCase):
    def replay(self, root):
        return subprocess.run(
            [sys.executable, "deploy/three-vm/suite.py", "--verify", root],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        )

    def test_recorded_run(self):
        result = self.replay(BUNDLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("full_live PASS 11", result.stdout)

    def test_reject_incomplete_or_contradictory_evidence(self):
        for name, old, new, reason in [
            ("ips/1.log", b"Errors 0", b"Errors 1", "server errors"),
            ("ips/1.log", b'"action":"blocked"', b'"action":"allowed"', "blocked marker"),
            ("nginx/1.log", b"REJECTED", b"PASSED", "nginx limits"),
            ("limit/2.log", b"wget: download timed out", b"other", "timeout evidence"),
            ("http/3.log", b"FINISHED 3", b"unfinished", "guest shutdown"),
            ("acceptance.json", b'"full_live": "PASS"', b'"full_live": "FAIL"', "aggregate mismatch"),
        ]:
            with self.subTest(name=name, reason=reason), tempfile.TemporaryDirectory() as tmp:
                folder = shutil.copytree(BUNDLE, Path(tmp)/"run")
                path = folder / name
                original = path.read_bytes()
                self.assertIn(old, original)
                path.write_bytes(original.replace(old, new))
                result = self.replay(folder)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(reason, result.stderr)

    def test_limit_retransmission_accounting(self):
        # Exercise only the per-profile verifier. The aggregate must reject
        # any change to the original serial log hashes.
        with tempfile.TemporaryDirectory() as tmp:
            folder = shutil.copytree(BUNDLE/"limit", Path(tmp)/"limit")
            log = folder/"1.log"
            lines = log.read_text().splitlines()
            index, = [i for i, line in enumerate(lines) if line.startswith('{"phase":"after"')]
            event = json.loads(lines[index])
            for seen, passed, dropped, valid in (
                (9, 8, 1, True), (10, 8, 2, True), (8, 8, 0, False),
                (10, 8, 1, False), (10, 9, 1, False), (11, 8, 3, False),
            ):
                with self.subTest(seen=seen, passed=passed, dropped=dropped):
                    event["stats"] = [seen, passed, dropped, 0, 0, 0, 0]
                    lines[index] = json.dumps(event)
                    log.write_text("\n".join(lines)+"\n")
                    result = subprocess.run(
                        [sys.executable, "deploy/three-vm/verify.py", folder],
                        cwd=ROOT, capture_output=True, text=True, timeout=10,
                    )
                    self.assertEqual(result.returncode == 0, valid, result.stderr)
                    if not valid:
                        self.assertIn("XDP accounting", result.stderr)
