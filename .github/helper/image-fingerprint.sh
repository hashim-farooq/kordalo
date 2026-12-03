#!/bin/bash
# Prints the fingerprint of the Kordalo image this commit builds, plus what its smoke test uses.
# Same fingerprint = same image and same test, so an image already built and smoke-tested under it
# can be reused instead of rebuilt (see the docker job in ci.yml and release.yml).
#   image part: every file that goes into the image (.dockerignore leaves out .github/ and deploy/)
#   test part:  the compose stack, Caddy config and the smoke-test scripts
set -euo pipefail
{
  git ls-tree -r HEAD | awk -F'\t' '$2 !~ /^(\.github|deploy)\//'
  git ls-tree HEAD -- deploy/compose.yaml deploy/Caddyfile .github/helper/smoke-test.sh .github/helper/walk-guides.py
} | sha256sum | cut -c1-20
