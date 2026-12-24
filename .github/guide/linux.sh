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

if [ "$VERSION_ID" = 11 ]; then
  step "Debian 11 with its driver"
  add mesa-vulkan-drivers
  set +e; "$CAD" render first.sdz -o first.png; echo "exit $?"; set -e
  step "Build without render"
  grep -v ' render ' build.sh > norender.sh; bash -e norender.sh
else
  step "Build, as written, with mesa-vulkan-drivers"
  add mesa-vulkan-drivers
  bash -e build.sh
fi
for k in IFCWALL IFCDOOR IFCWINDOW IFCSLAB IFCSTAIR IFCROOF IFCSPACE; do echo "$k $(grep -cE "= *$k(STANDARDCASE)?\(" house.ifc)"; done

step "Look up a command, as written"
bash -e ops.sh | tee ops.txt | head -c 700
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

step "MCP server"
python3 /repo/.github/guide/mcp.py - "$CAD" mcp

step "Pictures of the drawings"
add poppler-utils
pdftoppm -png -r 80 house-drawings.pdf page
ls -la
cp ./*.png house.ifc house-drawings.pdf /out/ 2>/dev/null || true
echo; echo "ALL PASSED"
