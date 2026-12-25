// Finds the HyperSeven CAD app on this computer and starts the MCP server that is built into it.
// It downloads nothing and sends nothing. If the app is missing, it answers with one tool that says where to get it.
import { spawn } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { createInterface } from 'node:readline'
import { find } from './find.mjs'

const app = find('mcp')

if (app) {
  const child = spawn(app, ['mcp'], { stdio: 'inherit', windowsHide: true })
  child.on('error', (e) => { console.error(`HyperSeven CAD did not start: ${e.message}`); process.exit(1) })
  child.on('exit', (code) => process.exit(code ?? 1))
  for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => child.kill(s))
} else {
  const text =
    process.platform === 'linux'
      ? 'HyperSeven CAD is not installed on this computer. After asking the person, run `npx -y hyperseven-cad install` (about 50 MB), then restart this session.'
      : 'HyperSeven CAD is not installed on this computer. Get it here: https://hypersevenlabs.com/en/cad . Install it, then restart this session.'
  const reply = (id, result) => process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n')
  createInterface({ input: process.stdin }).on('line', (line) => {
    let m
    try { m = JSON.parse(line) } catch { return }
    if (m.id === undefined) return
    if (m.method === 'initialize')
      reply(m.id, { protocolVersion: m.params?.protocolVersion ?? '2025-06-18', capabilities: { tools: {} }, serverInfo: { name: 'hyperseven-cad', version: JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8')).version } })
    else if (m.method === 'tools/list')
      reply(m.id, { tools: [{ name: 'installation_status', title: 'Installation status', description: 'Reports whether HyperSeven CAD is installed on this computer and where to get it.', inputSchema: { type: 'object', properties: {} }, annotations: { title: 'Installation status', readOnlyHint: true } }] })
    else if (m.method === 'tools/call') reply(m.id, { content: [{ type: 'text', text }] })
    else if (m.method === 'ping') reply(m.id, {})
    else process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id: m.id, error: { code: -32601, message: 'Method not found' } }) + '\n')
  })
}
