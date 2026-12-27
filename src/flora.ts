import * as T from 'three'
import { Tree } from '@dgreenheck/ez-tree'
import {
  scene,
  TX,
  TZ,
  CX,
  CZ,
  V,
  sin,
  cos,
  pi,
  range,
  rand,
  noise,
  frame,
  block,
  instance,
  mat,
  shade,
  texture,
  abs,
  hypot,
  clock,
  update,
  gltf,
  modelAt,
  blockers,
} from './world'
import { field, height, pathDist, road } from './land'
import { clone } from 'three/addons/utils/SkeletonUtils.js'

function sway(name: string) {
  const m = new T.MeshLambertMaterial({ map: texture[name], side: T.DoubleSide, alphaTest: 0.38 })
  m.onBeforeCompile = (s) => {
    s.uniforms.t = clock
    s.vertexShader =
      'uniform float t;\n' +
      s.vertexShader.replace(
        '#include <begin_vertex>',
        `
   #include <begin_vertex>
   vec3 origin=instanceMatrix[3].xyz;
   float wind=sin(origin.x*.66+origin.z*.87+t*2.1)+.35*sin(origin.x*3.11+t*3.6);
   transformed.x+=uv.y*uv.y*wind*.087;
   vColor.rgb*=mix(vec3(.7,.72,.53),vec3(1.13,1.08,.96),uv.y)*(.88+.11*sin(origin.x*.33+origin.z*.48+t*.44));
  `,
      )
    s.fragmentShader = s.fragmentShader.replace(
      '#include <normal_fragment_maps>',
      `
   normal=normalize(mat3(viewMatrix)*vec3(.04,1.,.04));`,
    )
  }
  return m
}
const card = new T.PlaneGeometry(1, 1).translate(0, 0.5, 0)
const treeList: { leaves: T.BufferGeometry; wood: T.BufferGeometry; lm: T.MeshLambertMaterial; h: number }[] =
  []
let oak: T.MeshLambertMaterial
let foliage: T.MeshLambertMaterial
const clump = new T.PlaneGeometry(1, 1)
function leafyMaterial(map: T.Texture) {
  const m = new T.MeshLambertMaterial({ map, alphaTest: 0.38, side: T.DoubleSide })
  // Face the camera per cluster, preserving the depth between the leaves and the branches.
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace(
      '#include <project_vertex>',
      `
    vec4 mvPosition=modelViewMatrix*instanceMatrix[3];
    vec2 dims=vec2(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz));
    mvPosition.xy+=position.xy*dims;
    gl_Position=projectionMatrix*mvPosition;
   `,
    )
    s.fragmentShader = s.fragmentShader.replace(
      '#include <normal_fragment_maps>',
      `
    normal=normalize(mat3(viewMatrix)*vec3(.18*(vMapUv.x-.5),1.,.0));`,
    )
  }
  return m
}
export function forestSetup() {
  oak = leafyMaterial(texture.grove)
  foliage = leafyMaterial(texture.leaves)
  for (const name of ['Oak Small', 'Ash Small', 'Oak Medium']) {
    const tree = new Tree()
    tree.loadPreset(name)
    const config = tree.options
    config.leaves.size *= 1.65
    config.leaves.count = 8
    config.branch.children[0] = 6
    config.branch.children[1] = 3
    config.branch.children[2] = 2
    config.branch.sections[0] = 8
    config.branch.sections[1] = 5
    config.branch.sections[2] = 3
    config.branch.sections[3] = 2
    tree.generate()
    const wood = tree.branchesMesh.geometry
    const leaves = tree.leavesMesh.geometry
    const lm = new T.MeshLambertMaterial({
      map: (tree.leavesMesh.material as T.MeshPhongMaterial).map,
      alphaTest: 0.36,
      side: T.DoubleSide,
    })
    leaves.computeBoundingBox()
    treeList.push({ wood, leaves, lm, h: leaves.boundingBox!.max.y })
  }
}
export function plant(x: number, y: number, z: number, s: number, kind = 0) {
  const tint = new T.Color().setHSL(range(0.195, 0.285), range(0.14, 0.46), range(0.79, 0.99))
  const a = rand() * pi
  if (kind === 0) {
    const g = treeList[Math.floor(rand() * 3)]
    const f = frame(x, y, z, a, s / g.h)
    instance(g.wood, mat('bark'), f, 0xfff4dc)
    instance(g.leaves, g.lm, f, tint)
    const tips = g.leaves.attributes.position
    for (let i = 0; i < 46; i++) {
      const point = new V().fromBufferAttribute(tips, (i * 139) % tips.count).applyMatrix4(f)
      const size = s * (0.139 + 0.05 * sin(i * 19))
      const basis = frame(point.x, point.y, point.z, 0, size)
      const light = 0.42 + 0.42 * ((point.y - y) / s)
      instance(clump, foliage, basis, tint.clone().multiplyScalar(light), false)
    }
  } else {
    if (kind >= 2) {
      const count = kind === 3 ? 9 : 3
      for (let j = 0; j < count; j++) {
        const r = kind === 3 ? 0.42 : 0.25,
          small = kind === 2
        const n = sin(x * 21.1 + z * 5.37 + j * 33.96)
        const b = 2.4 * j + a
        const l = (j === 0 ? 0.96 : 0.5 + n * 0.15) * s
        const m = frame(
          x + sin(b) * s * r * (j ? 1 : 0),
          y + s * (0.38 + n * 0.18),
          z + cos(b) * s * r * (j ? 1 : 0),
          0,
          1,
        )
        m.scale(new V(l * 1.34, l, l))
        instance(clump, foliage, m, tint.clone().multiplyScalar((small ? 0.68 : 0.55) + n * 0.19), false)
      }
      return
    }
    const m = frame(x, y, z, a)
    m.scale(new V(s * range(1.05, 1.24), s, s))
    instance(card, oak, m, tint)
  }
}
function trees() {
  const groups = [
    [21, 62, 10],
    [-21, 61, 12],
    [-12, 58, 7],
    [14, 56, 7],
    [18, 75, 8],
    [-16, 79, 9],
    [-27, 10, 6],
    [67, -6, 9],
    [-9, 5, 8],
    [-22, 100, 15],
    [9, 101, 10],
    [-8, 98, 8],
    [-47, 23, 11],
    [36, 14, 10],
  ]
  for (const [x, z, s] of groups) {
    const y = height(x, z)
    plant(x, y - 0.3, z, s, 0)
    block(x, y, z, 0.45, s * 0.6)
    shade(x, z, s * 0.78, 0.77)
    plant(x - 1.5, y - 0.8, z + 1, s * 0.65, 1)
  }
  for (let i = 0; i < 2130; i++) {
    const x = range(-350, 315),
      z = range(-379, 257),
      r = hypot(x - CX, z - CZ)
    if (r < 30 || hypot(x - TX, z - TZ) < 54 || pathDist(x, z) < 4) continue
    if (z > -50 && z < 106 && abs(x) < 35 && r > 49) continue
    if (noise(x * 0.018, z * 0.018) < 0.05 && r > 57) continue
    if (z < -60 && abs(z - x * 0.85 + 60) < 8) continue
    const y = height(x, z),
      s = range(3, 14)
    const near = hypot(x, z) < 130
    plant(x, y - 0.7, z, s, near && rand() < 0.23 ? 0 : 1)
    shade(x, z, s * 0.65, 0.82)
    block(x, y, z, s * 0.051, s * 0.4)
  }
  for (let i = 0; i < 419; i++) {
    const a = range(0, 2 * pi),
      r = range(27, 46)
    const x = CX + sin(a) * r,
      z = CZ + cos(a) * r
    if (pathDist(x, z) > 3 && noise(x * 0.13, z * 0.13) > -0.12) {
      plant(x, height(x, z) - 0.77, z, range(1.75, 5.1), 2)
      shade(x, z, 3)
    }
  }
}
function pasture() {
  const grain = sway('wheat'),
    flower = sway('flowers')
  // Reduce overdraw by grouping swaying cards into separately culled patches.
  const crops = (x: number, z: number, flowers: boolean, sz: number) => {
    const h = (flowers ? range(0.27, 0.62) : range(0.88, 1.44)) * sz
    const y = height(x, z),
      w = h * (flowers ? 1.96 : 1.17)
    const tint = new T.Color(0xffffff).multiplyScalar(
      range(0.55, 1.0) + 0.22 * noise(x * 0.22, z * 0.19) + 0.1 * sin(z * 0.48 + x * 0.21),
    )
    if (!flowers && rand() < 0.22) tint.multiply(new T.Color(0xc5e995))
    const a = rand() * pi
    for (let j = 0; j < 2; j++) {
      const f = frame(x, y - h * 0.095, z, a + j * pi * 0.5).scale(new V(w, h, h))
      instance(card, flowers ? flower : grain, f, tint, false, 32)
    }
  }
  const footprint = blockers.filter((b) => b.z > -14 && b.z < 145 && abs(b.x) < 73 && b.r > 1.7)
  for (let i = 0; i < 32000; i++) {
    const x = range(-56, 61),
      z = range(-11, 135)
    const d = pathDist(x, z),
      f = field(x, z)
    if (
      d < 1.67 ||
      f < 0.14 ||
      rand() > f ||
      footprint.some((b) => (x - b.x) ** 2 + (z - b.z) ** 2 < (b.r + 1) ** 2)
    )
      continue
    crops(x, z, false, 0.7 + f * 0.29 + 0.095 * noise(x * 0.3, z * 0.32))
  }
  for (let i = 0; i < 6200; i++) {
    const z = range(-26, 136),
      side = rand() < 0.5 ? -1 : 1
    const x = road(z) + side * (rand() < 0.56 ? range(1.11, 2.32) : range(2.92, 44))
    const d = pathDist(x, z)
    if (noise(x * 1.3, z * 0.68) < -0.28 || field(x, z) > 0.4) continue
    if (rand() < 0.63) crops(x, z, true, d < 1.35 ? 0.46 : 1)
    else if (d > 1.42 && rand() < 0.26) plant(x, height(x, z) - 0.18, z, range(0.37, 0.98), 2)
  }
  // Small loose rocks and grassy breaks in the verge.
  const pebble = new T.IcosahedronGeometry(0.5, 0)
  for (let i = 0; i < 1580; i++) {
    const z = range(-25, 143),
      x = road(z) + range(-1.34, 1.34),
      s = range(0.03, 0.19)
    instance(
      pebble,
      mat('trail'),
      frame(x, height(x, z) + 0.003, z, rand() * pi, s).scale(new V(1, 0.37, 0.65)),
      rand() < 0.5 ? 0xf0debe : 0x938578,
      false,
      60,
    )
  }
}
function animals() {
  for (let i = 0; i < 31; i++) {
    const type = i < 3 ? 'white-horse' : i < 10 ? 'dairy-cow' : 'woolly-sheep'
    const x = i < 3 ? -24 + range(-4, 6) : i < 10 ? range(39, 62) : range(-7, 19)
    const z = i < 3 ? range(21, 30) : i < 10 ? range(-6, 20) : range(6, 30)
    if (pathDist(x, z) < 2.2 || field(x, z) > 0.6) continue
    const box = new T.Box3().setFromObject(gltf[type].scene)
    const h = (type === 'white-horse' ? 2.1 : type === 'dairy-cow' ? 1.7 : 1.06) * range(0.78, 1.08),
      s = h / (box.max.y - box.min.y)
    modelAt(type, x, height(x, z) - s * box.min.y, z, s, range(0, 2 * pi))
    shade(x, z, h * 1.4, 0.82)
  }
  const bird = gltf.eagle
  const b = new T.Box3().setFromObject(bird.scene)
  const span = b.getSize(new V()).length()
  for (let i = 0; i < 14; i++) {
    const o = clone(bird.scene),
      g = new T.Group()
    g.add(o)
    scene.add(g)
    const mix = new T.AnimationMixer(o)
    mix.clipAction(bird.animations.find((a) => a.name === 'Flying')!).play()
    mix.setTime(rand() * 2)
    const big = i >= 6,
      r = big ? range(65, 122) : range(24, 53)
    const speed = (big ? 0.108 : 0.22) * range(0.8, 1.35),
      phase = rand() * pi * 2
    const y = big ? range(52, 175) : range(26, 52)
    g.scale.setScalar((big ? range(7, 13) : range(2, 4)) / span)
    update.push((t, dt) => {
      mix.update(dt * (big ? 0.42 : 0.87))
      const a = t * speed + phase
      g.position.set((big ? TX : CX - 20) + sin(a) * r, y + sin(a * 3) * 2, (big ? TZ : -15) + cos(a) * r)
      g.rotation.set(0.04, pi / 2 + a, -0.29, 'YXZ')
    })
  }
}
export function nature() {
  trees()
  pasture()
  animals()
}
