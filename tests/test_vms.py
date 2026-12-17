import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from deploy import vms


class VMProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="opla-vm-test-")
        self.root = Path(self.tmp.name)
        self.public_key = self.root / "id_ed25519.pub"
        self.public_key.write_text(
            "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAA test\n"
        )
        self.config = self.root / "vms.toml"
        text = (Path(__file__).parents[1] / "deploy/vms.example.toml").read_text()
        text = text.replace("/path/to/debian-13-generic-amd64.qcow2", str(self.root / "debian.qcow2"))
        text = text.replace("REPLACE_WITH_IMAGE_SHA256", "a" * 64)
        text = text.replace("~/.ssh/id_ed25519.pub", str(self.public_key))
        text = text.replace("~/.ssh/id_ed25519\n", str(self.root / "id_ed25519") + "\n")
        self.config.write_text(text)

    def tearDown(self):
        self.tmp.cleanup()

    def test_saved_profile_keeps_identity_and_generates_role_inventory(self):
        profile, digest = vms.load_config(self.config)
        saved = self.root / "saved.toml"
        vms.save_config(profile, saved)
        restored, restored_digest = vms.load_config(saved)
        self.assertEqual(digest, restored_digest)

        lab_dir = self.root / "lab"
        lab_dir.mkdir(mode=0o700)
        inventory = vms.inventory(restored, lab_dir).read_text()
        self.assertIn("[all_opla_vms]", inventory)
        self.assertIn("[opla_sensor]\nsensor", inventory)
        self.assertIn("[opla_client]\nclient-a\nclient-b", inventory)
        self.assertIn("UserKnownHostsFile=", inventory)

    def test_cloud_init_has_user_network_names_and_private_ssh(self):
        profile, _ = vms.load_config(self.config)
        files = {key: self.root / f"{key}.txt" for key in ("user", "network", "meta")}
        vms.cloud_files(profile, profile["vm"][0], files)
        user_data = files["user"].read_text()
        network = files["network"].read_text()
        self.assertIn("hostname: opla-sensor", user_data)
        self.assertIn("ssh_pwauth: false", user_data)
        self.assertIn("set-name: mgmt0", network)
        self.assertIn("set-name: lab0", network)

    def test_duplicate_ssh_port_is_rejected(self):
        self.config.write_text(self.config.read_text().replace("ssh_port = 2223", "ssh_port = 2222"))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            vms.load_config(self.config)


if __name__ == "__main__":
    unittest.main()
