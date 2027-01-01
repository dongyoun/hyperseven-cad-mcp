#!/bin/bash
# Runs inside a container as root. /repo is this repository, /out keeps the results.
set -euo pipefail
exec > >(tee /out/log.txt) 2>&1
step() { echo; echo "=== $*"; }
. /etc/os-release
step "$PRETTY_NAME $(uname -m)"
if command -v apt-get >/dev/null; then
  export DEBIAN_FRONTEND=noninteractive
  add() { apt-get update -qq && apt-get install -qq -y --no-install-recommends "$@" >/dev/null; }
  add curl ca-certificates python3
else
  add() { dnf install -q -y "$@" >/dev/null; }
  add python3 tar
fi
mkdir /w; python3 /repo/.github/guide/blocks.py /repo/AGENTS.md /w; cd /w

step "Install, as written"
bash -e install-linux.sh
CAD="$HOME/.local/opt/hyperseven-cad/supercad"

step "Render without a graphics driver"
"$CAD" run house.json -o first.sdz
set +e; "$CAD" render first.sdz -o first.png; echo "exit $?"; set -e
[ ! -e first.png ]

step "Build, as written, with mesa-vulkan-drivers"
add mesa-vulkan-drivers
bash -e build.sh
for k in IFCWALL IFCDOOR IFCWINDOW IFCSLAB IFCSTAIR IFCROOF IFCSPACE; do echo "$k $(grep -cE "= *$k(STANDARDCASE)?\(" house.ifc)"; done

step "Four views in one picture"
"$CAD" render house.sdz --view four -o four.png
"$CAD" render house.sdz --view four --cut-z 4.5 -o four-cut.png
[ -s four.png ]; [ -s four-cut.png ]

step "Look up a command, as written"
bash -e ops.sh > ops.txt; head -c 700 ops.txt
! grep -qP '[가-힣]' ops.txt

step "A mistyped command"
set +e; timeout 20 "$CAD" rendr house.sdz; code=$?; set -e; echo "exit $code"; [ $code = 2 ]

step "A picture with one known length, as written"
python3 - <<'P'
import struct, zlib
w, h = 1200, 900
c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open('plan.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0)) + c(b'IDAT', zlib.compress((b'\0' + b'\xff' * w) * h)) + c(b'IEND', b''))
P
"$CAD" run image.json -o image.sdz | tee image.txt
grep -q '"m_per_px":0.01' image.txt

step "Change a window in a received IFC file, as written"
cp house.ifc received.ifc; export CAD
bash -e fix-1.sh
G=$(python3 - <<'P'
import json
w = next(e for e in map(json.loads, open('received.sd/model/elements.jsonl')) if e['type'] == 'arch.Window')
t = open('fix.json').read().replace('ID_OF_THE_WINDOW', w['id'])
open('fix.json', 'w').write(t)
print(w['ext']['ifc']['GlobalId'])
P
)
bash -e fix-2.sh > fix.txt; head -c 600 fix.txt
grep -q '"lost": *\[\]' fix.txt
grep -F "'$G'" changed.ifc > window.txt; cat window.txt; grep -qE ',2\.?0*,' window.txt

step "A solid with two holes, as written"
bash -e plate.sh; [ "$(grep -c CYLINDRICAL_SURFACE plate.step)" = 2 ]

step "MCP server"
python3 /repo/.github/guide/mcp.py "$CAD" mcp

if command -v apt-get >/dev/null; then
  step "Plugin launcher"
  add nodejs
  python3 /repo/.github/guide/mcp.py node /repo/plugins/hyperseven-cad/scripts/launch.mjs
fi

step "Pictures of the drawings"
add poppler-utils
pdftoppm -png -r 80 house-drawings.pdf page
ls -la
cp ./*.png house.ifc house-drawings.pdf /out/ 2>/dev/null || true
echo; echo "ALL PASSED"
