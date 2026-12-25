// node --test. Runs `install` against made-up archives. It never downloads anything and uses its own home folder.
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

const here = (f) => fileURLToPath(new URL(f, import.meta.url))
const home = mkdtempSync(join(tmpdir(), 'cad-home-'))
const opt = join(home, '.local/opt')
const app = join(opt, 'hyperseven-cad/supercad')

function serve(version, { script = `#!/bin/sh\necho "supercad ${version}"\n`, sha, junk } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'cad-net-'))
  mkdirSync(join(dir, 'pkg'))
  writeFileSync(join(dir, 'pkg/supercad'), script)
  chmodSync(join(dir, 'pkg/supercad'), 0o755)
  const tgz = join(dir, 'cad.tgz')
  if (junk) writeFileSync(tgz, 'not an archive')
  else assert.equal(spawnSync('tar', ['-czf', tgz, '-C', dir, 'pkg']).status, 0)
  const data = readFileSync(tgz)
  const file = { url: 'https://example.invalid/cad.tgz', size: data.length, sha256: sha ?? createHash('sha256').update(data).digest('hex') }
  writeFileSync(join(dir, 'latest-cad.json'), JSON.stringify({ version, linux: { x64: { tgz: file }, arm64: { tgz: file } } }))
  return dir
}
function install(dir, env = {}) {
  const r = spawnSync(process.execPath, ['--import', here('./fake.mjs'), here('../bin/hyperseven-cad.mjs'), 'install'], { encoding: 'utf8', env: { ...process.env, HOME: home, FAKE_DIR: dir, HYPERSEVEN_CAD: '', ...env } })
  return { code: r.status, text: r.stdout + r.stderr }
}
const left = () => (existsSync(opt) ? readdirSync(opt).filter((f) => f.startsWith('.')) : [])
const now = () => (existsSync(app) ? spawnSync(app, { encoding: 'utf8' }).stdout.trim() : 'none')
function check(r, code, says, version) {
  assert.equal(r.code, code, r.text)
  assert.match(r.text, says)
  assert.doesNotMatch(r.text, /undefined|at .*\.mjs/)
  assert.equal(now(), version)
}

test('nothing is left behind when a first install fails', () => {
  check(install(serve('1', { sha: 'wrong' })), 1, /SHA-256/, 'none')
  check(install(serve('1', { junk: true })), 1, /tar could not unpack/, 'none')
  check(install(serve('1'), { FAKE_RENAME: '1' }), 1, /Nothing was changed/, 'none')
  check(install(mkdtempSync(join(tmpdir(), 'cad-net-'))), 1, /the answer was 404/, 'none')
  check(install(serve('1'), { FAKE_GLIBC: '2.27' }), 1, /This system has 2\.27/, 'none')
  check(install(serve('1'), { FAKE_GLIBC: 'none' }), 1, /no glibc/, 'none')
  assert.deepEqual(left(), [])
})
test('install and update', () => {
  check(install(serve('1')), 0, /supercad 1 is in/, 'supercad 1')
  check(install(serve('2')), 0, /supercad 2 is in/, 'supercad 2')
  assert.equal(readFileSync(join(opt, 'hyperseven-cad/source'), 'utf8'), 'npm\n')
  assert.deepEqual(left(), [])
})
test('a failed update keeps the working version', () => {
  check(install(serve('3', { junk: true })), 1, /tar could not unpack/, 'supercad 2')
  check(install(serve('3', { script: '#!/bin/sh\necho no library >&2\nexit 127\n' })), 1, /does not start on this computer: no library/, 'supercad 2')
  check(install(serve('3', { script: '#!/nonexistent/loader\n' })), 1, /does not start on this computer: .*ENOENT/, 'supercad 2')
  check(install(serve('3'), { FAKE_RENAME: '1' }), 1, /failed on purpose/, 'supercad 2')
  check(install(serve('3'), { FAKE_RENAME: '2' }), 1, /failed on purpose.*Nothing was changed/, 'supercad 2')
  assert.deepEqual(left(), [])
})
test('if the old version cannot be moved back, it is kept and named', () => {
  const r = install(serve('3'), { FAKE_RENAME: '2,3' })
  assert.equal(r.code, 1)
  const old = r.text.match(/previous version is in (\S+)\./)[1]
  assert.equal(spawnSync(join(old, 'supercad'), { encoding: 'utf8' }).stdout.trim(), 'supercad 2')
})
