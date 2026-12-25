// Loaded with --import. Makes this computer look like Linux and serves the files in FAKE_DIR instead of the internet.
import fs from 'node:fs'
import { syncBuiltinESMExports } from 'node:module'
const e = process.env
Object.defineProperty(process, 'platform', { value: 'linux' })
process.report.getReport = () => ({ header: { glibcVersionRuntime: e.FAKE_GLIBC === 'none' ? undefined : e.FAKE_GLIBC ?? '2.36' } })
globalThis.fetch = async (url) => {
  const f = `${e.FAKE_DIR}/${String(url).split('/').pop()}`
  return fs.existsSync(f) ? new Response(fs.readFileSync(f)) : new Response('', { status: 404 })
}
const bad = (e.FAKE_RENAME ?? '').split(',').map(Number)
const real = fs.renameSync
let n = 0
fs.renameSync = (a, b) => { if (bad.includes(++n)) throw new Error(`rename ${n} failed on purpose`); return real(a, b) }
syncBuiltinESMExports()
