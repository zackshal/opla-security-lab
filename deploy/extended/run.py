"""Build a disposable overlay without changing the historical v2 source set."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'release-artifacts'


def prepare(work):
    vm = work / 'deploy/three-vm'
    shutil.copytree(ROOT / 'deploy/three-vm', vm, ignore=shutil.ignore_patterns(
        '__pycache__', 'purge.sh', 'dependencies.sh'))
    for name in ('deploy/measure/xdp-window.c', 'xdp/xdp_ddos_protect.c',
                 'security/nginx/opla-l7.conf', 'security/suricata/ips.rules',
                 'security/suricata/opla.rules'):
        (work/name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/name, work/name)
    (vm/'layers.py').rename(vm/'baseline.py')
    shutil.copyfile(HERE/'layers.py', vm/'layers.py')
    # A static handler discards the body. Buffer it before a local-only upstream.
    conf = vm/'nginx.conf'
    config = conf.read_text().replace('stderr notice;', 'stderr info;')
    config = config.replace('root /www;', '''root /www;
        location = /body {
            proxy_request_buffering on;
            proxy_pass http://192.168.249.1:8080/index.html;
        }''')
    conf.write_text(config)
    service = vm/'nginx-service'
    service.write_text(service.read_text().replace('nginx -v',
        'dd if=/dev/zero of=/www/large bs=1048576 count=16\nnginx -v'))
    for profile in ('inline', 'nginx'):
        client = vm/(profile+'-client')
        before, after = client.read_text().split('ok after')
        client.write_text(before + (HERE/profile).read_text() + '\nok after' + after)
    return vm


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--verify', type=Path)
    args = parser.parse_args()
    if args.run:
        BASE.mkdir(exist_ok=True)
        out = Path(tempfile.mkdtemp(prefix='extended-', dir=BASE))
    else:
        out = args.verify.resolve()
    print(out, flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        vm = prepare(work)
        hashes = {str(p.relative_to(work)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(work.rglob('*')) if p.is_file()}
        if args.run:
            (out/'sources.json').write_text(json.dumps(hashes, indent=2))
            artifacts = work/'release-artifacts'
            artifacts.mkdir()
            (artifacts/'debs').symlink_to(BASE/'debs')
            folder = artifacts/'full-extended'
            folder.mkdir()
        elif json.loads((out/'sources.json').read_text()) != hashes:
            raise ValueError('changed sources')
        failures = []
        boots, tags = set(), set()
        for profile, options in [('ips', ['--layer','ips']), ('nginx', ['--layer','nginx']),
                                 ('limit', ['--http-limit'])]:
            if args.run:
                try:
                    result = subprocess.run([sys.executable, vm/'run.py', '--suite', folder,
                                             *options], cwd=work)
                finally:
                    if (folder/profile).exists():
                        shutil.move(folder/profile, out/profile)
                if result.returncode:
                    failures.append(profile)
                    continue
            data = subprocess.check_output([sys.executable, vm/'verify.py', out/profile], cwd=work)
            record = json.loads(data)
            if record != json.loads((out/profile/'verification.json').read_text()):
                raise ValueError('receipt mismatch')
            if record['tag'] in tags or boots.intersection(record['boots']):
                raise ValueError('reused profile or boot')
            tags.add(record['tag'])
            boots.update(record['boots'])
            print(profile, 'PASS', flush=True)
        if failures:
            raise SystemExit('Failed: ' + ', '.join(failures))


if __name__ == '__main__':
    main()
