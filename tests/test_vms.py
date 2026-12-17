import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
        self.assertIn("sensor opla_lab_name=opla-course opla_vm_name=sensor opla_role=sensor ", inventory)
        self.assertIn("opla_hostname=opla-sensor opla_data_address=192.168.249.1/29", inventory)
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

    def test_launch_keeps_ssh_and_data_network_inside_local_lab(self):
        profile, _ = vms.load_config(self.config)
        lab_dir = self.root / "state" / profile["lab_name"]
        lab_dir.mkdir(parents=True)
        runtime_root = self.root / "runtime"
        files = vms.vm_paths(lab_dir, runtime_root, profile["vm"][0])
        commands = []

        def fake_run(args, **kwargs):
            commands.append(args)
            if args[0] == "cloud-localds":
                Path(args[2]).touch()

        with patch.object(vms, "cloud_files"), patch.object(vms, "run", side_effect=fake_run), \
             patch.object(vms, "create_disk"), patch.object(vms, "running", side_effect=(False, True)):
            vms.launch(profile, profile["vm"][0], files, self.root / "base.qcow2")

        qemu = commands[-1]
        qemu_args = " ".join(qemu)
        self.assertIn("restrict=on", qemu_args)
        self.assertIn("hostfwd=tcp:127.0.0.1:2221-:22", qemu_args)
        self.assertIn("mcast=239.255.", qemu_args)
        self.assertIn("localaddr=127.0.0.1", qemu_args)


if __name__ == "__main__":
    unittest.main()
