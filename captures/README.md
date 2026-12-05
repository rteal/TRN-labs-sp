# Wireshark packet-analysis lab
All 13 files are **synthetic**, generated from RFC encodings with artificial Ethernet/IP/TCP headers. They illustrate isolated protocol fields and selected forwarding observations; they are not complete protocol exchanges, not live network traces, and are not intended for replay. Packet timestamps are arbitrary. TCP control streams are abbreviated and may generate analysis warnings; BGP state is simulated. Wireshark/TShark is unavailable in the creation environment; verify decoding before class. If Wireshark does not dissect BGP or LDP, use Analyze > Decode As for TCP/179 or TCP/646 respectively. Do not assume label allocations, exact timing, or the validity of a synthetic route import from these files.

| File | Display filter | Student task | Instructor expected interpretation |
|---|---|---|---|
| 01_mpls_ldp_forwarding.pcap | `mpls` (clear for last frame) | Trace top label, S bit, TTL | 16001 → 24001 → IP; labels locally significant; PHP |
| 01_ldp_signaling.pcap | `ldp` | Find Hello and Mapping | UDP/646 hello transport address 10.255.0.11; TCP/646 mapping FEC 10.255.0.2/32 label 16001 |
| 02_isis_sr_lsp.pcap | `isis` | Expand Router Capability and Extended IP Reachability | SRGB 16000 size 8000; IPv4 /32 Prefix SID index 2, algorithm 0 |
| 02_sr_forwarding.pcap | `mpls` | Compare to Day 1 | Same 16002 label with common SRGB, then PHP |
| 03_vpnv4_update.pcap | `bgp` | Inspect MP_REACH_NLRI and RT | AFI 1 SAFI 128, RD 65000:201, 192.168.2.1/32, service label 30002, RT 65000:10, next hop PE2 |
| 03_vpn_label_stack.pcap | `mpls` | Inspect label order & S bit | Top 16002, inner 30002, after PHP only 30002; illustrative service label |
| 04_srte_stack.pcap | `mpls` | Write segment list from first frame | 16013,16014,16002,30002; top is next segment; service label retained |
| 04_tilfa_repair_stack.pcap | `mpls` | Identify added repair segments | Example local repair to P3/P4 toward PE2; compare unchanged VPN label; not evidence of computed protection or real timing |
| 05a_flowspec_update_withdraw.pcap | `bgp` | Find MP_REACH / MP_UNREACH | AFI 1 SAFI 133; destination /32, UDP=17, destination port=5001, zero traffic-rate; withdrawal uses same NLRI |
| 05a_udp_match_control.pcap | `udp.dstport == 5001 || udp.dstport == 5002` | Classify packets | Only UDP/5001 matches; both shown before enforcement, not after |
| 05b_mvpn_type1.pcap | `bgp` | Decode Type 1, RD, RT, PMSI | RD 65000:101, PE1 originator, RT 65000:10, PMSI tunnel type 6 (ingress replication), illustrative label 30010; contrast with RSVP candidate |
| 05b_mvpn_type7.pcap | `bgp` | Decode source-tree join | Upstream RD 65000:101; source AS 65101; C-S 192.168.11.10 / C-G 232.1.1.10; upstream PE-specific RT example |
| 05b_multicast_data.pcap | `ip.dst == 232.1.1.10` | Identify source/group/port | (192.168.11.10,232.1.1.10), UDP/5003, destination multicast MAC 01:00:5e:01:01:0a |

## Live capture examples (instructor-approved host only)
```bash
# capture labelled data on PE1 upper core link
PID=$(docker inspect -f '{{.State.Pid}}' clab-sp-routing-PE1)
sudo nsenter -t "$PID" -n tcpdump -ni eth1 -w /tmp/pe1-live.pcap
# capture control traffic between PE1 and CTRL1
sudo nsenter -t "$PID" -n tcpdump -ni eth5 'tcp port 179' -w /tmp/flowspec-live.pcap
# Linux host traffic
bash scripts/host.sh FS-DST tcpdump -ni eth1 'udp port 5001 or udp port 5002'
```
Capture on two adjacent links or two receivers and record interface plus checkpoint. Stop capture when done. Never infer live timing from synthetic packet timestamps. Reproduce offline examples with `python tools/generate_captures.py` from the bundle (Python standard library only).
