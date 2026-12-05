#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 1 && $1 =~ ^[1-5]$ ]] || fail 'Usage: bash scripts/validate.sh <day>'
read_state
# Validate the expected end-of-exercise protocol state, not the initial checkpoint.
DAY=$1
case "$DAY:$STAGE" in "$DAY":day"$DAY"-*|1:demo-ldp-vpn) ;; *) fail "Active checkpoint $STAGE does not match day $DAY";; esac
TARGET=day$DAY-complete
[[ $STAGE != day5-mvpn-candidate ]] || TARGET=$STAGE
OUT="$ROOT/evidence/$TARGET-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -p "$OUT"
# Evidence is owned by the student; only individual docker commands escalate.
errors=0
for n in PE1 PE2 PE3 P1 P2 P3 P4 RR1; do
  cmds=('show version' 'show ip interface brief' 'show isis neighbors' 'show ip route 10.255.0.2')
  if [[ $DAY == 1 ]]; then cmds+=('show mpls ldp neighbor' 'show mpls ldp bindings detail' 'show mpls lfib route'); fi
  if (( DAY >= 2 )); then cmds+=('show isis segment-routing prefix-segments' 'show mpls lfib route' 'show tunnel fib'); fi
  if (( DAY >= 3 )) && [[ $n == PE* || $n == RR1 ]]; then cmds+=('show bgp vpn-ipv4 summary' 'show bgp vpn-ipv4'); fi
  if [[ $DAY == 4 && $n == PE1 ]]; then cmds+=('show traffic-engineering segment-routing policy'); fi
  if [[ $DAY == 4 && $n == P1 ]]; then cmds+=('show isis ti-lfa path' 'show isis ti-lfa tunnel'); fi
  if [[ $DAY == 5 && $n == PE1 ]]; then cmds+=('show bgp flow-spec ipv4 summary' 'show flow-spec ipv4 summary'); fi
  if [[ $TARGET == day5-mvpn-candidate && ( $n == PE* || $n == RR1 ) ]]; then cmds+=('show bgp mvpn-ipv4'); fi
  for cmd in "${cmds[@]}"; do
    printf '\n=== %s ===\n' "$cmd" >> "$OUT/$n.txt"
    if ! docker_cmd exec "clab-$SP_LAB_NAME-$n" Cli -p 15 -c "$cmd" >> "$OUT/$n.txt" 2>&1; then echo 'COMMAND FAILED / unsupported' >> "$OUT/$n.txt"; errors=$((errors+1)); fi
  done
  echo "Collected $n"
done
printf 'Evidence: %s\nCommand failures: %s\nReview output against guide; this is not a forwarding certification.\n' "$OUT" "$errors"
(( errors == 0 ))
