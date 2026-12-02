#!/usr/bin/env bash
# Build both images for amd64 AND arm64 and push them to Docker Hub.
#
#   docker login -u <user>                      # once
#   scripts/publish.sh <dockerhub-user> 1.0.0
#   scripts/publish.sh <dockerhub-user> 1.1.0   # the "new version" for section 8
#
# Result (two public repositories, the version is the tag):
#   docker.io/<user>/campus-events-backend:1.0.0
#   docker.io/<user>/campus-events-frontend:1.0.0
#
# Why multi-arch? Minikube on an Apple Silicon Mac runs arm64; the EC2 K3s
# node (t3.medium) is x86_64 (amd64). One tag must work on both.
set -euo pipefail
cd "$(dirname "$0")/.."

USER_NAME="${1:?usage: scripts/publish.sh <dockerhub-user> <version>}"
VERSION="${2:?usage: scripts/publish.sh <dockerhub-user> <version>}"
PLATFORMS="${PLATFORMS:-linux/amd64,linux/arm64}"

# Multi-platform builds need a BuildKit builder running in a container.
BUILDER=campus-events-builder
docker buildx inspect "$BUILDER" >/dev/null 2>&1 ||
  docker buildx create --name "$BUILDER" --driver docker-container >/dev/null

for component in backend frontend; do
  image="docker.io/$USER_NAME/campus-events-$component"
  echo "==> $image:$VERSION ($PLATFORMS)"
  docker buildx build --builder "$BUILDER" --platform "$PLATFORMS" \
    --build-arg "APP_VERSION=$VERSION" \
    --tag "$image:$VERSION" --push "./$component"
done
echo "Done. Check https://hub.docker.com/u/$USER_NAME"
