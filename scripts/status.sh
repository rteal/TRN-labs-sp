#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
read_state
printf 'Active checkpoint: %s\n' "$STAGE"
cd "$LAB"; clab inspect -t "$STAGE.clab.yml"
