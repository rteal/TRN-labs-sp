# Student lab guide — deployment addendum
Use this with the original 15-page Student Lab Guide. From the assigned workspace root use `bash scripts/deploy.sh N start`, `bash scripts/cli.sh PE1`, `bash scripts/host.sh HOST1` and `bash scripts/validate.sh N`. For a dedicated existing lab use `bash scripts/reset.sh N start`. Never destroy shared lab instances. See `Student-Guide.md`.

## Days 1–4
- Day 1: `day1-start`. Configure LDP on all eight provider nodes (including RR1). Verify neighbor counts: PE1/PE2/PE3 2 each, P1 4, P2 4, P3 3, P4 4, RR1 1. On a dedicated instructor environment, `demo-ldp-vpn` has LDP + VPNs for a labeled-flow demonstration: on CE-A1 use `ping 192.168.2.1 source 192.168.1.1`. Otherwise use `01_mpls_ldp_forwarding.pcap`. Plain provider-loopback ping is not MPLS proof.
- Day 2: `day2-start`. All eight provider nodes must advertise SID indices (RR1 21); verify before disabling LDP. Keep working LDP until the SR transport is resolved. Use `day2-coexist` for instructor comparison and `day2-complete` to restore a clean SR-only state.
- Day 3: `day3-start`. PE1 and PE2 have access interfaces shut, RR1/PE3 configured. Enable VRF, IP routing and `no shutdown` on each PE access interface; add `no bgp default ipv4-unicast` in provider BGP processes before activating VPN families. CE host subnets are pre-advertised for Day 5. Two VPNs have intentional overlap. Test each tenant independently. Verify RD, RT, route label and next hop and restore RT after the fault. Full working reference: `day3-complete`.
- Day 4: `day4-start`. Reserve or verify PE1 SRLB contains BSID 1000100 (example `mpls label range srlb 965536 65536` after checking label pools). Do not change a used range. PE1 color-100 path has stack 16013,16014,16002. Apply color at PE2 only to customer A's remote loopback; if steering isn't automatic on this release, validate VPN tunnel resolution settings with instructor. P1 Et2 TI-LFA test uses uncolored B flow, not colored A. Always restore P1 Et2. Use capture worksheet if no live label forwarding. Two equal-cost alternate routes may be possible after failure; do not assume one exact repair stack.

## Day 5A — FlowSpec exact workflow
Use `day5-start`; verify PE1 Et5/6/7 addressing, global route and peer. Instructor pretests feature and authorizes enforcement on Et6 only. Start controller in its own terminal (leave running):
```bash
bash scripts/host.sh CTRL1 python /tools/flowspec.py
```
Wait for `Established`. First do baseline. Open two terminals, start receiver first, then source:
```bash
bash scripts/host.sh FS-DST python /tools/traffic.py fs-recv --seconds 20
bash scripts/host.sh FS-SRC python /tools/traffic.py fs-send --seconds 15
```
Record counts for UDP/5001 and 5002. At controller terminal type `publish`. On PE1, `show bgp flow-spec ipv4` and `show flow-spec ipv4 summary`; check rule programmed and interface scope. Repeat receiver/source. If enforcement is unavailable, mark control-plane-only; do not claim a drop based on the BGP update. Type `withdraw`; verify absent and repeat baseline. `quit` terminates the dedicated speaker. If controller exits unexpectedly, verify BGP rule removal and restore interface enforcement as directed. Do not change the hard-coded test target. Capture on FS-DST eth1 to prove receipt; counters can lag.

## Day 5B — multicast workflow
Proceed only if instructor validated candidate RSVP-P2MP checkpoint on supported platform. For two receivers, start in separate terminals before source:
```bash
bash scripts/host.sh HOST2 python /tools/traffic.py mvpn-recv --site 2 --seconds 60
bash scripts/host.sh HOST3 python /tools/traffic.py mvpn-recv --site 3 --seconds 60
bash scripts/host.sh HOST1 python /tools/traffic.py mvpn-send --seconds 45
```
Tool uses IGMPv3 source-specific membership on 232.1.1.10 from 192.168.11.10, UDP/5003. Stop one receiver with Ctrl-C or use shorter duration. Verify other receiver continues; leave/prune can be delayed. On CE and PE verify unicast RPF, PIM neighbor, IGMP membership (CE receiver-facing), multicast route and egress interface. Inspect BGP MVPN and actual provider tunnel. If unsupported, complete the offline PCAP exercise from `captures/README.md`. Do not confuse Type 1 route receipt with traffic replication. Record mode and return all changes to approved state.
