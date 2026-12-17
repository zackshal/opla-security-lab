from pathlib import Path
import os
import re
import subprocess
import tempfile
import unittest


class HostDependencyTests(unittest.TestCase):
    def test_one_shot_and_persistent_vm_tools_are_declared(self):
        script = (Path(__file__).parents[1] / "deploy/three-vm/dependencies.sh").read_text()
        match = re.search(r"^packages=\(([^)]*)\)$", script, re.MULTILINE)
        self.assertIsNotNone(match)
        packages = set(match.group(1).split())
        self.assertTrue({"iproute2", "suricata", "libc-bin", "kmod", "busybox-static",
                         "clang", "libbpf-dev", "qemu-system-x86", "ansible-core",
                         "cloud-image-utils"} <= packages)

    def test_killed_install_keeps_durable_plan_receipt(self):
        root = Path(__file__).parents[1]
        with tempfile.TemporaryDirectory(prefix="opla-deps-test-") as temp:
            temp = Path(temp)
            fake_bin = temp / "bin"
            fake_bin.mkdir()
            package_state = temp / "packages"
            package_state.write_text("base-package\n")
            dpkg = fake_bin / "dpkg-query"
            dpkg.write_text("#!/bin/sh\nwhile IFS= read -r p; do printf 'installed %s\\n' \"$p\"; done < \"$PACKAGE_STATE\"\n")
            sudo = fake_bin / "sudo"
            sudo.write_text("#!/bin/sh\nexec \"$@\"\n")
            apt = fake_bin / "apt-get"
            apt.write_text(
                "#!/bin/sh\n"
                "printf '%s\\n' \"$*\" >> \"$APT_CALL_LOG\"\n"
                "if [ \"$1\" = -s ]; then printf 'Inst partial-package (1.0 repo)\\n'; exit 0; fi\n"
                "if [ \"$1\" = install ]; then printf 'partial-package\\n' >> \"$PACKAGE_STATE\"; kill -KILL \"$PPID\"; fi\n"
                "exit 0\n"
            )
            for tool in (dpkg, sudo, apt):
                tool.chmod(0o700)
            state_root = temp / "state"
            apt_calls = temp / "apt-calls"
            env = dict(os.environ, PATH=f"{fake_bin}:{os.environ['PATH']}",
                       PACKAGE_STATE=str(package_state), XDG_STATE_HOME=str(state_root),
                       APT_CALL_LOG=str(apt_calls), HOME=str(temp))
            result = subprocess.run(["bash", str(root / "deploy/three-vm/dependencies.sh"), "install"],
                                    env=env, text=True, capture_output=True)
            receipt = state_root / "opla-security-lab/installed-packages.txt"
            self.assertEqual(result.returncode, -9, result.stderr)
            self.assertEqual(receipt.read_text().splitlines(),
                             ["opla-security-lab-installed-packages-v2", "state=installing",
                              "partial-package"])
            self.assertEqual(receipt.stat().st_mode & 0o777, 0o600)
            apt_call_count = len(apt_calls.read_text().splitlines())
            removed = subprocess.run(["bash", str(root / "deploy/three-vm/dependencies.sh"), "remove"],
                                     input="PURGE OPLA DEPENDENCIES\n", env=env,
                                     text=True, capture_output=True)
            self.assertEqual(removed.returncode, 3, removed.stdout + removed.stderr)
            self.assertIn("automatic removal is unsafe", removed.stderr)
            self.assertTrue(receipt.exists())
            self.assertEqual(len(apt_calls.read_text().splitlines()), apt_call_count,
                             "remove must not invoke APT for an interrupted install")
