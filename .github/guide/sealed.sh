#!/bin/bash
# Runs inside a node image that can reach the npm registry and nothing else, like many cloud machines of AI agents.
set -euo pipefail
echo "=== $(uname -m), node $(node --version)"
echo "=== The internet is closed"; if node -e 'fetch("https://hypersevenlabs.com/latest-cad.json").then(() => process.exit(0), () => process.exit(1))'; then echo "it is open"; exit 1; fi
cd "$(mktemp -d)"; cad() { npx -y hyperseven-cad "$@"; }
echo "=== The first command, with no install step"; time cad --version
cad where
echo "=== Build"; cad run /blocks/house.json -o house.sdz -o house.ifc -o house.dwg; cad sheets house.sdz -o house.pdf; ls -la
echo "=== SketchUp file, there and back"; cad convert house.sdz house.skp; cad convert house.skp back.ifc; [ -s back.ifc ]
echo "=== From a folder that cannot be written"; app=$(dirname "$(cad where)"); ls -l "$app/supercad" "$app/supercad-skp"; cat "$app/source"; chmod -R a-w "$app"; "$app/supercad" run /blocks/house.json -o sealed.sdz -o sealed.ifc; [ -s sealed.ifc ]; chmod -R u+w "$app"
echo "=== A mistyped command"; set +e; cad rendr house.sdz; code=$?; set -e; echo "exit $code"; [ $code = 2 ]
echo "=== MCP server"
{ echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"npm-check","version":"1"}}}'
  echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  echo '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'; sleep 5; } | cad mcp > mcp.txt
grep -q supercad_run mcp.txt; cut -c1-160 mcp.txt
echo "=== Install into the fixed folder, still offline"; cad install; "$HOME/.local/opt/hyperseven-cad/supercad" --version; cat "$HOME/.local/opt/hyperseven-cad/source"
echo "ALL PASSED"
