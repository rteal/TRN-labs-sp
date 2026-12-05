#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v docker >/dev/null; command -v containerlab >/dev/null
image=${SP_CEOS_IMAGE:-ceos:4.33.11.2M}; host=${SP_HOST_IMAGE:-sp-training-host:local}
docker image inspect "$image" >/dev/null || { echo "Import a licensed cEOS image and set SP_CEOS_IMAGE"; exit 1; }
docker image inspect "$host" >/dev/null || { echo "Build the host image: docker build -t '$host' ../tools"; exit 1; }
containerlab version; docker version --format '{{.Server.Version}}'; free -h; df -h .
echo 'Check management subnet overlap and available memory for 14 EOS nodes before deployment.'
docker network ls
