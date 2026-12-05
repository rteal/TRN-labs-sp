#!/usr/bin/env python3
"""Bounded, fixed-address test traffic for the isolated SP training lab only."""
import argparse, socket, struct, time, select
p=argparse.ArgumentParser();p.add_argument('mode',choices=['fs-send','fs-recv','mvpn-send','mvpn-recv']);p.add_argument('--site',type=int,choices=[2,3],default=2);p.add_argument('--seconds',type=int,default=30);a=p.parse_args();duration=max(1,min(a.seconds,120));end=time.monotonic()+duration
G='232.1.1.10';S='192.168.11.10'
if a.mode.endswith('send'):
 s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
 if a.mode=='fs-send': s.bind(('198.51.100.20',0)); targets=[('198.51.100.10',5001),('198.51.100.10',5002)]
 else:
  s.bind((S,0));s.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_IF,socket.inet_aton(S));s.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_TTL,16);targets=[(G,5003)]
 count=0
 while time.monotonic()<end:
  for target in targets:s.sendto(f'SP training {target[1]} sequence={count}'.encode(),target)
  count+=1;time.sleep(0.2)
 print(f'Sent {count} datagrams per flow');s.close()
else:
 sockets=[];counts={}
 for port in ([5001,5002] if a.mode=='fs-recv' else [5003]):
  s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('' if port==5003 else '198.51.100.10',port))
  if port==5003:
   iface=f'192.168.{10+a.site}.10';req=socket.inet_aton(G)+socket.inet_aton(iface)+socket.inet_aton(S)
   s.setsockopt(socket.IPPROTO_IP, getattr(socket,'IP_ADD_SOURCE_MEMBERSHIP',39),req)
  sockets.append(s);counts[port]=0
 try:
  while time.monotonic()<end:
   for s in select.select(sockets,[],[],min(1,max(0,end-time.monotonic())))[0]:
    data,src=s.recvfrom(2048);port=s.getsockname()[1];counts[port]+=1
    if counts[port]==1:print(f'First packet UDP/{port} from {src}: {data!r}',flush=True)
 finally:
  for s in sockets:s.close()
  print('Received:',counts)
