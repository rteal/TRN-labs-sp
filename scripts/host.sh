#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# -ge 1 ]] || fail 'Usage: bash scripts/host.sh <Linux node> [command args...]'
read_state; node_name host "$1"; shift
if [[ $# == 0 ]]; then docker_cmd exec -it "$CONTAINER" /bin/bash; else
  if [[ -t 0 && -t 1 ]]; then docker_cmd exec -it "$CONTAINER" "$@"; else docker_cmd exec -i "$CONTAINER" "$@"; fi
fi
