import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("opla_runtime", ROOT / "bin/opla-runtime.py")
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class ExistingRuntimeRegressionTests(unittest.TestCase):
    def test_operator_targets_existing_domain_and_loopback_forwards(self):
        source = (ROOT / "bin/opla-runtime.py").read_text()
        self.assertIn('DOMAIN = "opla-runtime"', source)
        self.assertIn('127.0.0.1:18080:127.0.0.1:8080', source)
        self.assertIn('127.0.0.1:18081:127.0.0.1:8081', source)
        self.assertNotIn("lab-lifecycle.py", source)

    def test_evidence_run_has_collision_suffix_path(self):
        source = (ROOT / "bin/opla-evidence.py").read_text()
        self.assertIn("FileExistsError", source)
        self.assertIn('f"{stamp}-{suffix:03d}"', source)

    def test_dashboard_port_probe_is_bounded(self):
        result = runtime._port_open(1)
        self.assertIsInstance(result, bool)

    def test_existing_runtime_configure_does_not_require_lab_dir(self):
        source = (ROOT / "Makefile").read_text()
        self.assertIn("OPLA_RUNTIME=1 ./monitoring/manage.sh monitoring-configure", source)


if __name__ == "__main__":
    unittest.main()
