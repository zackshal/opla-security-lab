import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class PurgeOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="opla-purge-test-")
        self.root = Path(self.tmp.name) / "repo"
        script_dir = self.root / "deploy/three-vm"
        script_dir.mkdir(parents=True)
        source = Path(__file__).parents[1] / "deploy/three-vm/purge.sh"
        self.script = script_dir / "purge.sh"
        self.script.write_bytes(source.read_bytes())
        self.output = self.root / "release-artifacts"

    def tearDown(self):
        self.tmp.cleanup()

    def run_purge(self):
        return subprocess.run(
            ["bash", str(self.script)], input="DELETE OPLA OUTPUTS\n",
            text=True, capture_output=True,
        )

    def owned_run(self, name="three-test"):
        run = self.output / name
        run.mkdir(parents=True)
        (run / ".opla-owned").write_text("opla-three-vm-v1\n")
        (run / "manifest.json").write_text("{}\n")
        for index in (1, 2, 3):
            (run / f"{index}.log").write_text(f"log {index}\n")
        return run

    def test_removes_only_allowlisted_project_files(self):
        run = self.owned_run()
        obj = self.output / "xdp_ddos_protect.o"
        marker = self.output / "xdp_ddos_protect.o.opla-owned"
        obj.write_bytes(b"object")
        marker.write_text("opla-bpf-object-v1\n")
        result = self.run_purge()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(run.exists())
        self.assertFalse(obj.exists())
        self.assertFalse(marker.exists())
        self.assertFalse(self.output.exists())

    def test_unknown_run_file_blocks_all_cleanup(self):
        run = self.owned_run()
        foreign = run / "teacher-notes.txt"
        foreign.write_text("keep this file")
        result = self.run_purge()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((run / "1.log").exists())
        self.assertEqual(foreign.read_text(), "keep this file")

    def test_symlinked_expected_file_blocks_cleanup(self):
        run = self.owned_run()
        outside = self.output / "teacher-notes.txt"
        outside.write_text("keep")
        (run / "1.log").unlink()
        (run / "1.log").symlink_to(outside)
        result = self.run_purge()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(outside.exists())
        self.assertTrue(run.exists())

    def test_hardlinked_expected_file_blocks_cleanup(self):
        run = self.owned_run()
        outside = self.output / "teacher-notes.txt"
        os.link(run / "1.log", outside)
        result = self.run_purge()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(outside.read_text(), "log 1\n")
        self.assertTrue(run.exists())


if __name__ == "__main__":
    unittest.main()
