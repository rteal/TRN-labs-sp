#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# -ge 1 ]] || fail 'Usage: bash scripts/cli.sh <EOS node> [show command]'
read_state; node_name eos "$1"; shift
if [[ $# == 0 ]]; then docker_cmd exec -it "$CONTAINER" Cli; else docker_cmd exec "$CONTAINER" Cli -p 15 -c "$*"; fi
