#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 2 || ( $# == 3 && $3 == --yes ) ]] || fail 'Usage: bash scripts/reset.sh <day> <start|complete> [--yes]'
# Validate target before destroying anything.
stage_for "$1" "$2"
if [[ -f $STATE ]]; then
  read_state
  [[ ${3:-} == --yes ]] || confirm "Reset $SP_LAB_NAME to day $1 $2? All runtime changes will be lost."
  export SP_LAB_NAME SP_MGMT_NET SP_MGMT_SUBNET SP_CEOS_IMAGE SP_HOST_IMAGE
  bash "$ROOT/scripts/destroy.sh" --yes
fi
exec bash "$ROOT/scripts/deploy.sh" "$1" "$2"
