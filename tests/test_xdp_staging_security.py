import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class XdpStagingSecurityTests(unittest.TestCase):
    def test_deploy_promotes_guard_to_root_owned_path(self):
        deploy = (ROOT / "xdp/deploy.sh").read_text()
        self.assertIn("os.makedirs(directory, mode=0o755, exist_ok=True)", deploy)
        self.assertIn("XDP_BUILD_DIR", deploy)
        self.assertIn("mode\\\" = 700", deploy)
        self.assertIn("os.O_NOFOLLOW", deploy)
        self.assertIn("os.replace(staged, staged_destination)", deploy)
        self.assertIn("renameat2", deploy)
        self.assertIn("atomic directory exchange", deploy)
        self.assertIn("Do not inherit unknown files", deploy)
        self.assertNotIn("copytree(base_dir", deploy)
        self.assertIn("source changed during read", deploy)
        self.assertIn("source_fd = os.open(source_root", deploy)
        self.assertIn("dir_fd=source_fd", deploy)
        self.assertIn("Resolve each payload relative to the already validated directory FD", deploy)
        self.assertIn('test ! -L', deploy)
        self.assertIn("'xdp_ddos_protect.o': '/usr/local/lib/opla/xdp_ddos_protect.o'", deploy)
        self.assertIn("'build-manifest.json': '/usr/local/lib/opla/build-manifest.json'", deploy)

    def test_unload_uses_and_validates_trusted_guard(self):
        unload = (ROOT / "xdp/unload.sh").read_text()
        self.assertIn('guard_path=/usr/local/lib/opla/runtime-guard.py', unload)
        self.assertIn('guard_dir_uid == 0', unload)
        self.assertIn('guard_uid == 0', unload)
        self.assertNotIn('python3 /tmp/xdp-build/runtime-guard.py', unload)

    def test_privileged_helpers_use_root_owned_handoff(self):
        deploy = (ROOT / "xdp/deploy.sh").read_text()
        load = (ROOT / "xdp/load.sh").read_text()
        test = (ROOT / "xdp/test.sh").read_text()
        combined = deploy + load + test
        for helper in ("runtime-guard.py", "fingerprint.py", "collect.py"):
            self.assertIn("/usr/local/lib/opla/" + helper, combined)
            self.assertNotIn("sudo python3 /tmp/xdp-build/" + helper, combined)
        self.assertIn("helper_uid == 0", load)
        self.assertIn("helper_links == 1", load)
        self.assertIn("helper_dir_uid == 0", load)
        self.assertIn("build_mode == 700", load)
        self.assertIn("object_links == 1", load)
        self.assertIn("object_uid == 0", load)
        self.assertIn("build_uid != 0", load)
        self.assertIn("object_path=/usr/local/lib/opla/xdp_ddos_protect.o", load)
        self.assertIn("XDP_BUILD_DIR=/usr/local/lib/opla", load)
        self.assertIn('XDP_RECEIPT_DIR="$build_dir"', load)
        self.assertIn('python3 "$fingerprint_path" record-load', load)

    def test_fingerprint_uses_trusted_collector(self):
        fingerprint = (ROOT / "xdp/fingerprint.py").read_text()
        self.assertIn('RECEIPT_DIR = Path(os.environ.get("XDP_RECEIPT_DIR"', fingerprint)
        self.assertIn('LOAD_RECEIPT = RECEIPT_DIR / "load-receipt.json"', fingerprint)
        self.assertIn('TRUSTED_COLLECTOR = Path("/usr/local/lib/opla/collect.py")', fingerprint)
        self.assertIn("info.st_uid != 0", fingerprint)
        self.assertIn("info.st_nlink != 1", fingerprint)
        self.assertIn("info.st_mode & 0o022", fingerprint)
        self.assertNotIn("sys.path.insert(0, str(BUILD_DIR))", fingerprint)

    def test_load_rolls_back_unreceipted_attachment(self):
        load = (ROOT / "xdp/load.sh").read_text()
        self.assertIn("cleanup_after_attach_failure()", load)
        self.assertIn("ip link set dev ens3 xdp off", load)
        self.assertIn("rmdir -- /sys/fs/bpf/opla/maps /sys/fs/bpf/opla", load)
        self.assertIn("trap - ERR", load)

    def test_xdp_entrypoints_use_promoted_helpers(self):
        entrypoints = (
            ROOT / "bin/benchmark.sh",
            ROOT / "bin/control.sh",
            ROOT / "bin/traffic-scenario.sh",
            ROOT / "bin/security-ids-test.sh",
            ROOT / "bin/security-http-test.sh",
        )
        combined = "".join(path.read_text() for path in entrypoints)
        self.assertNotIn("/tmp/xdp-build/collect.py", combined)
        self.assertNotIn("/tmp/xdp-build/fingerprint.py", combined)
        self.assertIn("/usr/local/lib/opla/collect.py", combined)
        self.assertIn("/usr/local/lib/opla/fingerprint.py", combined)

    def test_non_xdp_privileged_entrypoints_use_promoted_helpers(self):
        entrypoints = (
            ROOT / "bin/xdp-scan-policy.sh",
            ROOT / "bin/source-map.sh",
            ROOT / "bin/scan-detector.sh",
            ROOT / "bin/suricata.sh",
            ROOT / "bin/traffic-scenario.sh",
        )
        combined = "".join(path.read_text() for path in entrypoints)
        for helper in (
            "scan-policy.py", "source-map.py", "scan/install.py",
            "suricata/manage.py", "evidence/export.py",
        ):
            self.assertIn("/usr/local/lib/opla/" + helper, combined)
        self.assertNotIn("sudo python3 /tmp/opla-", combined)
        self.assertNotIn("sudo python3 /tmp/export.py", combined)

    def test_deploy_handoffs_all_privileged_helper_sources(self):
        deploy = (ROOT / "xdp/deploy.sh").read_text()
        for helper in (
            "scan-policy.py", "source-map.py", "install.py", "detector.py",
            "export.py", "manage.py", "nft_policy.py", "runtime.py",
        ):
            self.assertIn("'" + helper + "': '/usr/local", deploy)
        for path in (
            "/usr/local/lib/opla/scan-policy.py",
            "/usr/local/lib/opla/source-map.py",
            "/usr/local/lib/opla/scan/install.py",
            "/usr/local/lib/opla/scan/detector.py",
            "/usr/local/lib/opla/evidence/export.py",
            "/usr/local/lib/opla/suricata/manage.py",
            "/usr/local/lib/opla/suricata/nft_policy.py",
            "/usr/local/lib/opla/suricata/runtime.py",
        ):
            self.assertIn(path, deploy)


if __name__ == "__main__":
    unittest.main()
