$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
New-Item -ItemType Directory -Force out, w | Out-Null
$root = $PWD.Path
Start-Transcript "$root/out/log.txt"
python .github/guide/blocks.py AGENTS.md w
Set-Location w
'=== Install, as written'
. ./install-windows.ps1
'=== Build, as written'
. ./build-windows.ps1
& $cad --version
& $cad info house.ifc
'=== Render'
$PSNativeCommandUseErrorActionPreference = $false
& $cad render house.sdz -o house.png; "exit $LASTEXITCODE"
'=== A mistyped command'
& $cad rendr house.sdz; "exit $LASTEXITCODE"; if ($LASTEXITCODE -ne 2) { throw 'expected exit code 2' }
$PSNativeCommandUseErrorActionPreference = $true
'=== Plugin launcher'
python "$root/.github/guide/mcp.py" node "$root/plugins/hyperseven-cad/scripts/launch.mjs"
'=== npm launcher'
npx -y hyperseven-cad where
npx -y hyperseven-cad run house.json -o "npm house.ifc"
if (-not (Test-Path "npm house.ifc")) { throw 'the npm launcher made no file' }
python "$root/.github/guide/mcp.py" npx.cmd -y hyperseven-cad mcp
Copy-Item house.ifc, house-drawings.pdf "$root/out"
if (Test-Path house.png) { Copy-Item house.png "$root/out" }
'ALL PASSED'
Stop-Transcript
