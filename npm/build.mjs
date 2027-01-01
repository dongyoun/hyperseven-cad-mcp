// node npm/build.mjs <folder>: makes the three npm packages of the current HyperSeven CAD version.
// The two Linux packages hold the files of the published archives, unchanged, after a check of their SHA-256.
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const out = resolve(process.argv[2] ?? 'npm-out')
const src = fileURLToPath(new URL('./hyperseven-cad', import.meta.url))
const work = mkdtempSync(join(tmpdir(), 'cad-npm-'))
const run = (cmd, args, opt) => { const r = spawnSync(cmd, args, { encoding: 'utf8', ...opt }); if (r.status !== 0) throw new Error(`${cmd}: ${r.error ?? r.stderr}`); return r.stdout }
const pack = (dir) => console.log(run('npm', ['pack', '--silent', '--pack-destination', out], { cwd: dir }).trim())
const get = async (url) => { const r = await fetch(url, { headers: { 'user-agent': 'hyperseven-npm-build' } }); if (!r.ok) throw new Error(`${url}: ${r.status}`); return Buffer.from(await r.arrayBuffer()) }
const same = { homepage: 'https://hypersevenlabs.com/en/cad', repository: { type: 'git', url: 'git+https://github.com/dongyoun/hyperseven-cad-mcp.git', directory: 'npm' }, bugs: { email: 'hypersevenlabs@gmail.com' }, author: 'HyperSeven Labs' }

mkdirSync(out, { recursive: true })
const latest = JSON.parse(await get('https://hypersevenlabs.com/latest-cad.json'))
const version = latest.version
const optionalDependencies = {}
let licence // the app's own licence text. The launcher goes under the same one.
const apache = () => /^\s*Apache License/.test(licence)
const swap = (text, from, to) => { if (!text.includes(from)) throw new Error(`not found: ${from}`); return text.replace(from, to) }
for (const cpu of ['x64', 'arm64']) {
  const { url, sha256 } = latest.linux[cpu].tgz
  if (!url.startsWith(`https://github.com/dongyoun/hyperseven-cad/releases/download/v${version}/`)) throw new Error(`${url} is not a release file of version ${version}`)
  const data = await get(url)
  if (createHash('sha256').update(data).digest('hex') !== sha256) throw new Error(`SHA-256 of ${url}`)
  const name = `hyperseven-cad-linux-${cpu}`
  const dir = join(work, name)
  mkdirSync(dir)
  writeFileSync(join(work, 'a.tgz'), data)
  run('tar', ['-xzf', join(work, 'a.tgz'), '-C', dir, '--strip-components', '1'])
  const text = readFileSync(join(dir, 'LICENSE.txt'), 'utf8')
  if (licence !== undefined && licence !== text) throw new Error('the two Linux archives have different LICENSE.txt files')
  licence = text
  writeFileSync(join(dir, 'source'), 'npm\n') // the app reads this to tell an npm install from the other ways to install it
  writeFileSync(join(dir, 'README.md'), `# ${name}\n\nThe command line and MCP server of [HyperSeven CAD](https://hypersevenlabs.com/en/cad) ${version} for Linux ${cpu}. It needs glibc 2.28 or later.\n\nYou do not install this package yourself. [hyperseven-cad](https://www.npmjs.com/package/hyperseven-cad) brings it along: \`npx -y hyperseven-cad --help\`.\n\nThe files are those of ${url}\n\nHyperSeven CAD is under ${apache() ? 'the Apache License 2.0' : 'the licence in LICENSE.txt'}. supercad-skp in this package is a separate program under GPL-3.0-only. Its complete source: https://github.com/dongyoun/hyperseven-cad/releases/download/v${version}/supercad-skp-${version}-source.tar.gz . The licences of all parts are in LICENSE.txt, NOTICE.txt and the licenses folder.\n`)
  writeFileSync(join(dir, 'package.json'), JSON.stringify({ name, version, description: `HyperSeven CAD command line and MCP server for Linux ${cpu}. Installed by the hyperseven-cad package.`, os: ['linux'], cpu: [cpu], libc: ['glibc'], ...same, license: 'SEE LICENSE IN LICENSE.txt' }, null, 2) + '\n')
  pack(dir)
  optionalDependencies[name] = version
}
const dir = join(work, 'hyperseven-cad')
cpSync(src, dir, { recursive: true })
const p = JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8'))
if (!apache()) {
  p.license = 'SEE LICENSE IN LICENSE'
  writeFileSync(join(dir, 'LICENSE'), licence)
  for (const [file, from, to] of [
    ['README.md', 'are under the Apache License 2.0', 'are under the licence in the LICENSE file'],
    ['NOTICE', 'licensed under the Apache License, Version 2.0 (see LICENSE), as is HyperSeven CAD itself', 'under the licence in the LICENSE file, as is HyperSeven CAD itself'],
  ]) writeFileSync(join(dir, file), swap(readFileSync(join(dir, file), 'utf8'), from, to))
}
writeFileSync(join(dir, 'package.json'), JSON.stringify({ ...p, version, ...same, optionalDependencies }, null, 2) + '\n')
pack(dir)
rmSync(work, { recursive: true, force: true })
