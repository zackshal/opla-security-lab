from pathlib import Path
import re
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
