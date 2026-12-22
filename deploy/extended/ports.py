"""Verify the guest kernel's XDP decisions on fixed in-memory frames."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from run import BASE, HERE, prepare


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--verify', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        vm = prepare(work)
        window = work/'deploy/measure/xdp-window.c'
        anchor = 'CHECK(close(link)==0);'
        source = window.read_text()
        if source.count(anchor) != 1:
            raise ValueError('missing detach point')
        window.write_text(source.replace(anchor, anchor+'\n'+(HERE/'ports.inc').read_text()))
        runner = vm/'run.py'
        runner.write_text(runner.read_text().replace('p.wait(timeout=65)', 'p.wait(timeout=105)'))
        hashes = {str(p.relative_to(work)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in work.rglob('*') if p.is_file()}
        if args.run:
            BASE.mkdir(exist_ok=True)
            out = Path(tempfile.mkdtemp(prefix='ports-', dir=BASE))
            print(out, flush=True)
            (out/'sources.json').write_text(json.dumps(hashes, indent=2))
            suite = work/'release-artifacts/full-ports'
            suite.mkdir(parents=True)
            try:
                subprocess.run([sys.executable, runner, '--suite', suite], cwd=work, check=True)
            finally:
                if (suite/'http').exists():
                    shutil.move(suite/'http', out/'http')
        else:
            out = args.verify.resolve()
        if json.loads((out/'sources.json').read_text()) != hashes:
            raise ValueError('source mismatch')
        folder = out/'http'
        data = subprocess.check_output([sys.executable, vm/'verify.py', folder], cwd=work)
        if json.loads(data) != json.loads((folder/'verification.json').read_text()):
            raise ValueError('receipt mismatch')
        actual = [s for s in (folder/'1.log').read_text().splitlines() if s.startswith('PORT-CHECK')]
        expected = [f'PORT-CHECK {i} {26 if i==10 else 25} {port} {1 if i in (8,9) else 2}'
                    for i, port in enumerate([1,2,3,4,5,6,7,7,8,1,1,1])]
        if actual != expected + ['PORT-CHECK recovered']:
            raise ValueError('unexpected port policy decisions')
        print('PASS kernel XDP: duplicate, eighth port, blocked source, control, recovery')


if __name__ == '__main__':
    main()
