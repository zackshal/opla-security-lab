"""Unit tests: full live QMP/network deletion requires dedicated disposable VM host."""
import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('v59_lab_delete',ROOT/'bin/opla-secure-lab-delete.py')
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class SecureDeleteTests(unittest.TestCase):
    def _receipt_tree(self, root, lab='lab-Test123', mode=0o600):
        registry_dir = root / 'registry'
        registry_dir.mkdir(mode=0o700)
        os.chmod(registry_dir, 0o700)
        expected = {
            'schema': 1, 'lab_id': lab, 'phase': 'ready',
            'resources': [], 'lab_dir': str(root / lab),
        }
        receipt_path = registry_dir / f'{lab}.json'
        receipt_path.write_text(json.dumps(expected), encoding='utf-8')
        os.chmod(receipt_path, mode)
        return registry_dir, receipt_path, expected

    def test_wrong_confirmation_fails_before_lock_or_host_calls(self):
        with patch.object(mod.prune,'safe_root',return_value=Path('/var/lib/opla')):
            with patch.object(mod.os,'open',side_effect=AssertionError('must not touch lock')):
                with self.assertRaisesRegex(mod.Blocked,'confirmation'):
                    mod.run('/var/lib/opla','lab-Test123','wrong')

    def test_missing_receipt_blocks_before_host_mutation(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'registry').mkdir()
            with patch.object(mod.prune,'safe_root',return_value=root):
                with patch.object(mod.lifecycle,'clean_stop',side_effect=AssertionError('no stop')):
                    with self.assertRaisesRegex(mod.Blocked,'receipt'):
                        mod.verify_pre_stop(root,'lab-Test123')

    def test_insecure_target_receipt_blocks_before_parsing_or_host_probes(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, _, expected = self._receipt_tree(root, mode=0o644)
            with patch.object(mod.prune, 'safe_root', return_value=root):
                with patch.object(mod.registry, 'receipt', return_value=expected):
                    with patch.object(mod, 'verify_tree_before_stop',
                                      side_effect=AssertionError('host path reached')):
                        with self.assertRaisesRegex(mod.Blocked, 'unsafe registry receipt'):
                            mod.verify_pre_stop(root, 'lab-Test123')

    def test_symlink_and_hardlinked_target_receipts_block(self):
        from tempfile import TemporaryDirectory
        for unsafe_kind in ('symlink', 'hardlink'):
            with self.subTest(kind=unsafe_kind), TemporaryDirectory() as tmp:
                root = Path(tmp)
                registry_dir, receipt, expected = self._receipt_tree(root)
                if unsafe_kind == 'symlink':
                    outside = root / 'outside.json'
                    outside.write_text(receipt.read_text(encoding='utf-8'), encoding='utf-8')
                    receipt.unlink()
                    receipt.symlink_to(outside)
                else:
                    os.link(receipt, root / 'extra-link.json')
                with patch.object(mod.prune, 'safe_root', return_value=root):
                    with patch.object(mod.registry, 'receipt', return_value=expected):
                        with self.assertRaisesRegex(mod.Blocked, 'unsafe registry receipt'):
                            mod.verify_pre_stop(root, 'lab-Test123')

    def test_unsafe_registry_directory_blocks(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._receipt_tree(root)
            os.chmod(root / 'registry', 0o755)
            with patch.object(mod.prune, 'safe_root', return_value=root):
                with self.assertRaisesRegex(mod.Blocked, 'registry receipt directory'):
                    mod.verify_pre_stop(root, 'lab-Test123')

    def test_insecure_sibling_receipt_blocks_before_host_probes(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_dir, _, target = self._receipt_tree(root)
            sibling_id = 'lab-Other123'
            sibling = registry_dir / f'{sibling_id}.json'
            sibling_record = {
                'schema': 1, 'lab_id': sibling_id, 'phase': 'creating',
                'resources': [], 'lab_dir': str(root / sibling_id),
            }
            sibling.write_text(json.dumps(sibling_record), encoding='utf-8')
            os.chmod(sibling, 0o644)
            with patch.object(mod.prune, 'safe_root', return_value=root):
                with patch.object(mod.registry, 'receipt',
                                  side_effect=lambda _root, lab, _phase:
                                  target if lab == 'lab-Test123' else sibling_record):
                    with patch.object(mod, 'verify_tree_before_stop',
                                      side_effect=AssertionError('host path reached')):
                        with self.assertRaisesRegex(mod.Blocked, 'unsafe sibling registry receipt'):
                            mod.verify_pre_stop(root, 'lab-Test123')

    def test_coordinator_uses_same_global_lock(self):
        source=(ROOT/'bin/opla-secure-lab-delete.py').read_text()
        self.assertIn("'.opla-prune.lock'",source)
        self.assertIn('lock_held=True',source)
        self.assertIn('lifecycle.clean_stop',source)
        creation=(ROOT/'bin/create-lab.sh').read_text()
        lifecycle=(ROOT/'bin/lab-lifecycle.py').read_text()
        launcher = (
            ROOT / 'bin' / 'opla-create-launcher.py'
        ).read_text()

        self.assertIn('ROOT = Path("/var/lib/opla")', launcher)
        self.assertIn('root / ".opla-prune.lock"', launcher)
        self.assertIn('root / "create.lock"', launcher)
        self.assertIn('locks.lifecycle_lock(', launcher)
        self.assertIn("'.opla-prune.lock'",lifecycle)

    def test_no_shell_cleanup_bypass(self):
        make=(ROOT/'Makefile').read_text()
        self.assertIn('opla-secure-lab-delete.py',make)
        self.assertIn('legacy down bypasses ownership checks',make)

if __name__=='__main__': unittest.main()
