#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
stage=${1:-day1-start}; case "$stage" in day1-start|day1-complete|day2-start|day2-coexist|day2-complete|day3-start|day3-complete|day4-start|day4-complete|day5-start|day5-complete|demo-ldp-vpn) ;; day5-mvpn-candidate) [[ ${SP_ALLOW_EXPERIMENTAL:-0} == 1 ]] || { echo 'Review candidate config and set SP_ALLOW_EXPERIMENTAL=1 only after validation'; exit 2; };; *) echo 'Unknown checkpoint';exit 2;; esac
./preflight.sh
name=${SP_LAB_NAME:-sp-routing}
if [[ -e clab-$name ]] || docker ps -a --format '{{.Names}}' | grep "^clab-${name}-" >/dev/null; then echo "Existing lab $name; export student evidence and destroy --cleanup explicitly before changing checkpoints.";exit 2;fi
containerlab deploy -t "$stage.clab.yml"
