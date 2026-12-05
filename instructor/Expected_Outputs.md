# Instructor reference | expected output fields
**Illustrative, normalized records — not copied EOS console output and not measured results.** Use these rows to grade actual `show` output on the chosen image. Formatting and allocated labels vary. Capture actual command output using `lab/verify.sh` after deployment.

## Day 1 — IS-IS and LDP
`show isis neighbors` on PE1 (expected relationships):
```
System   Interface   Level   State
P1       Et1         L2      UP
P3       Et2         L2      UP
```
`show ip route 10.255.0.2` normalized: `10.255.0.2/32 | IS-IS L2 | next-hop 10.0.0.1 | Et1 | cost 30`. Lower path cost 60. `show mpls ldp neighbor`: peer LDP IDs `10.255.0.11:0`, `10.255.0.13:0`, operational. `show mpls ldp bindings detail`: FEC `10.255.0.2/32`, local binding and remote binding from next-hop P1. `show mpls lfib route`: selected P1 next hop for incoming label at PE1 if installed. Example capture values are 16001 → 24001 → unlabeled; these are not predicted LDP allocations. On P2, implicit null from PE2 normally results in pop. After disabling PE1 Et1 LDP, IS-IS remains UP; LDP discovery on Et1 absent, session behavior depends on connectivity. After restore, discovery returns.

## Day 2 — SR
```
SRGB on all provider nodes: base 16000, size 8000
Originator    Loopback             Index   Common-block SID
PE1           10.255.0.1/32        1       16001
PE2           10.255.0.2/32        2       16002
PE3           10.255.0.3/32        3       16003
P1            10.255.0.11/32       11      16011
P2            10.255.0.12/32       12      16012
P3            10.255.0.13/32       13      16013
P4            10.255.0.14/32       14      16014
RR1           10.255.0.21/32       21      16021
```
After SR-only: expected no operational LDP sessions. PE2 remote Prefix SID index 2, SR transport resolves via Et1 from PE1. For an actual incoming 16002 at P1, expect swap/forward toward P2 (same numeric label with common SRGB); at P2 expect PHP under default behavior. If LDP withdrawal removes transport, restore LDP and investigate.

## Day 3 — VPNv4
`show bgp vpn-ipv4 summary` on RR1: PE1/2/3 Established, VPNv4 routes from each. `show bgp vpn-ipv4 192.168.2.1/32 detail`, normalized fields:
```
RD          Prefix           Next hop       RT          VPN label
65000:201   192.168.2.1/32    10.255.0.2     65000:10    <allocated A>
65000:202   192.168.2.1/32    10.255.0.2     65000:20    <allocated B>
```
`show ip route vrf A 192.168.2.1`: route imported from A RT; `show ip route vrf B 192.168.2.1`: B RT. Both route lookups are independent. A test capture example: `[16002, 30002]` where `30002` is illustrative, then `[30002]` after PHP. Wrong import RT at PE1 A: remote route absent in A, present in B; correct RT restoration restores A. On CE-A1 and CE-B1, successful remote-loopback pings are expected only if service forwarding works.

## Day 4 — policy and repair
`show traffic-engineering segment-routing policy`, expected logical fields on PE1:
```
Endpoint        Color  BSID     Preference  Segment list
10.255.0.2      100    1000100  100         16013 16014 16002
Candidate valid/active only if all required labels and BSID resolve.
```
`show bgp vpn-ipv4 ... detail`: A route from PE2 has color 100; B does not. Policy may exist without being used. Verify actual `show tunnel fib ...` and link traffic. Expected A path PE1–P3–P4–PE2; B path PE1–P1–P2–PE2 before failure. For P1 Et2 link protection, `show isis ti-lfa path` and `show isis ti-lfa tunnel` should show an eligible repair for destination PE2 if implemented. P1 is PLR. No exact backup label or loss threshold is asserted. Restore Et2 and check adjacency and traffic.

## Day 5A — mitigation
FlowSpec peer 10.0.100.2 (AS 65000) Established. Rule normalized: `dst 198.51.100.10/32; protocol 17; dst-port 5001; traffic-rate 0`. `show bgp flow-spec ipv4` proves rule learned; `show flow-spec ipv4 summary` and hardware/counter evidence establish whether programmed. Example classroom worksheet (not measurements):

| State | UDP/5001 received | UDP/5002 received | Interpretation |
|---|---:|---:|---|
| Baseline | 75 | 75 | Both paths working |
| Received, programmed | 0 | 75 | Narrow enforcement if traffic was actually sent |
| Received, not programmed | 75 | 75 | Control-plane only |
| Withdrawn | 75 | 75 | Recovery |

Expected counts depend on receiver start time and sender duration. If neither flow arrives, investigate path and sender before publishing. On withdraw, BGP NLRI absent and programming removed. Do not leave the filter active.

## Day 5B — MVPN
Live command syntax depends on the selected supported EOS release. Use `show bgp mvpn-ipv4 ?`, `show ip mroute ?`, `show ip pim ?`, plus the approved tunnel state command. Expected fields: customer VRF A source RPF 192.168.11.10 via CE-A1 PE; receiver IGMPv3 membership for (192.168.11.10,232.1.1.10), PIM joins, Type 1 I-PMSI discovery, Type 7 source-tree join (when applicable), PMSI tunnel attribute with supported type and allocated label. RSVP candidate should show appropriate P2MP tunnel state; offline Type 1 capture demonstrates ingress replication, not RSVP. If both hosts join and forwarding works, both receive UDP/5003. Stopping one receiver must not stop other; pruning may lag. If MVPN unavailable, grade field identification and a proposed verification chain, not claimed forwarding.
