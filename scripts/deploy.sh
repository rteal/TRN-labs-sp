#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
[[ $# == 1 || $# == 2 ]] || fail 'Usage: bash scripts/deploy.sh <day> [start|complete]'
settings; stage_for "$1" "${2:-start}"
[[ ! -e $STATE ]] || fail 'A lab is recorded. Use reset.sh to change checkpoints or destroy.sh to remove it.'
command -v containerlab >/dev/null || fail 'Containerlab is not installed'
command -v docker >/dev/null || fail 'Docker is not installed'
names=$(docker_cmd ps -a --format '{{.Names}}')
while IFS= read -r n; do [[ $n != "clab-$SP_LAB_NAME-"* ]] || fail "Existing container $n; contact instructor before deploying"; done <<< "$names"
[[ ! -e "$LAB/clab-$SP_LAB_NAME" ]] || fail 'Existing runtime directory; instructor must inspect and clean up first'
docker_cmd image inspect "$SP_CEOS_IMAGE" >/dev/null || fail "Load approved cEOS image $SP_CEOS_IMAGE"
docker_cmd image inspect "$SP_HOST_IMAGE" >/dev/null || fail "Build or load host image $SP_HOST_IMAGE (see README)"
# Record before deployment: a partial failure is recoverable with destroy.sh.
write_state
cd "$LAB"
if ! clab deploy -t "$STAGE.clab.yml"; then fail 'Deployment failed; state retained for cleanup. Notify instructor or run destroy.sh.'; fi
echo "Deployed $STAGE. Access: bash scripts/cli.sh PE1"
