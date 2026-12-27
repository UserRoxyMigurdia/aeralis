import fs from 'node:fs'
import path from 'node:path'
const mini = process.argv.includes('--mini')
const dir = mini ? '.test/mini-build' : 'dist'
const read = (f) => fs.readFileSync(f, 'utf8')
const types = {
  '.jpg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.mp3': 'audio/mpeg',
  '.bin': 'application/octet-stream',
  '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json',
  '.svg': 'image/svg+xml',
}
const url = (f) => 'data:' + types[path.extname(f)] + ';base64,' + fs.readFileSync(f).toString('base64')
const bundle = {}
for (const key of fs.readdirSync(dir + '/world', { recursive: true })) {
  const file = path.join(dir, 'world', key)
  if (types[path.extname(file)]) bundle[key.replaceAll('\\', '/')] = url(file)
}
const legal = [
  'three',
  '@dgreenheck/ez-tree',
  'lucide',
  'simplex-noise',
  'postprocessing',
  ...(mini ? ['meshoptimizer'] : []),
]
  .map((pkg) => {
    const dir = 'node_modules/' + pkg + '/'
    return pkg + '\n' + read(dir + fs.readdirSync(dir).find((f) => /^licen[cs]e/i.test(f)))
  })
  .join('\n\n')
const notices =
  read('LICENSE') +
  '\n\n' +
  read('docs/美术资源.md').split('## 声音')[0] +
  '\n\n' +
  read('public/world/kay/LICENSE.txt') +
  '\n\n' +
  legal
const helpers = mini ? await import('./mini.mjs') : null
let source = read(dir + '/index.html')
if (mini) source = await helpers.compressWorld(source, bundle)
const html = source
  .replaceAll('./leaf.svg', () => url(dir + '/leaf.svg'))
  .replace('</head>', () => '<script>window.aeralis=' + JSON.stringify(bundle) + '</script>\n</head>')
  .replace('</body>', () => '<script type="text/plain" id="licenses">' + notices + '</script></body>')
const file = '风栖之境.html'
if (mini) helpers.saveZip(file, html)
else fs.writeFileSync(file, html)
console.log(
  file,
  (Buffer.byteLength(html) / 1048576).toFixed(1) + ' MiB',
  Object.keys(bundle).length + ' files embedded',
)
