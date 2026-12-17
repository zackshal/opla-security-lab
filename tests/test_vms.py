import contextlib
import io
import sys
import tempfile
import uuid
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

    def profile_init(self):
        profile = self.root / "config" / "vms.toml"
        profile.parent.mkdir()
        text = (Path(__file__).parents[1] / "deploy/vms.example.toml").read_text()
        text = text.replace("/path/to/debian-13-generic-amd64.qcow2", str(self.root / "debian.qcow2"))
        text = text.replace("REPLACE_WITH_IMAGE_SHA256", "a" * 64)
        text = text.replace("~/.ssh/id_ed25519.pub", str(self.public_key))
        text = text.replace("~/.ssh/id_ed25519\n", str(self.root / "id_ed25519") + "\n")
        text = text.replace('state_dir = "~/.local/share/opla-security-lab/vms"',
                            f'state_dir = "~/.local/share/opla-profile-test-{uuid.uuid4().hex}"')
        profile.write_text(text)
        marker = profile.with_name(profile.name + ".opla-owned")
        marker.write_text("opla-persistent-vms-profile-v1\n")
        profile.chmod(0o600)
        marker.chmod(0o600)
        return profile, marker

    def test_init_creates_private_config_and_ownership_marker_without_overwrite(self):
        profile = self.root / "new-config" / "vms.toml"
        marker = profile.with_name(profile.name + ".opla-owned")
        with patch.object(sys, "argv", ["vms.py", "init", "--config", str(profile)]), \
             contextlib.redirect_stdout(io.StringIO()):
            vms.main()
        self.assertEqual(profile.stat().st_mode & 0o777, 0o600)
        self.assertEqual(marker.read_text(), vms.PROFILE_MARKER + "\n")
        with patch.object(sys, "argv", ["vms.py", "init", "--config", str(profile)]), \
             contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            vms.main()
        self.assertTrue(profile.exists())
        self.assertTrue(marker.exists())

    def test_profile_cleanup_removes_only_marked_profile_after_vm_state_is_gone(self):
        profile, marker = self.profile_init()
        state_root = self.root / "state"
        runtime_root = self.root / "runtime"
        with patch.object(vms, "paths", return_value=(state_root, state_root / "lab", runtime_root)):
            vms.remove_profile(profile, "DELETE OPLA PROFILE opla-course")
        self.assertFalse(profile.exists())
        self.assertFalse(marker.exists())
        self.assertTrue(profile.parent.is_dir())

    def test_profile_cleanup_requires_exact_confirmation(self):
        profile, marker = self.profile_init()
        with patch.object(vms, "paths", return_value=(self.root / "state", self.root / "lab", self.root / "runtime")):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vms.remove_profile(profile, "DELETE OPLA PROFILE wrong")
        self.assertTrue(profile.exists())
        self.assertTrue(marker.exists())

    def test_profile_cleanup_refuses_any_persistent_vm_state(self):
        profile, marker = self.profile_init()
        state_root = self.root / "state"
        state_root.mkdir()
        (state_root / "some-lab").mkdir()
        with patch.object(vms, "paths", return_value=(state_root, state_root / "current", self.root / "runtime")):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vms.remove_profile(profile, "DELETE OPLA PROFILE opla-course")
        self.assertTrue(profile.exists())
        self.assertTrue(marker.exists())

    def test_profile_cleanup_refuses_missing_ownership_marker(self):
        profile, marker = self.profile_init()
        marker.unlink()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            vms.remove_profile(profile, "DELETE OPLA PROFILE opla-course")
        self.assertTrue(profile.exists())

    def test_profile_cleanup_refuses_hardlinked_config(self):
        profile, marker = self.profile_init()
        alias = self.root / "profile-copy.toml"
        alias.hardlink_to(profile)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            vms.remove_profile(profile, "DELETE OPLA PROFILE opla-course")
        self.assertTrue(profile.exists())
        self.assertTrue(marker.exists())
        self.assertTrue(alias.exists())

    def test_profile_cleanup_refuses_unknown_runtime_files(self):
        profile, marker = self.profile_init()
        state_root, lab_dir, runtime_root = self.root / "state", self.root / "state/lab", self.root / "runtime"
        runtime_lab = vms.runtime_path(lab_dir, runtime_root)
        runtime_lab.mkdir(parents=True)
        runtime_marker = runtime_lab / ".opla-owned"
        runtime_marker.write_text(vms.RUNTIME_MARKER + "\n")
        (runtime_lab / "foreign.pid").write_text("leave me")
        with patch.object(vms, "paths", return_value=(state_root, lab_dir, runtime_root)):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                vms.remove_profile(profile, "DELETE OPLA PROFILE opla-course")
        self.assertTrue(profile.exists())
        self.assertTrue(marker.exists())
        self.assertTrue((runtime_lab / "foreign.pid").exists())


if __name__ == "__main__":
    unittest.main()
