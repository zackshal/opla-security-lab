"""Recompute published measurements offline, without VM privileges."""
import csv, hashlib, json, re, statistics, subprocess, sys
from pathlib import Path
from datetime import datetime
root=Path(__file__).resolve().parents[3]
data=root/'docs/evidence'
def check(ok, label):
    if not ok: raise ValueError(label)
def read(n):
    return json.loads((data/f'measure-{n:02}.json').read_text())
def main():
    series=read(2)
    samples=series['samples']
    check(len(samples)==79 and series['boot_id_changed'] is True,'series')
    for phase,w in series['windows'].items():
        rows=[r for r in samples if w['start']-w['margin_before']<=r['utc']<=w['end']+w['margin_after']]
        gaps=[b['t']-a['t'] for a,b in zip(rows,rows[1:])]
        check(min(gaps)>0 and max(gaps)<1.5 and rows[0]['utc']<w['start'] and rows[-1]['utc']>w['end'],'coverage')
        bad=[i for i,r in enumerate(rows) if not r['ok']]
        check(all((r.get('status')==200)==r['ok'] for r in rows),'HTTP')
        expected=w['result']
        check(len(rows)==expected['samples'] and len(bad)==expected['missed'],'counts')
        print(phase, f'HTTP 200 = {len(rows)-len(bad)}/{len(rows)}')
        if bad:
            check(0<bad[0] and bad[-1]<len(rows)-1 and len(bad)==bad[-1]-bad[0]+1,'bracket')
            seconds=rows[bad[-1]+1]['t']-rows[bad[0]-1]['t']
            check(abs(seconds-expected['success_bracket_seconds'])<1e-6,'time')
            print(f'Интервал между успешными пробами {seconds:.3f} с')
    s=read(5)
    a,b,end=s['window']
    e=s['verified']
    check([x['phase'] for x in s['window']]==['before','after','detached'],'phases')
    check(a['id']==b['id']==s['summary']['program_id'] and s['summary']['detached'],'id')
    check(e['run']==s['summary']['run'] and e['client_replies']==2 and e['http_status']==200 and e['sid']==9001100 and e['macvtap_removed'],'receipt')
    for k in ('http','alert'):
        check(a['utc']<=datetime.fromisoformat(e['timestamps'][k]).timestamp()<=b['utc'],'timestamps')
    delta=[y-x for x,y in zip(a['stats'],b['stats'],strict=True)]
    check(delta==s['summary']['stats_delta']==[2,2,0,0,0,0,0],'counters')
    # measure-05 was captured from the committed source at e91fe08. The
    # current tree may contain later comments or implementation changes, so
    # verify the measured source from Git rather than mislabeling today's
    # working copy as the source used by the experiment.
    measured_commits={
        'xdp/xdp_ddos_protect.c':s.get('source_commit'),
        'deploy/measure/xdp-window.c':s.get('window_source_commit'),
    }
    for path,measured_commit in measured_commits.items():
        check(isinstance(measured_commit,str) and re.fullmatch(r'[0-9a-f]{40}',measured_commit) is not None,
              'source commit '+path)
        blob=subprocess.run(['git','show',f'{measured_commit}:{path}'],cwd=root,
                            check=True,capture_output=True).stdout
        check(hashlib.sha256(blob).hexdigest()==s['sha256'][Path(path).name],path)
    current=hashlib.sha256((root/'xdp/xdp_ddos_protect.c').read_bytes()).hexdigest()
    state='matches measured source' if current==s['sha256']['xdp_ddos_protect.c'] else 'differs from measured source; historical replay uses pinned commit'
    print('XDP source:',measured_commits['xdp/xdp_ddos_protect.c'][:12],state)
    print(e['run'], 'XDP', a['id'], delta,'SID',e['sid'],'HTTP',e['http_status'],'detached')
    rows=list(csv.DictReader((data/'series-1797366742.csv').open()))
    check(len(rows)==6,'pairs')
    for k in ('nginx','zabbix'):
        check(all(r[k+'_code']=='200' for r in rows),'status')
        print(k,'медиана, мс',round(statistics.median(float(r[k+'_ms']) for r in rows),4))
    sys.path.insert(0,str(root/"deploy/three-vm"))
    from verify import verify
    runs=[verify(data/"three"/key) for key in "AB"]
    check(runs==read(6) and len({u for run in runs for u in run["boots"]})==6 and runs[0]["tag"]!=runs[1]["tag"],"three VM")
    for r in runs: print(r["tag"],"3 KVM, HTTP 7/7, SID 9001100, XDP",r["delta"],"detached")
    print('Сверка сохранённых измерений PASS. Полная LIVE-приёмка BLOCKED.')
if __name__=='__main__': main()
