#!/usr/bin/env bash
# Stops any job that is not running in, or writing to, sahiljangra12/strata-dynamo.
set -euo pipefail
want=sahiljangra12/strata-dynamo
[ "${GITHUB_REPOSITORY:-$want}" = "$want" ] || { echo "wrong repository: $GITHUB_REPOSITORY"; exit 1; }
url=$(git remote get-url origin); case "$url" in *"/$want"|*"/$want.git"|*":$want.git") ;; *) echo "wrong remote"; exit 1;; esac
[ ! -e CNAME ] && [ ! -e public/CNAME ] && [ ! -e netlify.toml ] || { echo "CNAME or Netlify file found"; exit 1; }
echo "repository confirmed: $want"
