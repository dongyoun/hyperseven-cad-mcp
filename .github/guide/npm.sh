#!/bin/bash
# Runs inside a node image as a normal user. Only Node.js and npm are there: no curl, no python3.
set -euo pipefail
. /etc/os-release; echo "=== $PRETTY_NAME $(uname -m), node $(node --version)"
cd "$(mktemp -d)"
cad() { npx -y hyperseven-cad "$@"; }
echo "=== The first command, as written, with no install step"; time bash -e /blocks/install-npm.sh
cad where; cad --version
echo "=== Build"; cad run /blocks/house.json -o house.sdz -o house.ifc -o house.dwg; cad sheets house.sdz -o house.pdf
echo "=== A mistyped command"; set +e; timeout 60 npx -y hyperseven-cad rendr house.sdz; code=$?; set -e; echo "exit $code"; [ $code = 2 ]
echo "=== Install into the fixed folder, twice"; cad install; cad install; "$HOME/.local/opt/hyperseven-cad/supercad" --version; cad where
echo "=== MCP server"
{ echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"npm-check","version":"1"}}}'
  echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  echo '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'; sleep 5; } | cad mcp > mcp.txt
grep -q supercad_run mcp.txt; cut -c1-200 mcp.txt
ls -la; echo "ALL PASSED"
