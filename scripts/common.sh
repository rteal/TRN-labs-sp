#!/usr/bin/env bash
# Shared implementation. Source only from the lab management scripts.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
LAB="$ROOT/lab"
STATE="$ROOT/.sp-lab-state"
fail() { echo "ERROR: $*" >&2; exit 1; }
# Keep the caller's workspace and evidence files user-owned. Escalate only commands requiring it.
priv() { if [[ $(id -u) == 0 ]]; then "$@"; else sudo -- "$@"; fi; }
docker_cmd() { priv docker "$@"; }
clab() { priv env "SP_LAB_NAME=$SP_LAB_NAME" "SP_MGMT_NET=$SP_MGMT_NET" "SP_MGMT_SUBNET=$SP_MGMT_SUBNET" "SP_CEOS_IMAGE=$SP_CEOS_IMAGE" "SP_HOST_IMAGE=$SP_HOST_IMAGE" containerlab "$@"; }
settings() {
  SP_LAB_NAME=${SP_LAB_NAME:-sp-routing}; SP_MGMT_NET=${SP_MGMT_NET:-sp-routing-mgmt}; SP_MGMT_SUBNET=${SP_MGMT_SUBNET:-172.30.30.0/24}; SP_CEOS_IMAGE=${SP_CEOS_IMAGE:-arista/ceos:latest}; SP_HOST_IMAGE=${SP_HOST_IMAGE:-sp-training-host:local}
  [[ $SP_LAB_NAME =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]*$ ]] || fail 'Invalid SP_LAB_NAME'
  [[ $SP_MGMT_NET =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*$ ]] || fail 'Invalid SP_MGMT_NET'
  [[ $SP_MGMT_SUBNET =~ ^[0-9.]+/[0-9]+$ ]] || fail 'Invalid SP_MGMT_SUBNET'
  [[ $SP_CEOS_IMAGE =~ ^[a-zA-Z0-9][a-zA-Z0-9_./:@-]*$ && $SP_HOST_IMAGE =~ ^[a-zA-Z0-9][a-zA-Z0-9_./:@-]*$ ]] || fail 'Invalid image name'
}
stage_for() {
  [[ $# == 2 && $1 =~ ^[1-5]$ ]] || fail 'Usage: <day 1-5> <start|complete>'
  case "$1:$2" in
    [1-5]:start|[1-5]:complete) STAGE="day$1-$2";;
    2:coexist) STAGE=day2-coexist;;
    1:demo) STAGE=demo-ldp-vpn;;
    5:mvpn) [[ ${SP_ALLOW_EXPERIMENTAL:-0} == 1 ]] || fail 'MVPN requires instructor approval and SP_ALLOW_EXPERIMENTAL=1'; STAGE=day5-mvpn-candidate;;
    *) fail 'Invalid checkpoint; use start or complete (instructor: 2 coexist, 1 demo, 5 mvpn)';;
  esac
  [[ -f "$LAB/$STAGE.clab.yml" ]] || fail "Checkpoint $STAGE is not included in this package"
}
read_state() {
  [[ -f $STATE ]] || fail 'No recorded lab. Run bash scripts/deploy.sh <day> start first.'
  local -a a; mapfile -t a < "$STATE"; [[ ${#a[@]} == 6 ]] || fail 'Invalid lab state file; contact instructor'
  STAGE=${a[0]}; SP_LAB_NAME=${a[1]}; SP_MGMT_NET=${a[2]}; SP_MGMT_SUBNET=${a[3]}; SP_CEOS_IMAGE=${a[4]}; SP_HOST_IMAGE=${a[5]}; settings
  [[ $STAGE =~ ^(day[1-5]-(start|complete)|day2-coexist|day5-mvpn-candidate|demo-ldp-vpn)$ && -f "$LAB/$STAGE.clab.yml" ]] || fail 'Recorded topology missing or invalid; contact instructor'
}
write_state() { (umask 077; printf '%s\n' "$STAGE" "$SP_LAB_NAME" "$SP_MGMT_NET" "$SP_MGMT_SUBNET" "$SP_CEOS_IMAGE" "$SP_HOST_IMAGE" > "$STATE.tmp"; mv "$STATE.tmp" "$STATE"); }
node_name() {
  local kind=$1 input=${2^^}
  case "$kind:$input" in
    eos:PE[1-3]|eos:P[1-4]|eos:RR1|eos:CE-[AB][1-3]|host:HOST[1-3]|host:FS-SRC|host:FS-DST|host:CTRL1) NODE=$input;;
    *) fail "Unknown $kind node: $2";;
  esac
  CONTAINER="clab-$SP_LAB_NAME-$NODE"
  [[ $(docker_cmd inspect -f '{{.State.Running}}' "$CONTAINER") == true ]] || fail "$NODE is not running"
}
confirm() { [[ -t 0 ]] || fail 'Destructive action requires an interactive terminal or explicit --yes'; read -r -p "$1 [y/N] " answer; [[ $answer =~ ^[Yy]([Ee][Ss])?$ ]] || fail 'Cancelled'; }
