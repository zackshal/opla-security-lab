# Advisory hook only: no shell execution, writes, network or blocking.
import json,sys
try: event=json.load(sys.stdin)
except (ValueError,OSError): event={}
print(json.dumps({'systemMessage':'Agent Kit: follow V2_WORKFLOW.md; verify task ledger, scope and evidence before declaring completion.'}))
