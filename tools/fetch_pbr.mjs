// Fetch open-source CC0 PBR textures (Poly Haven + ambientCG) and generate a
// seamless 512x512 DirectX water ripple normal map into public/world/pbr/.
// Zero external dependencies; idempotent (skips existing files unless --force).
import { existsSync, mkdirSync, writeFileSync, readFileSync, rmSync, cpSync, readdirSync, statSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { deflateSync } from 'node:zlib'
import { execFileSync } from 'node:child_process'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const OUT = join(ROOT, 'public', 'world', 'pbr')
const FORCE = process.argv.includes('--force')
mkdirSync(OUT, { recursive: true })

const PH_ASSETS = [
  'aerial_grass_rock',
  'leafy_grass',
  'grass_path_2',
  'bark_willow',
  'cobblestone_floor_08',
  'rough_wood',
]
const ACG_ASSETS = ['Grass004', 'Moss002']

async function download(url, dest) {
  if (!FORCE && existsSync(dest) && statSync(dest).size > 1024) {
    console.log('SKIP', dest.slice(ROOT.length + 1))
    return
  }
  const res = await fetch(url, {
    headers: { 'User-Agent': 'AeralisBuild/1.0' },
    redirect: 'follow',
  })
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`)
  const buf = Buffer.from(await res.arrayBuffer())
  if (buf.length < 512) throw new Error(`Unexpected small payload (${buf.length} B) for ${url}`)
  writeFileSync(dest, buf)
  console.log('SAVED', dest.slice(ROOT.length + 1), buf.length, 'B')
}

async function fetchPolyHaven() {
  for (const id of PH_ASSETS) {
    for (const map of ['diff', 'nor_dx', 'arm']) {
      const name = `${id}_${map}_1k.jpg`
      const url = `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/${id}/${name}`
      await download(url, join(OUT, name))
    }
  }
}

async function fetchAmbientCG() {
  const tmp = join(OUT, '_tmp_acg')
  for (const id of ACG_ASSETS) {
    const wanted = ['Color', 'NormalDX', 'Roughness', 'AmbientOcclusion']
    const allPresent = wanted.every((k) => {
      const p = join(OUT, `${id}_1K-JPG_${k}.jpg`)
      return existsSync(p) && statSync(p).size > 1024
    })
    if (!FORCE && allPresent) {
      console.log('SKIP ambientCG', id)
      continue
    }
    mkdirSync(tmp, { recursive: true })
    const zipPath = join(tmp, `${id}_1K-JPG.zip`)
    const extractDir = join(tmp, id)
    await download(`https://ambientcg.com/get?file=${id}_1K-JPG.zip`, zipPath)
    mkdirSync(extractDir, { recursive: true })
    if (process.platform === 'win32') {
      execFileSync('powershell.exe', [
        '-NoProfile',
        '-Command',
        `$ProgressPreference='SilentlyContinue'; Expand-Archive -LiteralPath '${zipPath.replace(/'/g, "''")}' -DestinationPath '${extractDir.replace(/'/g, "''")}' -Force`,
      ])
    } else {
      execFileSync('unzip', ['-o', '-q', zipPath, '-d', extractDir])
    }
    const files = readdirSync(extractDir)
    for (const k of wanted) {
      const match = files.find((f) => f === `${id}_1K-JPG_${k}.jpg`)
      if (!match) throw new Error(`Missing ${k} in ${id}_1K-JPG.zip (found: ${files.join(', ')})`)
      const dest = join(OUT, match)
      cpSync(join(extractDir, match), dest)
      console.log('EXTRACTED', dest.slice(ROOT.length + 1), statSync(dest).size, 'B')
    }
    rmSync(extractDir, { recursive: true, force: true })
    rmSync(zipPath, { force: true })
  }
  if (existsSync(tmp)) rmSync(tmp, { recursive: true, force: true })
}

// CRC32 + minimal RGB PNG writer (no dependencies)
const CRC_TABLE = new Uint32Array(256)
for (let i = 0; i < 256; i++) {
  let c = i
  for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1)
  CRC_TABLE[i] = c >>> 0
}
function crc32(buf) {
  let c = 0xffffffff
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8)
  return (c ^ 0xffffffff) >>> 0
}
function chunk(type, data) {
  const len = Buffer.alloc(4)
  len.writeUInt32BE(data.length, 0)
  const tag = Buffer.from(type, 'ascii')
  const crc = Buffer.alloc(4)
  crc.writeUInt32BE(crc32(Buffer.concat([tag, data])), 0)
  return Buffer.concat([len, tag, data, crc])
}
function writePngRGB(path, width, height, rgb) {
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])
  const ihdr = Buffer.alloc(13)
  ihdr.writeUInt32BE(width, 0)
  ihdr.writeUInt32BE(height, 4)
  ihdr[8] = 8 // bit depth
  ihdr[9] = 2 // RGB
  ihdr[10] = 0
  ihdr[11] = 0
  ihdr[12] = 0
  const raw = Buffer.alloc((width * 3 + 1) * height)
  for (let y = 0; y < height; y++) {
    raw[y * (width * 3 + 1)] = 0 // filter None
    rgb.copy(raw, y * (width * 3 + 1) + 1, y * width * 3, (y + 1) * width * 3)
  }
  const png = Buffer.concat([sig, chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))])
  writeFileSync(path, png)
}

function generateWaterNormal() {
  const dest = join(OUT, 'water_nor_dx.png')
  if (!FORCE && existsSync(dest) && statSync(dest).size > 1024) {
    console.log('SKIP', dest.slice(ROOT.length + 1))
    return
  }
  const S = 512
  const TAU = Math.PI * 2
  // Periodic wave components (integer frequencies ensure exact seamless tiling)
  const waves = [
    [2, 1, 0.32, 0.4],
    [1, -3, 0.25, 1.7],
    [-3, 2, 0.22, 2.9],
    [4, 3, 0.16, 0.9],
    [-5, -2, 0.14, 4.1],
    [3, -6, 0.11, 2.2],
    [7, 4, 0.085, 5.0],
    [-6, 7, 0.075, 1.1],
    [9, -5, 0.055, 3.6],
    [5, 11, 0.045, 0.3],
    [-11, -8, 0.036, 4.7],
    [13, 6, 0.028, 2.5],
  ]
  const h = new Float32Array(S * S)
  for (let y = 0; y < S; y++) {
    const v = y / S
    for (let x = 0; x < S; x++) {
      const u = x / S
      let val = 0
      for (const [fx, fy, amp, ph] of waves) {
        val += amp * Math.sin(TAU * (fx * u + fy * v) + ph)
      }
      h[y * S + x] = val
    }
  }
  const rgb = Buffer.alloc(S * S * 3)
  const strength = 2.6
  for (let y = 0; y < S; y++) {
    const ym = (y - 1 + S) % S
    const yp = (y + 1) % S
    for (let x = 0; x < S; x++) {
      const xm = (x - 1 + S) % S
      const xp = (x + 1) % S
      const dx = (h[y * S + xp] - h[y * S + xm]) * strength
      const dy = (h[yp * S + x] - h[ym * S + x]) * strength
      let nx = -dx
      let ny = dy // DirectX normal: green inverted relative to +Y down
      let nz = 1.0
      const inv = 1 / Math.hypot(nx, ny, nz)
      nx *= inv; ny *= inv; nz *= inv
      const i = (y * S + x) * 3
      rgb[i] = Math.max(0, Math.min(255, Math.round((nx * 0.5 + 0.5) * 255)))
      rgb[i + 1] = Math.max(0, Math.min(255, Math.round((ny * 0.5 + 0.5) * 255)))
      rgb[i + 2] = Math.max(0, Math.min(255, Math.round((nz * 0.5 + 0.5) * 255)))
    }
  }
  writePngRGB(dest, S, S, rgb)
  console.log('GENERATED', dest.slice(ROOT.length + 1), statSync(dest).size, 'B')
}

async function main() {
  await fetchPolyHaven()
  await fetchAmbientCG()
  generateWaterNormal()
  const files = readdirSync(OUT).filter((f) => !f.startsWith('_')).sort()
  const total = files.reduce((s, f) => s + statSync(join(OUT, f)).size, 0)
  console.log(`READY ${files.length} PBR files, ${(total / 1024 / 1024).toFixed(2)} MiB total`)
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})
