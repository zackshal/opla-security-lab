"""Offline regression checks for the recorded extended run."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
RECORD = HERE.parents[1] / 'docs/evidence/extended-20261223'


def snapshot(path):
    return {f.relative_to(path): hashlib.sha256(f.read_bytes()).digest()
            for f in path.rglob('*') if f.is_file()}


def replay(path):
    return subprocess.run([sys.executable, HERE/'run.py', '--verify', path],
                          capture_output=True, timeout=20)


class ExtendedReplay(unittest.TestCase):
    def test_independent_repeat(self):
        repeat = RECORD.with_name('extended-repeat-20261223')
        result = replay(repeat)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((RECORD/'sources.json').read_bytes(), (repeat/'sources.json').read_bytes())
        boots, tags = set(), set()
        for root in (RECORD, repeat):
            for profile in ('ips', 'nginx', 'limit'):
                data = json.loads((root/profile/'verification.json').read_text())
                boots.update(data['boots'])
                tags.add(data['tag'])
        self.assertEqual(len(boots), 18)
        self.assertEqual(len(tags), 6)

    def test_repeat_without_mutation(self):
        before = snapshot(RECORD)
        first = replay(RECORD)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = replay(RECORD)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(snapshot(RECORD), before)

    def test_reject_altered_logs(self):
        for profile, marker in [('ips', b'9001201'), ('ips', b'9001202'),
                                ('nginx', b'"status":408'), ('limit', b'FINISHED 1')]:
            with self.subTest(marker=marker), tempfile.TemporaryDirectory() as tmp:
                root = shutil.copytree(RECORD, Path(tmp)/'copy')
                log = root/profile/'1.log'
                data = log.read_bytes()
                self.assertIn(marker, data)
                log.write_bytes(data.replace(marker, b'0'))
                self.assertNotEqual(replay(root).returncode, 0)


if __name__ == '__main__':
    unittest.main()
