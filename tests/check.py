#!/usr/bin/env python3
"""Portable checks without QEMU, Docker, root or a live BPF subsystem."""
from pathlib import Path
import ast
import os
import shutil
import subprocess
import sys
import tempfile
R=Path(__file__).resolve().parents[1]

EXCLUDED_DIRS = {'.git', '.venv', '.venv-docs', '__pycache__', 'node_modules',
                 '.pytest_cache', 'release-artifacts', 'reports'}


def project_sources(root=R, suffixes=None):
    """Yield regular project source files, pruning generated/vendor trees."""
    root = Path(root).resolve()
    suffixes = {'.sh', '.py'} if suffixes is None else set(suffixes)
    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        directories[:] = [name for name in directories
                          if name not in EXCLUDED_DIRS
                          and not (current_path / name).is_symlink()]
        directories.sort()
        files.sort()
        for name in files:
            path = current_path / name
            if path.suffix in suffixes and not path.is_symlink() and path.is_file():
                yield path


def main():
    for path in project_sources(suffixes={'.sh'}):
        subprocess.run(['bash', '-n', str(path)], check=True)
    for path in project_sources(suffixes={'.py'}):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests',
                    '-p', 'test_*.py', '-v'], cwd=R, check=True)
    if not shutil.which('cc'):
        sys.exit('Нужен C-компилятор для теста пакетов')
    with tempfile.TemporaryDirectory(prefix='.opla-check-', dir=R) as tmp:
        target = str(Path(tmp) / 'packets')
        subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-Wno-unknown-pragmas',
                        '-Itests/stubs', 'tests/packet_harness.c', '-o', target],
                       cwd=R, check=True)
        subprocess.run([target], check=True)
    try:
        import yaml
    except ImportError:
        print('SKIP: YAML parser unavailable; YAML files were not syntax-validated')
    else:
        paths = (list((R / 'cloud-init').glob('*.yaml'))
                 + [R / 'monitoring/compose.yaml']
                 + list((R / 'ansible').rglob('*.yml')))
        for path in paths:
            yaml.safe_load(path.read_text(encoding='utf-8'))
        print(f'PASS: YAML syntax ({len(paths)} files)')
    print('PASS: shell syntax, Python syntax, unit tests, packet behavior')
    print('NOT RUN: clang -target bpf, kernel verifier, KVM, live Zabbix API and dashboard')


if __name__ == '__main__':
    main()
