#!/bin/bash
set -euo pipefail
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); R=$PWD; W=$(mktemp -d)
exec > >(tee "$OUT/log.txt") 2>&1
sw_vers; uname -m
python3 .github/guide/blocks.py AGENTS.md "$W"; cd "$W"
echo "=== Install, as written"; bash -e install-macos.sh
CAD="/Applications/HyperSeven CAD.app/Contents/MacOS/supercad"; "$CAD" --version
codesign --verify --deep --strict "/Applications/HyperSeven CAD.app" && spctl -a -vv "/Applications/HyperSeven CAD.app"
echo "=== Build, as written"; bash -e build.sh
echo "=== Four views in one picture"; "$CAD" render house.sdz --view four --cut-z 4.5 -o four.png; [ -s four.png ]
echo "=== A solid with two holes, as written"; export CAD; bash -e plate.sh; [ "$(grep -c CYLINDRICAL_SURFACE plate.step)" = 2 ]
echo "=== Look up a command, as written"; bash -e ops.sh > ops.txt; head -c 700 ops.txt
! grep -q '[가-힣]' ops.txt
echo "=== Plugin launcher"; python3 "$R/.github/guide/mcp.py" node "$R/plugins/hyperseven-cad/scripts/launch.mjs"
echo "=== npm launcher"; npx -y hyperseven-cad where; npx -y hyperseven-cad run house.json -o npm.ifc; [ -s npm.ifc ]
python3 "$R/.github/guide/mcp.py" npx -y hyperseven-cad mcp
cp house.png four.png house.ifc house-drawings.pdf "$OUT/"
echo "ALL PASSED"
