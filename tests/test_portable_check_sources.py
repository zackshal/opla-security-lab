import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('portable_check', ROOT / 'tests/check.py')
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class PortableCheckSourceTests(unittest.TestCase):
    def test_excludes_virtualenv_and_generated_trees(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'src').mkdir()
            (root / '.venv/lib').mkdir(parents=True)
            (root / '__pycache__').mkdir()
            (root / 'node_modules/pkg').mkdir(parents=True)
            expected = root / 'src/main.py'
            expected.write_text('value = 1\n', encoding='utf-8')
            for path in (root / '.venv/lib/dependency.py',
                         root / '__pycache__/generated.py',
                         root / 'node_modules/pkg/vendor.py'):
                path.write_text('this is not valid python !\n', encoding='utf-8')

            found = set(CHECK.project_sources(root, {'.py'}))

            self.assertEqual(found, {expected})

    def test_ignores_symlinked_source_and_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'tree'
            root.mkdir()
            outside = Path(temporary) / 'outside.py'
            outside.write_text('this is not valid python !\n', encoding='utf-8')
            (root / 'escape.py').symlink_to(outside)
            (root / 'external').symlink_to(temporary, target_is_directory=True)

            self.assertEqual(list(CHECK.project_sources(root, {'.py'})), [])


if __name__ == '__main__':
    unittest.main()
