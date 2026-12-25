#!/bin/bash
# npm/publish.sh <folder> [npm publish options]: publishes the packages that build.mjs made, the launcher last.
# A package that is already on npm in this version is skipped, so a run that stopped half way can be repeated.
set -euo pipefail
D=$(cd "$1" && pwd); shift
V=$(ls "$D" | sed -n -E 's/^hyperseven-cad-([0-9]+\.[0-9]+\.[0-9]+)\.tgz$/\1/p'); [ -n "$V" ]
for n in hyperseven-cad-linux-x64 hyperseven-cad-linux-arm64 hyperseven-cad; do
  if [ "$(npm view "$n@$V" version 2>/dev/null || true)" = "$V" ]; then echo "$n $V is on npm"; continue; fi
  if [ "$n" = hyperseven-cad ] && [[ " $* " != *" --dry-run "* ]]; then
    # npm needs a few minutes before a new version can be downloaded. Until then the launcher would come without its app.
    for p in x64 arm64; do
      U="https://registry.npmjs.org/hyperseven-cad-linux-$p/-/hyperseven-cad-linux-$p-$V.tgz"
      for i in $(seq 1 60); do [ "$(curl -s -o /dev/null -r 0-0 -w '%{http_code}' "$U?t=$i")" != 404 ] && break; [ "$i" != 60 ]; sleep 10; done
    done
  fi
  npm publish "$D/$n-$V.tgz" --access public "$@"
done
