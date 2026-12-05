#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 0 || ( $# == 1 && $1 == --yes ) ]] || fail 'Usage: bash scripts/destroy.sh [--yes]'
read_state
[[ ${1:-} == --yes ]] || confirm "Destroy $SP_LAB_NAME ($STAGE)? All runtime changes will be lost."
cd "$LAB"
clab destroy -t "$STAGE.clab.yml" --cleanup
rm -f "$STATE"
echo 'Lab destroyed; evidence outside runtime directory retained.'
