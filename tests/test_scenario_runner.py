"""OPLA scenario execution adapter tests."""

import importlib.util
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

try:
    import yaml
except ImportError:
    raise unittest.SkipTest("PyYAML unavailable; scenario YAML tests skipped")

ROOT = Path(__file__).resolve().parents[1]

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

engine = load_module("scenario_engine_test", ROOT / "bin/opla-scenario.py")
runner = load_module("scenario_runner_test", ROOT / "bin/opla-scenario-runner.py")


class ScenarioRunnerTests(unittest.TestCase):

    def setUp(self):
        data = yaml.safe_load(
            (ROOT / "scenarios/syn-scan-baseline.yaml").read_text()
        )
        self.plan = engine.validate(data)

    def test_execution_order(self):
        called = []

        def handler(stage):
            called.append(stage["id"])
            return {"dispatch_validated": True}

        report = runner.execute_plan(self.plan, handler)

        self.assertEqual(
            called,
            ["observe", "scan", "availability"],
        )
        self.assertEqual(report["status"], "simulation_completed")
        self.assertFalse(report["actual_execution"])

    def test_failure_stops_remaining_steps(self):
        called = []

        def handler(stage):
            called.append(stage["id"])
            if stage["id"] == "scan":
                raise RuntimeError("injected failure")
            return {}

        report = runner.execute_plan(self.plan, handler)

        self.assertEqual(called, ["observe", "scan"])
        self.assertEqual(report["status"], "simulation_failed")
        self.assertEqual(report["steps"][-1]["status"], "failed")

    def test_report_is_valid_json(self):
        report = runner.execute_plan(
            self.plan,
            runner.simulate_stage,
        )

        with tempfile.TemporaryDirectory() as temp:
            path = runner.save_report(report, Path(temp))
            saved = json.loads(path.read_text())

            self.assertEqual(saved["run_id"], report["run_id"])
            self.assertEqual(saved["mode"], "simulation")
            self.assertFalse(saved["telemetry_collected"])

    def test_unknown_action_blocked(self):
        self.plan["experiments"][0]["kind"] = "shell"

        with self.assertRaises(ValueError):
            runner.execute_plan(
                self.plan,
                runner.simulate_stage,
            )

    def test_report_directory_accepts_explicit_environment_override(self):
        with mock.patch.dict(
            runner.os.environ,
            {"OPLA_SCENARIO_REPORT_DIR": "/tmp/opla-scenario-test-reports"},
            clear=False,
        ):
            self.assertEqual(
                runner.report_directory(),
                Path("/tmp/opla-scenario-test-reports"),
            )

    def test_scenario_path_normalizes_to_trusted_identifier(self):
        path = str(ROOT / "scenarios/syn-scan-baseline.yaml")
        self.assertEqual(
            runner.scenario_identifier(path),
            "syn-scan-baseline",
        )

    def test_untrusted_scenario_path_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.scenario_identifier("/tmp/syn-scan-baseline.yaml")

    def test_symlink_loop_is_rejected_without_traceback(self):
        with tempfile.TemporaryDirectory() as temp:
            loop = Path(temp) / "loop.yaml"
            loop.symlink_to(loop.name)
            with self.assertRaises(ValueError):
                runner.scenario_identifier(str(loop))

    def test_symlinked_trusted_scenario_is_rejected(self):
        link = ROOT / "scenarios/.scenario-runner-test-link.yaml"
        try:
            link.symlink_to(ROOT / "scenarios/syn-scan-baseline.yaml")
            with self.assertRaises(ValueError):
                runner.scenario_identifier(str(link))
        finally:
            link.unlink(missing_ok=True)

    def test_symlinked_scenario_parent_is_rejected(self):
        link_dir = ROOT / "scenarios/.scenario-runner-test-dir"
        try:
            link_dir.symlink_to(ROOT / "scenarios", target_is_directory=True)
            with self.assertRaises(ValueError):
                runner.scenario_identifier(
                    str(link_dir / "syn-scan-baseline.yaml")
                )
        finally:
            link_dir.unlink(missing_ok=True)

    def test_symlinked_report_directory_is_rejected(self):
        report = runner.execute_plan(self.plan, runner.simulate_stage)
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "target"
            target.mkdir()
            link = Path(temp) / "reports"
            link.symlink_to(target, target_is_directory=True)
            with self.assertRaises(ValueError):
                runner.save_report(report, link)
            self.assertEqual(list(target.iterdir()), [])

    def test_report_directory_fd_closes_when_permission_setup_fails(self):
        report = runner.execute_plan(self.plan, runner.simulate_stage)
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(
            runner.os, "fchmod", side_effect=OSError("injected fchmod failure")
        ):
            with self.assertRaises(OSError):
                runner.save_report(report, Path(temp))


if __name__ == "__main__":
    unittest.main()
