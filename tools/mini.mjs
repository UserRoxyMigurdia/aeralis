import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, prune, meshopt, textureCompress } from '@gltf-transform/functions'
import { MeshoptEncoder } from 'meshoptimizer'
import { zipSync, strToU8 } from 'fflate'
import sharp from 'sharp'

const toURL = (type, bytes) => 'data:' + type + ';base64,' + Buffer.from(bytes).toString('base64')
const data = (url) => Buffer.from(url.slice(url.indexOf(',') + 1), 'base64')
const webp = async (input, width, quality) =>
  toURL(
    'image/webp',
    await sharp(input)
      .resize({ width, withoutEnlargement: true })
      .webp({ quality, alphaQuality: 80, effort: 5 })
      .toBuffer(),
  )

// EZ-Tree constructs all textures on import. The scene uses its oak and ash
// leaves, but supplies its own bark material for every branch.
async function leanTrees(source) {
  const base = 'node_modules/@dgreenheck/ez-tree/src/lib/assets/'
  const urls = new Map()
  const tiny = await webp(fs.readFileSync(base + 'bark/oak_color_1k.jpg'), 1, 70)
  for (const kind of ['leaves', 'bark']) {
    for (const name of fs.readdirSync(base + kind)) {
      const b = fs.readFileSync(base + kind + '/' + name)
      const used = name === 'oak_color.png' || name === 'ash_color.png'
      urls.set(toURL(kind === 'leaves' ? 'image/png' : 'image/jpeg', b), used ? await webp(b, 320, 78) : tiny)
    }
  }
  return source.replace(/data:image\/(?:jpeg|png);base64,[A-Za-z0-9+/=]+/g, (s) => urls.get(s) ?? s)
}

export async function compressWorld(source, bundle) {
  await MeshoptEncoder.ready
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.encoder': MeshoptEncoder })
  for (const [name, uri] of Object.entries(bundle)) {
    const b = data(uri)
    if (name.endsWith('.glb')) {
      const doc = await io.readBinary(b)
      const clipCount = doc.getRoot().listAnimations().length
      await doc.transform(
        dedup(),
        prune(),
        textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [512, 512], quality: 78 }),
        meshopt({ encoder: MeshoptEncoder, level: 'medium' }),
      )
      if (doc.getRoot().listAnimations().length !== clipCount) throw Error('Lost clips: ' + name)
      bundle[name] = toURL('model/gltf-binary', await io.writeBinary(doc))
    } else if (name.endsWith('.mp3')) {
      const compressed = execFileSync(
        'ffmpeg',
        [
          '-v',
          'error',
          '-i',
          'pipe:0',
          '-map_metadata',
          '-1',
          '-ar',
          '32000',
          '-b:a',
          '80k',
          '-f',
          'mp3',
          'pipe:1',
        ],
        { input: b, windowsHide: true },
      )
      bundle[name] = toURL('audio/mpeg', compressed)
    } else if (/\.(webp|jpg)$/.test(name)) {
      const width = name === 'sky.webp' ? 1920 : name.endsWith('.jpg') ? 640 : 448
      bundle[name] = await webp(b, width, name === 'sky.webp' ? 84 : 77)
    }
  }
  return leanTrees(source)
}

export function saveZip(file, html) {
  const out = '风栖之境-最小可玩包.zip'
  const bytes = zipSync({ [file]: strToU8(html) }, { level: 9 })
  fs.writeFileSync(out, bytes)
  console.log(out, (bytes.length / 1048576).toFixed(2) + ' MiB')
}
