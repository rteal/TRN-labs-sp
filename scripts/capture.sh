#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 3 && $2 =~ ^eth[1-9][0-9]*$ && $3 =~ ^[A-Za-z0-9_.-]+\.pcap$ ]] || fail 'Usage: bash scripts/capture.sh <EOS node> <ethN> <filename.pcap>'
read_state; node_name eos "$1"
pid=$(docker_cmd inspect -f '{{.State.Pid}}' "$CONTAINER"); [[ $pid =~ ^[1-9][0-9]*$ ]] || fail 'Invalid namespace PID'
mkdir -p "$ROOT/evidence"; out="$ROOT/evidence/$3"; [[ ! -e $out ]] || fail 'Capture already exists; choose another filename'
echo "Capturing $NODE $2 to $out; Ctrl-C to stop" >&2
priv nsenter -t "$pid" -n tcpdump -U -ni "$2" -w - > "$out"
