$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
New-Item -ItemType Directory -Force out, w | Out-Null
$root = $PWD.Path
Start-Transcript "$root/out/log.txt"
python .github/guide/blocks.py AGENTS.md w
Set-Location w
'=== Install, as written'
. ./install-windows.ps1
$cad = "$env:LOCALAPPDATA\Programs\HyperSeven CAD\supercad.com"
& $cad --version
'=== Build'
& $cad run house.json -o house.sdz -o house.ifc -o house.dwg
& $cad sheets house.sdz -o house-drawings.pdf
& $cad info house.ifc
'=== Render'
$PSNativeCommandUseErrorActionPreference = $false
& $cad render house.sdz -o house.png; "exit $LASTEXITCODE"
'=== A mistyped command'
& $cad rendr house.sdz; "exit $LASTEXITCODE"; if ($LASTEXITCODE -ne 2) { throw 'expected exit code 2' }
$PSNativeCommandUseErrorActionPreference = $true
'=== Plugin launcher'
python "$root/.github/guide/mcp.py" - node "$root/plugins/hyperseven-cad/scripts/launch.mjs"
Copy-Item house.ifc, house-drawings.pdf "$root/out"
if (Test-Path house.png) { Copy-Item house.png "$root/out" }
'ALL PASSED'
Stop-Transcript
