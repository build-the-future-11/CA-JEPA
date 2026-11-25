#!/usr/bin/env python3
"""Stop the primary worker at the branch owned by the isolated second worker."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,os,signal,time

p=argparse.ArgumentParser();p.add_argument('--pid',type=int,required=True);p.add_argument('--log',required=True);p.add_argument('--output',required=True);args=p.parse_args()
log=Path(args.log);output=Path(args.output)
while True:
    try:os.kill(args.pid,0)
    except ProcessLookupError:break
    lines=log.read_text().splitlines() if log.exists() else []
    if lines and lines[-1].startswith('START fourier_learned_ca seed='):
        seed=int(lines[-1].split('=')[-1])
        os.kill(args.pid,signal.SIGINT)
        record={'event':'planned_parallel_branch_handoff','utc':datetime.now(timezone.utc).isoformat(),
                'primary_pid':args.pid,'slot':'fourier_learned_ca/seed_'+str(seed),
                'action':'SIGINT at first uncollected learned-method START line; learned slots are owned by the isolated secondary worker.',
                'poll_interval_seconds':.2,'scientific_failure':False,
                'note':'Retain primary log and any partial artifacts. Finalize the full suite after collecting authoritative secondary receipts.'}
        output.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True);break
    time.sleep(.2)
