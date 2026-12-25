// Finds the HyperSeven CAD app on this computer and starts the MCP server that is built into it.
// It downloads nothing and sends nothing. If the app is missing, it answers with one tool that says where to get it.
import { spawn } from 'node:child_process'
import { existsSync, lstatSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'
import { createInterface } from 'node:readline'

const local = process.env.LOCALAPPDATA || join(homedir(), 'AppData', 'Local')
const places =
  process.platform === 'darwin'
    ? ['/Applications', join(homedir(), 'Applications')].map((d) => join(d, 'HyperSeven CAD.app/Contents/MacOS/supercad'))
    : process.platform === 'win32'
      ? [join(local, 'Programs', 'HyperSeven CAD', 'supercad.exe')]
      : process.platform === 'linux'
        ? [process.env.HYPERSEVEN_CAD, join(homedir(), '.local/opt/hyperseven-cad/supercad'), '/opt/hyperseven-cad/supercad'].filter(Boolean)
        : []

// The Microsoft Store version is reached through an alias. existsSync says no to such an alias, lstatSync sees it.
const store = () => {
  if (process.platform !== 'win32') return
  const alias = join(local, 'Microsoft', 'WindowsApps', 'supercad.exe')
  try { lstatSync(alias); return alias } catch {}
}
const app = places.find((p) => existsSync(p)) ?? store()

if (app) {
  const child = spawn(app, ['mcp'], { stdio: 'inherit' })
  child.on('error', (e) => { console.error(`HyperSeven CAD did not start: ${e.message}`); process.exit(1) })
  child.on('exit', (code) => process.exit(code ?? 1))
  for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => child.kill(s))
} else {
  const text =
    process.platform === 'linux'
      ? 'The HyperSeven CAD command line is not at its usual path on this computer, so its tools are not loaded here. Commands work without it: `npx -y hyperseven-cad run house.json -o house.ifc`. To load the tools, ask the person first, then run `npx -y hyperseven-cad install`, which puts it into ~/.local/opt/hyperseven-cad. The steps without Node.js are in section 1 of https://hypersevenlabs.com/cad/agents.md . If it is somewhere else, set HYPERSEVEN_CAD to the path of the supercad file. Then restart this session.'
      : 'HyperSeven CAD is not installed on this computer. Get it here: https://hypersevenlabs.com/en/cad . Install it, then restart this session.'
  const reply = (id, result) => process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n')
  createInterface({ input: process.stdin }).on('line', (line) => {
    let m
    try { m = JSON.parse(line) } catch { return }
    if (m.id === undefined) return
    if (m.method === 'initialize')
      reply(m.id, { protocolVersion: m.params?.protocolVersion ?? '2025-06-18', capabilities: { tools: {} }, serverInfo: { name: 'hyperseven-cad', version: '0.1.11' } })
    else if (m.method === 'tools/list')
      reply(m.id, { tools: [{ name: 'installation_status', title: 'Installation status', description: 'Reports whether HyperSeven CAD is installed on this computer and where to get it.', inputSchema: { type: 'object', properties: {} }, annotations: { title: 'Installation status', readOnlyHint: true } }] })
    else if (m.method === 'tools/call') reply(m.id, { content: [{ type: 'text', text }] })
    else if (m.method === 'ping') reply(m.id, {})
    else process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id: m.id, error: { code: -32601, message: 'Method not found' } }) + '\n')
  })
}
