#!/usr/bin/env bash
# Deploys the personal page (bertro.dev/me) on the server that hosts bertro.dev: takes
# bertro-web:local – built by GitHub Actions and handed in on stdin (--load), or built here from
# this checkout – and swaps the bertro-web container of Slider's running stack in /opt/slider
# (eigen-office: deploy/docker-compose.website.yml defines the service). Slider and the website
# keep running untouched.
#
# By hand, as root (builds the image here):
#
#   /opt/bertro-web/deploy.sh
#
# From CI: the image (docker save, gzipped or not) on stdin.
#
#   … | /opt/bertro-web/deploy.sh --load
set -euo pipefail

# One deploy at a time on this server (Slider's deploy.sh and the website's use the same lock).
exec 9>/var/lock/slider-deploy.lock
flock 9

repo=$(cd "$(dirname "$0")" && pwd)
stack=${OFFICE_DIR:-${SLIDER_DIR:-/opt/slider}}/deploy

if [[ ${1:-} == --load ]]; then
  echo "→ loading the page"
  docker load --quiet >/dev/null
else
  echo "→ building the page"
  docker build --quiet -t bertro-web:local "$repo" >/dev/null
fi

cd "$stack"
# Read first: piping compose into `grep -q` fails at random under pipefail.
services=$(docker compose config --services)
if ! grep -qx bertro-web <<<"$services"; then
  echo "bertro-web:local is ready, but the stack in $stack has no bertro-web service yet" >&2
  echo "(eigen-office's docker-compose.website.yml, enabled in deploy/.env): it starts with it" >&2
  exit 0
fi

echo "→ swapping it in"
docker compose up -d --no-deps --no-build --force-recreate bertro-web
docker image prune -f >/dev/null
echo "✓ bertro.dev/me live"
