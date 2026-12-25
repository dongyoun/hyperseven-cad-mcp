// Where HyperSeven CAD is on this computer. Both the command line and the MCP launcher look here.
import { existsSync, lstatSync } from 'node:fs'
import { createRequire } from 'node:module'
import { homedir } from 'node:os'
import { dirname, join } from 'node:path'

export const linuxDir = join(homedir(), '.local/opt/hyperseven-cad')

// On Linux the app is an npm package of its own, and npm installs the one for this processor together with this launcher.
export function bundled() {
  if (process.platform !== 'linux') return
  try { return dirname(createRequire(import.meta.url).resolve(`hyperseven-cad-linux-${process.arch}/package.json`)) } catch {}
}

const local = process.env.LOCALAPPDATA || join(homedir(), 'AppData', 'Local')

const folders = {
  darwin: ['/Applications', join(homedir(), 'Applications')].map((d) => join(d, 'HyperSeven CAD.app/Contents/MacOS')),
  win32: [join(local, 'Programs', 'HyperSeven CAD')],
  linux: [linuxDir, '/opt/hyperseven-cad'],
}[process.platform] ?? []

// Windows has two files. supercad.exe is the app, a window program, so a terminal does not wait for it.
// supercad.com starts it, waits and returns the exit code: that is the one for commands.
// An MCP client talks over pipes and needs no terminal, so the server is supercad.exe itself.
// The Microsoft Store version has one place for both, an alias that Windows keeps across updates.
// From 1.8.2 on, commands wait there too. existsSync says no to such an alias, lstatSync sees it.
function store() {
  if (process.platform !== 'win32') return
  const alias = join(local, 'Microsoft', 'WindowsApps', 'supercad.exe')
  try { lstatSync(alias); return alias } catch {}
}

export function find(use) {
  const name = process.platform !== 'win32' ? 'supercad' : use === 'mcp' ? 'supercad.exe' : 'supercad.com'
  return [process.env.HYPERSEVEN_CAD, ...[bundled(), ...folders].filter(Boolean).map((d) => join(d, name))].find((p) => p && existsSync(p)) ?? store()
}
