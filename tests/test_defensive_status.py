import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("defensive_status", ROOT / "bin/opla-defensive-status.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DefensiveStatusTests(unittest.TestCase):
    def test_status_is_read_only_and_forbids_management_interface(self):
        source = (ROOT / "bin/opla-defensive-status.py").read_text()
        self.assertIn('"ens1_touched": False', source)
        self.assertIn('"attach_or_load": "NOT_PERFORMED"', source)
        self.assertNotIn("ip link set", source)
        self.assertNotIn("systemctl restart", source)

    def test_ruleset_provenance_is_recorded(self):
        source = (ROOT / "bin/opla-defensive-status.py").read_text()
        self.assertIn("ruleset_sha256", source)
        self.assertIn("source_sha256", source)
        data = (ROOT / "security/suricata/opla.rules").read_text()
        self.assertTrue(any(line.startswith("alert ") for line in data.splitlines()))


if __name__ == "__main__":
    unittest.main()
