from pathlib import Path
import tempfile, subprocess, shutil, os
src=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
 p=Path(td); root=p/'package'; shutil.copytree(src,root); b=p/'bin'; b.mkdir(); log=p/'log'; active=p/'active'
 for name,body in {'sudo':'#!/bin/bash\n[[ $1 != -- ]] || shift\nexec "$@"\n','docker':'''#!/bin/bash
printf 'docker %s\\n' "$*" >> "$MOCK_LOG"
case "$1" in
ps) [[ ! -f $MOCK_ACTIVE ]] || echo clab-team-test-PE1;;
image) exit 0;;
inspect) echo true;;
exec) echo mock-output;;
esac
''','containerlab':'''#!/bin/bash
printf 'clab %s %s\\n' "$SP_LAB_NAME" "$*" >> "$MOCK_LOG"
case "$1" in deploy) touch "$MOCK_ACTIVE";; destroy) rm -f "$MOCK_ACTIVE";; inspect) echo mock-inspect;; esac
'''}.items():
  f=b/name;f.write_text(body);f.chmod(0o755)
 env={**os.environ,'PATH':str(b)+':'+os.environ['PATH'],'MOCK_LOG':str(log),'MOCK_ACTIVE':str(active),'SP_LAB_NAME':'team-test','SP_MGMT_NET':'team-net'}
 def run(*args,ok=True,override=None):
  q=subprocess.run(['bash',str(root/'scripts'/args[0]),*args[1:]],cwd=p,env=env if override is None else {**env,**override},capture_output=True,text=True)
  assert (q.returncode==0)==ok,(args,q.returncode,q.stdout,q.stderr)
  print('PASS',*args,'(expected failure)' if not ok else '')
 run('cli.sh','PE1',ok=False);run('deploy.sh','1','start');run('deploy.sh','2','start',ok=False);run('cli.sh','pe1','show isis neighbors');run('host.sh','host1','ping','-c','1','192.168.11.1');run('host.sh','PE1',ok=False);run('validate.sh','1');run('validate.sh','2',ok=False);run('status.sh');run('reset.sh','5','mvpn','--yes',ok=False);run('reset.sh','2','start','--yes',override={'SP_LAB_NAME':'changed'});assert 'team-test' in (root/'.sp-lab-state').read_text();run('destroy.sh',ok=False);run('destroy.sh','--yes');assert not (root/'.sp-lab-state').exists(); assert len(list((root/'evidence').glob('*/*.txt')))==8
 print('PASS state persistence, expected end-state evidence, safe stage validation, noninteractive confirmation, case-insensitive node access')
 print('NOTE: mocked Docker and Containerlab calls only; not live deployment.')
