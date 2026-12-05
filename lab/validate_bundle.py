#!/usr/bin/env python3
"""Static artifact validation only. Requires PyYAML. Does not run EOS or decode PCAP protocols."""
from pathlib import Path
import csv,ipaddress,re,struct,ast,sys,subprocess
import yaml
R=Path(__file__).resolve().parents[1];L=R/'lab';C=R/'captures';count=0;frames=0
rows=list(csv.DictReader((L/'interfaces.csv').open()))
expected={frozenset((f"{r['node_a']}:eth{r['port_a']}",f"{r['node_b']}:eth{r['port_b']}")) for r in rows}
assert len(expected)==len(rows)==23
for row in rows:
 a,b=[ipaddress.ip_interface(row[k]) for k in ('ip_a','ip_b')];assert a.network==b.network and a.ip!=b.ip,(row,a,b)
for path in sorted(L.glob('*.clab.yml')):
 t=yaml.safe_load(path.read_text());nodes=t['topology']['nodes'];links=t['topology']['links'];assert len(nodes)==20 and len(links)==23
 assert {frozenset(x['endpoints']) for x in links}==expected,path
 endpoints=[e for l in links for e in l['endpoints']];assert len(set(endpoints))==len(endpoints)
 for e in endpoints:assert e.split(':')[0] in nodes and re.fullmatch(r'eth[1-9][0-9]*',e.split(':')[1])
 for n,v in nodes.items():
  if v['kind']=='arista_ceos':
   cfg=(L/v['startup-config']);assert cfg.is_file() and cfg.read_text().startswith('hostname '+n+'\n');count+=1
  else:assert (L/v['binds'][0].split(':')[0]).is_dir()
 # Core interface addressing must remain exact in all stages.
 for row in rows:
  if row['role']!='core':continue
  for suffix in ('a','b'):
   n=row['node_'+suffix];cfg=(L/nodes[n]['startup-config']).read_text();assert f"interface Ethernet{row['port_'+suffix]}\n   no switchport\n   ip address {row['ip_'+suffix]}\n" in cfg
 print(f'PASS {path.name}: 20 nodes, 23 unique links, 14 configs')
for f in (R/'tools').glob('*.py'):ast.parse(f.read_text())
for f in L.glob('*.sh'):subprocess.run(['bash','-n',str(f)],check=True)
sys.path.insert(0,str(R/'tools'));import flowspec
for m in (flowspec.openmsg(),flowspec.update(),flowspec.update(True)):
 assert m[:16]==b'\xff'*16 and struct.unpack('!H',m[16:18])[0]==len(m)
assert flowspec.NLRI[0]==len(flowspec.NLRI)-1 and flowspec.NLRI.hex()=='0d0120c633640a03811105911389'
for f in sorted(C.glob('*.pcap')):
 b=f.read_bytes();assert len(b)>24;magic,maj,minor,tz,sig,snap,link=struct.unpack('<IHHIIII',b[:24]);assert (magic,maj,minor,link)==(0xa1b2c3d4,2,4,1)
 i=24;n=0
 while i<len(b):
  assert i+16<=len(b);ts,us,inc,orig=struct.unpack('<IIII',b[i:i+16]);i+=16;assert 14<=inc<=snap and orig==inc and i+inc<=len(b);i+=inc;n+=1
 assert i==len(b);frames+=n;print(f'PASS {f.name}: {n} frame(s), valid PCAP records')
print(f'PASS {count} referenced EOS configurations; Python AST and shell syntax; FlowSpec message framing and fixed NLRI; {frames} PCAP records.')
print('NOT TESTED: Containerlab deploy, EOS CLI parsing and feature support, controller interoperability, forwarding, and Wireshark dissection.')
