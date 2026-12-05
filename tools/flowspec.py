#!/usr/bin/env python3
"""Minimal IPv4 FlowSpec iBGP teaching speaker. Fixed lab peer and exact one rule.
Not a production BGP implementation. No route reflection, authentication or arbitrary rules.
"""
import socket,struct,select,sys,time
PEER='10.0.100.1';LOCAL='10.0.100.2';ASN=65000;HOLD=90
P=lambda fmt,*a:struct.pack('!'+fmt,*a)
def msg(t,p=b''):return b'\xff'*16+P('HB',19+len(p),t)+p
def attr(f,t,b):return P('BBB',f,t,len(b))+b
def openmsg():
 cap=b'\x01\x04'+P('HBB',1,0,133); opt=b'\x02'+bytes([len(cap)])+cap
 return msg(1,P('BHH',4,ASN,HOLD)+socket.inet_aton(LOCAL)+bytes([len(opt)])+opt)
# IPv4 destination /32, IP protocol UDP, exact destination port 5001.
RULE=b'\x01\x20'+socket.inet_aton('198.51.100.10')+b'\x03\x81\x11\x05\x91'+P('H',5001)
NLRI=bytes([len(RULE)])+RULE
RATE=b'\x80\x06'+P('Hf',ASN,0.0)
def update(withdraw=False):
 if withdraw:a=attr(0x80,15,P('HB',1,133)+NLRI)
 else:a=attr(0x40,1,b'\x00')+attr(0x40,2,b'')+attr(0x40,5,P('I',100))+attr(0xc0,16,RATE)+attr(0x80,14,P('HBBB',1,133,0,0)+NLRI)
 return msg(2,P('HH',0,len(a))+a)
def main():
 s=socket.socket();s.bind((LOCAL,0));s.settimeout(10);s.connect((PEER,179));s.setblocking(True);s.settimeout(5);s.sendall(openmsg());buf=b'';est=False;opened=False;active=False;expires=0;last_tx=time.monotonic();last_rx=last_tx;hold=HOLD;start=last_tx
 print('Connecting to isolated PE1; wait for Established. Commands: publish, withdraw, quit.',flush=True)
 try:
  while True:
   now=time.monotonic()
   if now-start>1200:break
   if active and now>=expires:s.sendall(update(True));active=False;print('Automatically withdrew rule.',flush=True)
   if (hold and now-last_rx>hold) or (not est and now-start>20):raise RuntimeError('BGP handshake/hold timeout')
   if opened and hold and now-last_tx>=min(30,hold/3):s.sendall(msg(4));last_tx=now
   ready=select.select([s,sys.stdin],[],[],1)[0]
   if s in ready:
    data=s.recv(65535)
    if not data:break
    buf+=data
    while len(buf)>=19:
     if buf[:16]!=b'\xff'*16:raise RuntimeError('Invalid marker')
     length,t=struct.unpack('!HB',buf[16:19])
     if not 19<=length<=4096:raise RuntimeError('Invalid BGP length')
     if len(buf)<length:break
     body=buf[19:length];buf=buf[length:];last_rx=time.monotonic()
     if t==1:
      if len(body)<10 or body[0]!=4 or struct.unpack('!H',body[1:3])[0]!=ASN:raise RuntimeError('Unexpected peer OPEN')
      # Require negotiated MP IPv4 FlowSpec capability.
      opts=body[10:10+body[9]];caps=[]
      while len(opts)>=2:
       typ,l=opts[:2];value=opts[2:2+l];opts=opts[2+l:]
       if typ==2:
        while len(value)>=2:
         c,cl=value[:2];caps.append((c,value[2:2+cl]));value=value[2+cl:]
      if (1,P('HBB',1,0,133)) not in caps:raise RuntimeError('Peer did not advertise IPv4 FlowSpec')
      hold=min(HOLD,struct.unpack('!H',body[3:5])[0]);opened=True;s.sendall(msg(4));last_tx=time.monotonic()
     elif t==4 and opened and not est:est=True;print('Established. publish / withdraw / quit',flush=True)
     elif t==3:raise RuntimeError('Peer notification '+body.hex())
   if sys.stdin in ready:
    line=sys.stdin.readline()
    if not line or line.strip()=='quit':break
    cmd=line.strip()
    if not est:print('Not Established; no update sent.',flush=True);continue
    if cmd=='publish':s.sendall(update());active=True;expires=time.monotonic()+120;print('Sent exact UDP/5001 discard rule; verify receipt and installation on PE1.',flush=True)
    elif cmd=='withdraw':s.sendall(update(True));active=False;print('Sent withdrawal; verify removal on PE1.',flush=True)
    else:print('Allowed: publish, withdraw, quit',flush=True)
 finally:
  if active:
   try:s.sendall(update(True));time.sleep(.2)
   except OSError:pass
  s.close()
if __name__=='__main__':main()
