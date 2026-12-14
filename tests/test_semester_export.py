import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("semester_export", ROOT / "bin/opla-semester-export.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SemesterExportTests(unittest.TestCase):
    def test_required_materials_are_selected(self):
        paths = {p.relative_to(ROOT).as_posix() for p in MODULE.collect()}
        for required in (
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
