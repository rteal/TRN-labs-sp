#!/usr/bin/env python3
"""Generate deterministic *synthetic* protocol examples, never real network captures."""
from pathlib import Path
import struct,socket,sys
from flowspec import msg,attr,update,openmsg,NLRI
P=lambda f,*a:struct.pack('!'+f,*a); ip=socket.inet_aton
OUT=Path(__file__).resolve().parents[1]/'captures';OUT.mkdir(exist_ok=True)
def csum(b):
 if len(b)%2:b+=b'\0'
 s=sum(struct.unpack('!%dH'%(len(b)//2),b));s=(s&65535)+(s>>16);s=(s&65535)+(s>>16);return ~s&65535
def ipv4(src,dst,proto,data,ttl=64):
 h=P('BBHHHBBH4s4s',0x45,0,20+len(data),1,0,ttl,proto,0,ip(src),ip(dst));h=h[:10]+P('H',csum(h))+h[12:];return h+data
def udp(src,dst,sp,dp,data):
 h=P('HHHH',sp,dp,8+len(data),0);return ipv4(src,dst,17,h+data)
def eth(data,typ=0x0800,dest=b'\x02\x00\x00\x00\x00\x02',source=b'\x02\x00\x00\x00\x00\x01'):
 return dest+source+P('H',typ)+data
def tcp(src,dst,sp,dp,data,seq=1,ack=1,flags=0x18):
 h=P('HHIIBBHHH',sp,dp,seq,ack,0x50,flags,65535,0,0);ck=csum(ip(src)+ip(dst)+P('BBH',0,6,len(h)+len(data))+h+data);return eth(ipv4(src,dst,6,h[:16]+P('H',ck)+h[18:]+data))
def pcap(name,frames):
 with (OUT/name).open('wb') as f:
  f.write(struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1))
  for i,fr in enumerate(frames): f.write(struct.pack('<IIII',1760000000+i,0,len(fr),len(fr))+fr)
def mpls(labels,payload,ttl=64):return eth(b''.join(P('I',(v<<12)|((i==len(labels)-1)<<8)|ttl) for i,v in enumerate(labels))+payload,0x8847)
def tlv(t,b):return P('BB',t,len(b))+b
def rd(v):return P('HHI',0,65000,v)
def rt(v):return P('BBHI',0,2,65000,v)
def label(v):return ((v<<4)|1).to_bytes(3,'big')
def bgp_update(safi,nh,nlri,extra=b''):
 attrs=attr(0x40,1,b'\0')+attr(0x40,2,b'')+attr(0x40,5,P('I',100))+extra+attr(0x80,14,P('HBB',1,safi,len(nh))+nh+b'\0'+nlri)
 return msg(2,P('HH',0,len(attrs))+attrs)
def bgp_open(addr,safi):
 cap=b'\x01\x04'+P('HBB',1,0,safi);opt=b'\x02'+bytes([len(cap)])+cap;return msg(1,P('BHH',4,65000,90)+ip(addr)+bytes([len(opt)])+opt)
def bgp_stream(src,dst,safi,updates):
 sp=40000;dp=179;ss=100;ds=200
 frames=[tcp(src,dst,sp,dp,b'',ss,0,2),tcp(dst,src,dp,sp,b'',ds,ss+1,0x12),tcp(src,dst,sp,dp,b'',ss+1,ds+1,0x10)];ss+=1;ds+=1
 for side,payload in [(0,bgp_open(src,safi)),(1,bgp_open(dst,safi)),(0,msg(4)),(1,msg(4))]+[(0,u) for u in updates]:
  if side==0:frames.append(tcp(src,dst,sp,dp,payload,ss,ds));ss+=len(payload)
  else:frames.append(tcp(dst,src,dp,sp,payload,ds,ss));ds+=len(payload)
 return frames
# MPLS LDP illustrative hop-by-hop data, and LDP hello/label mapping control plane.
payload=udp('192.168.1.1','192.168.2.1',4000,5000,b'teaching sample')
pcap('01_mpls_ldp_forwarding.pcap',[mpls([16001],payload,64),mpls([24001],payload,63),eth(payload)])
def ldp_pdu(router,typ,mid,tlvs):
 m=P('HHI',typ,4+len(tlvs),mid)+tlvs;body=ip(router)+P('H',0)+m;return P('HH',1,len(body))+body
def ldp_tlv(t,b):return P('HH',t,len(b))+b
hello=ldp_pdu('10.255.0.11',0x0100,1,ldp_tlv(0x0400,P('HH',15,0))+ldp_tlv(0x0401,ip('10.255.0.11')))
# Prefix FEC type 2, AFI IPv4, /32
mapping=ldp_pdu('10.255.0.11',0x0400,2,ldp_tlv(0x0100,b'\x02'+P('HB',1,32)+ip('10.255.0.2'))+ldp_tlv(0x0200,P('I',16001)))
pcap('01_ldp_signaling.pcap',[eth(udp('10.0.0.1','224.0.0.2',646,646,hello),dest=bytes.fromhex('01005e000002')),tcp('10.255.0.11','10.255.0.1',646,40001,mapping)])
# IS-IS L2 LSP with Router Capability and Prefix SID TLVs. Fletcher checksum over LSP ID onward.
srgb=b'\x80'+(8000).to_bytes(3,'big')+tlv(1,(16000).to_bytes(3,'big'))
cap=tlv(242,ip('10.255.0.2')+b'\x00'+tlv(2,srgb)+tlv(19,b'\x00'))
ps=tlv(3,b'\x00\x00'+P('I',2));reach=tlv(135,P('IB',0,0x60)+ip('10.255.0.2')+bytes([len(ps)])+ps)
fixed=bytes.fromhex('831b010014010000');lsp=bytearray(fixed+P('HH',27+len(cap+reach),1199)+bytes.fromhex('0000000000020000')+P('IHB',1,0,3)+cap+reach)
# ISO Fletcher checksum at bytes 24-25, calculated over bytes 12 onward.
part=lsp[12:];idx=12;c0=c1=0
for x in part:c0=(c0+x)%255;c1=(c1+c0)%255
x=((len(part)-idx-1)*c0-c1)%255;y=(-c0-x)%255;lsp[24]=x or 255;lsp[25]=y or 255
llc=b'\xfe\xfe\x03'+lsp;isis=bytes.fromhex('0180c2000015020000000001')+P('H',len(llc))+llc
pcap('02_isis_sr_lsp.pcap',[isis]);pcap('02_sr_forwarding.pcap',[mpls([16002],payload),mpls([16002],payload,63),eth(payload)])
# VPNv4 NLRI: label + RD + /32 prefix. MP_REACH next hop 8-byte zero RD + IPv4.
nlri=bytes([24+64+32])+label(30002)+rd(201)+ip('192.168.2.1')
u=bgp_update(128,b'\0'*8+ip('10.255.0.2'),nlri,attr(0xc0,16,rt(10)))
pcap('03_vpnv4_update.pcap',bgp_stream('10.255.0.2','10.255.0.21',128,[u]));pcap('03_vpn_label_stack.pcap',[mpls([16002,30002],payload),mpls([16002,30002],payload,63),mpls([30002],payload,62)])
# Stack illustrations before/after segment consumption. Node SID PHP may remove top before waypoint.
pcap('04_srte_stack.pcap',[mpls([16013,16014,16002,30002],payload),mpls([16014,16002,30002],payload,63),mpls([16002,30002],payload,62),mpls([30002],payload,61)])
pcap('04_tilfa_repair_stack.pcap',[mpls([16013,16014,16002,30002],payload),mpls([16014,16002,30002],payload,63),mpls([16002,30002],payload,62)])
pcap('05a_flowspec_update_withdraw.pcap',bgp_stream('10.0.100.2','10.0.100.1',133,[update(),update(True)]))
pcap('05a_udp_match_control.pcap',[eth(udp('198.51.100.20','198.51.100.10',40000,p,b'training probe')) for p in (5001,5002)])
# Type 1 I-PMSI A-D route with ingress replication tunnel attribute (type 6); example alternate transport, not RSVP config.
# Type 7 join has upstream RD/source AS/source/group. Include route target example only; no claim of actual import.
body=rd(101)+ip('10.255.0.1');nlri=bytes([1,len(body)])+body
pmsi=b'\x00\x06'+(30010<<4).to_bytes(3,'big')+ip('10.255.0.1')
u1=bgp_update(5,ip('10.255.0.1'),nlri,attr(0xc0,16,rt(10))+attr(0xc0,22,pmsi))
body=rd(101)+P('I',65101)+b'\x20'+ip('192.168.11.10')+b'\x20'+ip('232.1.1.10');nlri=bytes([7,len(body)])+body
# C-multicast join uses an upstream PE-specific import route target (illustrative).
u7=bgp_update(5,ip('10.255.0.2'),nlri,attr(0xc0,16,b'\x01\x02'+ip('10.255.0.1')+P('H',101)))
pcap('05b_mvpn_type1.pcap',bgp_stream('10.255.0.1','10.255.0.21',5,[u1]));pcap('05b_mvpn_type7.pcap',bgp_stream('10.255.0.2','10.255.0.21',5,[u7]))
pcap('05b_multicast_data.pcap',[eth(udp('192.168.11.10','232.1.1.10',4000,5003,b'ssm teaching payload'),dest=bytes.fromhex('01005e01010a'))])
print('Generated',len(list(OUT.glob('*.pcap'))),'synthetic captures')
