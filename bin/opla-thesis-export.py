#!/usr/bin/env python3
"""Create the reproducible thesis-material archive without secrets."""
import hashlib, json, os, tarfile, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'release-artifacts/opla-thesis-materials.tar.gz'
def main():
    paths=[]
    for base in (
        'docs/thesis',
        'docs/LAB_ASSIGNMENT.md',
        'docs/fos.md',
        'docs/methodology.md',
        'docs/requirements-traceability.md',
        'docs/teacher-guide.md',
        'docs/report-template.md',
        'docs/software.md',
        'docs/versions.md',
        'reports',
        'monitoring/dashboard-opla-security-lab.json',
        'docs/DEMONSTRATION_REPORT.md',
        'docs/MODULE_ACCEPTANCE_MATRIX.md',
        'docs/LIVE_ACCEPTANCE_REPORT.md',
    ):
        p=ROOT/base
        if p.is_dir(): paths += [x for x in p.rglob('*') if x.is_file()]
        elif p.is_file(): paths.append(p)
    paths += [p for p in (ROOT/'release-artifacts/evidence/runs').glob('*/*') if p.is_file()]
    paths += [p for pattern in ('zabbix-event-lifecycle-acceptance-20261214.*', 'zabbix-notifications-acceptance.json', 'defensive-status.json') for p in (ROOT/'release-artifacts/evidence').glob(pattern) if p.is_file()]
    for suffix in ('json','json.sha256','csv'):
        paths.append(ROOT/'release-artifacts/evidence'/('zabbix-action-67c6c468b249.'+suffix))
    paths.extend([ROOT/'tools/synthetic-smtp-receiver.py', ROOT/'bin/opla-zabbix-notifications-acceptance.py'])
    paths=[p for p in paths if not p.is_symlink() and not any(x in str(p) for x in ('/.config/','/.env','credentials','notifications-runtime.json'))]
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with tarfile.open(OUT,'w:gz') as t:
        for p in sorted(set(paths)): t.add(p,arcname=p.relative_to(ROOT))
    digest=hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(json.dumps({'archive':str(OUT.relative_to(ROOT)),'files':len(paths),'sha256':digest,'secrets_excluded':True},ensure_ascii=False))
if __name__=='__main__': main()
