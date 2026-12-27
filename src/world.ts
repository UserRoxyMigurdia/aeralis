import * as T from 'three'
import { createNoise2D } from 'simplex-noise'
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js'

declare global {
  interface Window {
    aeralis?: Record<string, string>
  }
}
export function resource(url: string) {
  const key = url.split('world/').at(-1)!
  return window.aeralis?.[key] ?? url
}
export const scene = new T.Scene()
export const V = T.Vector3
export const pi = Math.PI,
  tau = pi * 2
export const { sin, cos, atan2, abs, hypot, max, min, pow, exp } = Math
export const { clamp, lerp, smoothstep } = T.MathUtils
export const TX = -154,
  TZ = -209,
  CX = 32,
  CZ = -55
let seed = 4424
export function rand() {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
  return seed / 4294967296
}
export const range = (a: number, b: number) => lerp(a, b, rand())
export const noise = createNoise2D(rand)
export const clock = { value: 0 }
export const dusk = { value: 0 }
export const update: ((t: number, dt: number) => void)[] = []
export const texture: Record<string, T.Texture> = {}
export const gltf: Record<string, GLTF> = {}
const mats: Record<string, T.MeshLambertMaterial> = {}
export function mat(name: string) {
  if (mats[name]) return mats[name]
  const m = (mats[name] = new T.MeshLambertMaterial({ map: texture[name] ?? null }))
  if (name === 'wall') {
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace(
        '#include <uv_vertex>',
        `
      #include <uv_vertex>
      #ifdef USE_INSTANCING
       vec3 size=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
       vec2 scale=vec2(abs(normal.x)>.7 ? size.z : size.x,abs(normal.y)>.7 ? size.z : size.y);
       vMapUv=uv*max(vec2(.09),scale*.195);
      #endif
     `,
      )
    }
  }
  return m
}
export const assets = [
  'barracks_blue',
  'blacksmith_blue',
  'castle_blue',
  'church_blue',
  'home_A_green',
  'market_green',
  'tavern_red',
  'tower_A_red',
  'tower_B_blue',
  'well_blue',
  'windmill_red',
]
export async function loadAssets(progress: (p: number) => void) {
  const manager = new T.LoadingManager().setURLModifier(resource)
  const tex = new T.TextureLoader(manager),
    model = new GLTFLoader(manager)
  if (import.meta.env.MODE === 'mini') {
    const { MeshoptDecoder } = await import('three/addons/libs/meshopt_decoder.module.js')
    model.setMeshoptDecoder(MeshoptDecoder)
  }
  const jobs: Promise<void>[] = []
  const base = import.meta.env.BASE_URL + 'world/'
  const images = [
    'sky',
    'grove',
    'wheat',
    'flowers',
    'house',
    'tile',
    'blue',
    'wall',
    'abbey',
    'leaves',
    'cloud',
    'country',
    'side',
    'plaster',
    'rust',
    'meadow',
    'grass',
    'trail',
    'bark',
    'cobble',
    'wood',
  ]
  for (const [i, key] of images.entries()) {
    jobs.push(
      tex.loadAsync(base + key + (i < 15 ? '.webp' : '.jpg')).then((t) => {
        t.colorSpace = T.SRGBColorSpace
        if (i >= 4 && i !== 9 && i !== 10) t.wrapS = t.wrapT = T.RepeatWrapping
        t.anisotropy = i >= 4 ? 4 : 1
        texture[key] = t
      }),
    )
  }
  const kay = [
    ...assets.map((k) => 'building_' + k),
    'barrel',
    'crate_A_big',
    'wheelbarrow',
    'sack',
    'flag_blue',
  ]
  for (const key of [
    ...kay,
    'sun',
    'eagle',
    'low-poly-dairy-cow',
    'low-poly-woolly-sheep',
    'low-poly-white-horse',
  ]) {
    const uri = kay.includes(key) ? 'kay/' + key + '.gltf' : key + '.glb'
    jobs.push(
      model.loadAsync(base + uri).then((g) => {
        g.scene.traverse((obj) => {
          if (obj instanceof T.Mesh) {
            obj.castShadow = true
            obj.receiveShadow = true
          }
        })
        gltf[key.replace(/^building_|^low-poly-/, '')] = g
      }),
    )
  }
  let done = 0
  await Promise.all(jobs.map((job) => job.then(() => progress(++done / jobs.length))))
}

// Batch identical geometry and material in spatial cells for frustum culling.
type Batch = {
  geo: T.BufferGeometry
  mat: T.Material
  matrices: T.Matrix4[]
  tints: T.Color[]
  shadow: boolean
}
const batches = new Map<string, Batch>()
const tmp = new V()
export function instance(
  geo: T.BufferGeometry,
  material: T.Material,
  matrix: T.Matrix4,
  tint: T.ColorRepresentation = 0xffffff,
  shadow = true,
  cell = 140,
) {
  tmp.setFromMatrixPosition(matrix)
  const key = [
    geo.uuid,
    material.uuid,
    +shadow,
    Math.floor((tmp.x + 27) / cell),
    Math.floor((tmp.z - 8) / cell),
  ].join('|')
  let batch = batches.get(key)
  if (!batch) {
    batch = { geo, mat: material, matrices: [], tints: [], shadow }
    batches.set(key, batch)
  }
  batch.matrices.push(matrix.clone())
  batch.tints.push(new T.Color(tint))
}
export function flush() {
  for (const b of batches.values()) {
    const o = new T.InstancedMesh(b.geo, b.mat, b.matrices.length)
    b.matrices.forEach((m, i) => {
      o.setMatrixAt(i, m)
      o.setColorAt(i, b.tints[i])
    })
    o.castShadow = b.shadow
    o.receiveShadow = true
    o.computeBoundingSphere()
    scene.add(o)
  }
  batches.clear()
}
export const frame = (x: number, y: number, z: number, yaw = 0, s = 1) =>
  new T.Matrix4()
    .makeRotationY(yaw)
    .scale(new V(s, s, s))
    .setPosition(x, y, z)
export function modelAt(key: string, x: number, y: number, z: number, s: number, yaw = 0, stretch = 1) {
  const root = gltf[key].scene
  const tr = frame(x, y, z, yaw, s).scale(new V(1, stretch, 1))
  if (key === 'windmill_red') {
    const obj = root.clone()
    obj.applyMatrix4(tr)
    scene.add(obj)
    obj.traverse((n) => {
      if (n.name.includes('_fan_'))
        update.push((t) => {
          n.rotation.z = t * 0.36
        })
    })
  } else {
    root.updateMatrixWorld()
    root.traverse((obj) => {
      if (obj instanceof T.Mesh) {
        instance(obj.geometry, obj.material, tr.clone().multiply(obj.matrixWorld))
      }
    })
  }
}
export const boxGeo = new T.BoxGeometry()
export const spire = new T.ConeGeometry(0.5, 1, 8, 1)
export const drum = new T.CylinderGeometry(0.5, 0.5, 1, 14, 1)
export function part(
  base: T.Matrix4,
  tex: string,
  col: T.ColorRepresentation,
  x: number,
  y: number,
  z: number,
  w: number,
  h: number,
  d: number,
  geo: T.BufferGeometry = boxGeo,
  rz = 0,
  shadow = true,
) {
  const m = new T.Matrix4()
    .makeRotationZ(rz)
    .scale(new V(w, h, d))
    .setPosition(x, y, z)
  instance(geo, mat(tex), m.premultiply(base), col, shadow)
}
export function beam(
  a: T.Vector3,
  b: T.Vector3,
  w: number,
  h: number,
  tex: string,
  color: T.ColorRepresentation,
  shadow = true,
) {
  const m = new T.Matrix4()
    .lookAt(a, b, new V(0, 1, 0))
    .scale(new V(w, h, a.distanceTo(b) + w * 0.26))
    .setPosition(a.clone().lerp(b, 0.5))
  instance(boxGeo, mat(tex), m, color, shadow)
}
export const blockers: { x: number; z: number; r: number; y: number; h: number }[] = []
export function block(x: number, y: number, z: number, r: number, h: number) {
  blockers.push({ x, y, z, r, h })
}
export const shades: { x: number; z: number; r: number; a: number }[] = []
export function shade(x: number, z: number, r: number, a = 0.56) {
  shades.push({ x, z, r, a })
}
