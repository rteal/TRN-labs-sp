#!/usr/bin/env bash
set -euo pipefail
name=${SP_LAB_NAME:-sp-routing}; stage=${1:-day1-start}; out=${2:-evidence/$stage-$(date +%Y%m%d-%H%M%S)};mkdir -p "$out"
for n in PE1 PE2 PE3 P1 P2 P3 P4 RR1; do
  cmds=("show version" "show ip interface brief" "show isis neighbors" "show ip route 10.255.0.2")
  case "$stage" in day1-complete|day2-start|day2-coexist|demo-ldp-vpn) cmds+=("show mpls ldp neighbor" "show mpls ldp bindings detail" "show mpls lfib route");; esac
  case "$stage" in day2-coexist|day2-complete|day3-*|day4-*|day5-*) cmds+=("show isis segment-routing prefix-segments" "show mpls lfib route" "show tunnel fib");; esac
  if [[ $stage == day3-* || $stage == day4-* || $stage == day5-* || $stage == demo-ldp-vpn ]]; then [[ $n == PE* || $n == RR1 ]] && cmds+=("show bgp vpn-ipv4 summary" "show bgp vpn-ipv4") ;fi
  if [[ $stage == day4-complete && $n == PE1 ]];then cmds+=("show traffic-engineering segment-routing policy");fi
  if [[ $stage == day4-complete && $n == P1 ]];then cmds+=("show isis ti-lfa path" "show isis ti-lfa tunnel");fi
  if [[ $stage == day5-* && $n == PE1 ]];then cmds+=("show bgp flow-spec ipv4 summary" "show flow-spec ipv4 summary");fi
  if [[ $stage == day5-mvpn-candidate && ($n == PE* || $n == RR1) ]];then cmds+=("show bgp mvpn-ipv4");fi
  { for cmd in "${cmds[@]}"; do echo "=== $cmd ===";docker exec "clab-$name-$n" Cli -p 15 -c "$cmd" || echo "COMMAND FAILED / unsupported";done; } > "$out/$n.txt" 2>&1
done
echo "Evidence in $out (manual acceptance required; script does not certify forwarding)."
