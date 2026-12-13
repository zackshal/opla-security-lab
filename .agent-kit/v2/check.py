import argparse, pathlib, json, subprocess, sys
p=argparse.ArgumentParser(); p.add_argument('--repo',default='.'); a=p.parse_args(); r=pathlib.Path(a.repo).resolve()
required=['AGENTS.md','.agent-kit/V2_WORKFLOW.md','.agent-kit/TASKS.md','.agent-kit/STATE.md','.agent-kit/LIVE_SCOPE.json']
missing=[x for x in required if not (r/x).is_file()]
try: scope=json.loads((r/'.agent-kit/LIVE_SCOPE.json').read_text()); print('LIVE declaration:', 'REQUIRES MANUAL VALIDATION' if scope.get('approved') is True else 'BLOCKED')
except (OSError,ValueError): missing.append('valid LIVE_SCOPE.json')
print('Missing:',missing); print('Structural check only; no runtime or project acceptance implied.')
sys.exit(1 if missing else 0)
