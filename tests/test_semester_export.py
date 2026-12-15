import importlib.util
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("semester_export", ROOT / "bin/opla-semester-export.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SemesterExportTests(unittest.TestCase):
    def test_bad_content_preserves_previous_archive(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as work, patch.object(
                MODULE, "OUT", Path(work)/"test.tar.gz"), patch.object(
                MODULE, "collect", return_value=[ROOT/"docs/practical-work-registry.md"]), redirect_stdout(StringIO()):
            MODULE.main()
            before = MODULE.OUT.read_bytes()
            with patch.object(MODULE, "digest", return_value="0"*64):
                with self.assertRaisesRegex(ValueError, "content mismatch"):
                    MODULE.main()
            self.assertEqual(MODULE.OUT.read_bytes(), before)

    def test_required_materials_are_selected(self):
        paths = {p.relative_to(ROOT).as_posix() for p in MODULE.collect()}
        for required in (
            ".gitlab-ci.yml",
            "docs/practical-work-registry.md",
            "docs/evidence/live-observed-manifest-20261213.json",
            "docs/semester-work/README.md",
            "docs/semester-work/figures/components.svg",
            "docs/semester-work/figures/components.png",
            "docs/fos.md",
            "xdp/xdp_ddos_protect.c",
            "security/suricata/opla.rules",
        ):
            self.assertIn(required, paths)

    def test_secrets_and_heavy_images_are_excluded(self):
        paths = {p.relative_to(ROOT).as_posix().lower() for p in MODULE.collect()}
        self.assertFalse(any("notifications-runtime" in p for p in paths))
        self.assertFalse(any(p.endswith((".tar", ".tar.gz", ".deb", ".qcow2")) for p in paths))


if __name__ == "__main__":
    unittest.main()
