import * as T from 'three'
import {
  TX,
  TZ,
  V,
  scene,
  tau,
  rand,
  range,
  sin,
  cos,
  atan2,
  hypot,
  abs,
  frame,
  mat,
  part,
  beam,
  block,
  shade,
  instance,
  modelAt,
} from './world'
import { house, tower } from './village'

const turns = 8.18,
  rise = 19,
  first = -0.86
const radius = (u: number) => 23 + 37 * Math.exp(-0.3 * u)
export function spiral(u: number, offset = 0) {
  const a = tau * u + first,
    r = radius(u) + offset
  return new V(TX + sin(a) * r, 10 + rise * u, TZ + cos(a) * r)
}
const pierA = new V(10, 24, -66),
  pierB = spiral(1.26, 4)
const bridgeDir = pierB.clone().sub(pierA).setY(0)
const gap = bridgeDir.length()
bridgeDir.normalize()
export function cityFloor(x: number, z: number, feet: number) {
  let y = -999
  const r = hypot(x - TX, z - TZ),
    ang = (atan2(x - TX, z - TZ) - first) / tau
  for (let u = ang + Math.ceil(-ang); u <= turns; u++) {
    const level = 10 + u * rise
    if (abs(r - radius(u)) <= 7.02 && level < feet + 1) y = level
  }
  const dx = x - pierA.x,
    dz = z - pierA.z
  const d = dx * bridgeDir.x + dz * bridgeDir.z
  const h = pierA.y + (d / gap) * (pierB.y - pierA.y)
  if (d >= 0 && d <= gap && abs(dx * bridgeDir.z - dz * bridgeDir.x) < 3.62 && h < feet + 1)
    y = Math.max(y, h)
  return y
}
type Plant = (x: number, y: number, z: number, size: number, kind?: number) => void
function band(start: number, end: number, up: number, m: T.Material, repeat: number, drop = 0) {
  const pts: number[] = [],
    uv: number[] = [],
    ix: number[] = []
  const n = Math.ceil(turns * 106)
  for (let i = 0; i <= n; i++) {
    for (let k = 0; k < 2; k++) {
      const v = spiral((turns * i) / n, k === 0 ? start : end)
      pts.push(v.x, v.y + up - drop * k, v.z)
      uv.push(i / repeat, k)
    }
    const j = 2 * i
    if (i < n) ix.push(j, j + 1, j + 2, j + 2, j + 1, j + 3)
  }
  const g = new T.BufferGeometry()
  g.setAttribute('position', new T.Float32BufferAttribute(pts, 3))
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
  g.setIndex(ix)
  g.computeVertexNormals()
  const mesh = new T.Mesh(g, m)
  mesh.castShadow = mesh.receiveShadow = true
  scene.add(mesh)
}
export function branch(points: T.Vector3[], base: number, tip: number) {
  const path = new T.CatmullRomCurve3(points)
  const tube = new T.TubeGeometry(path, points.length * 4, 1, base > 10 ? 48 : 12, false)
  const p = tube.attributes.position,
    uv = tube.attributes.uv
  for (let i = 0; i < p.count; i++) {
    const t = uv.getX(i),
      a = uv.getY(i) * tau
    const rad =
      T.MathUtils.lerp(base, tip, Math.pow(t, 0.72)) *
      (1 + 0.08 * cos(a * 6 + t * 4) + 0.038 * sin(a * 9 - t * 5) + 0.034 * sin(a * 11 + t * 4))
    const v = path.getPointAt(t).addScaledVector(new V().fromBufferAttribute(tube.attributes.normal, i), rad)
    p.setXYZ(i, v.x, v.y, v.z)
    uv.setXY(i, uv.getY(i) * Math.ceil(base * 0.5), (t * path.getLength()) / 15)
  }
  tube.computeVertexNormals()
  const wood = new T.Mesh(tube, mat('bark'))
  wood.castShadow = wood.receiveShadow = true
  scene.add(wood)
}
function causeway(plant: Plant) {
  const n = 11,
    step = gap / n
  const shape = new T.Shape()
  shape.moveTo(-0.5, 0)
  shape.lineTo(-0.5, -0.68)
  shape.lineTo(-0.43, -0.68)
  shape.bezierCurveTo(-0.43, 0.035, 0.43, 0.035, 0.43, -0.68)
  shape.lineTo(0.5, -0.68)
  shape.lineTo(0.5, 0)
  shape.closePath()
  const arch = new T.ExtrudeGeometry(shape, { depth: 1, bevelEnabled: false, curveSegments: 14 })
  arch.translate(0, 0, -0.5)
  const angle = atan2(-bridgeDir.z, bridgeDir.x)
  const wall = new T.MeshLambertMaterial({ map: mat('wall').map, color: 0xdad7c1 })
  for (let i = 0; i <= n; i++) {
    const p = pierA.clone().lerp(pierB, i / n)
    const f = frame(p.x, p.y, p.z, angle)
    part(f, 'wall', 0xcfc9b4, 0, -18, 0, 3.45, 35, 6.85)
    part(f, 'wall', 0xfff2ce, 0, -8, 0, 4.4, 1, 7.7)
    for (const k of [-1, 1]) part(f, 'wall', 0xf4dfbb, 0, 0.7, k * 3.41, 0.83, 1.77, 0.8)
    if (i === n) break
    const pitch = Math.atan((pierB.y - pierA.y) / gap)
    const m = f.clone().multiply(new T.Matrix4().makeRotationZ(pitch))
    instance(
      arch,
      wall,
      m
        .clone()
        .multiply(frame(step * 0.5, -0.72, 0))
        .scale(new V(step * 1.012, step, 6.42)),
    )
    part(m, 'cobble', 0xfff2d4, step * 0.5, -0.47, 0, step + 0.12, 0.94, 7.35)
    for (const k of [-1, 1]) {
      part(m, 'wall', 0xf6efdb, step * 0.5, 0.38, k * 3.45, step + 0.1, 0.76, 0.42)
      part(m, 'wall', 0xfff5cd, step * 0.5, 0.88, k * 3.45, step + 0.1, 0.24, 0.62)
      if (i % 4 === 1) {
        const q = new V(0, -3, k * 4.6).applyMatrix4(f)
        tower(frame(q.x, q.y, q.z), 1.61, 10, 7)
      }
      for (let j = 0; j < 4; j++) {
        const q = new V(rand() * step, -0.43, k * 3.61).applyMatrix4(m)
        plant(q.x, q.y, q.z, range(1.3, 2.25), 2)
      }
    }
  }
}
export function treeCity(plant: Plant) {
  const center = (x: number, y: number, z: number) => new V(x + TX, y, z + TZ)
  branch(
    [
      center(0, -15, 0),
      center(-3, 17, 0),
      center(3, 45, 2),
      center(-2, 80, -2),
      center(0, 119, 4),
      center(2, 149, 1),
      center(0, 177, 0),
      center(-5, 201, 1),
      center(0, 224, 0),
    ],
    38,
    5,
  )
  shade(TX, TZ, 105, 0.9)
  block(TX, 0, TZ, 23, 186)
  for (let i = 0; i < 17; i++) {
    const a = (tau * i) / 17
    const p = (r: number, y: number, da = 0) => center(sin(a + da) * r, y, cos(a + da) * r)
    branch([p(14, 66), p(26, 33, 0.12), p(39, 19), p(51, 10, -0.08), p(range(74, 94), 5)], 8, 2)
    const l = range(50, 94),
      b = range(146, 192)
    branch(
      [p(2, b - 15), p(13, b), p(l * 0.46, b + 9, 0.14), p(l * 0.84, b + 18), p(l, b + 34)],
      range(6.2, 10),
      1.5,
    )
    for (let j = 0; j < 8; j++) {
      const q = p(l * range(0.39, 1.11), b + range(5, 19), range(-0.28, 0.28))
      plant(q.x, q.y, q.z, range(23, 47), 3)
    }
    const q = p(l, b + 16)
    plant(q.x, q.y, q.z, range(21, 36), 0)
  }
  for (let i = 0; i < 35; i++) {
    const v = center(range(-35, 35), range(181, 207), range(-32, 32))
    plant(v.x, v.y, v.z, range(26, 52), 3)
  }
  const surface = (key: string, color: number) =>
    new T.MeshLambertMaterial({ color, map: mat(key).map, side: T.DoubleSide })
  const rim = surface('wall', 0xfff2d1),
    stone = surface('cobble', 0xdedac5),
    garden = surface('meadow', 0xc4f5a0)
  band(-7, 1, 0, garden, 2)
  band(1, 5.4, 0, stone, 2)
  band(5.4, 7, 0, garden, 1)
  band(7, 7, 0.03, rim, 1.3, 2.16)
  band(-7, -7, 0, rim, 1.2, 2.16)
  band(-7, 7, -2.14, stone, 3)
  band(6.93, 7.22, 0.22, rim, 2)
  band(7.22, 7.22, 0.23, rim, 1, 0.43)
  for (let i = 0; i < turns * 90; i++) {
    const u = i / 90,
      p = spiral(u, 6.75),
      q = spiral((i + 1) / 90, 6.75),
      a = u * tau + first
    if (abs(u - 1.26) > 0.017) {
      part(frame(p.x, p.y, p.z, a), 'wall', 0xfff8e7, 0, 0.5, 0, 0.31, 1.26, 0.35)
      beam(p.clone().add(new V(0, 1, 0)), q.clone().add(new V(0, 1, 0)), 0.32, 0.23, 'wall', 0xfff4de)
    }
    if (rand() < 0.84) {
      const v = spiral(u, range(5.95, 7.18))
      plant(v.x, v.y - 0.3, v.z, range(1.04, 3.18), 2)
      if (i % 5 === 0)
        for (let k = 0; k < 5; k++) {
          const q = spiral(u + 0.001 * sin(k), 7.28)
          plant(q.x, q.y - 0.67 * k - 0.18, q.z, 1.65 - 0.29 * k, 2)
        }
    }
    if (i % 8 === 0) {
      const v = spiral(u, 4)
      beam(
        v.clone().add(new V(0, -1.68, 0)),
        center(sin(a) * 10, p.y - 14, cos(a) * 10),
        1.47,
        1.7,
        'wall',
        0xc9c4ac,
      )
    }
  }
  let n = 0
  for (let u = 0.025; u < turns; u += range(8.1, 12.9) / (tau * radius(u))) {
    const v = spiral(u, -3.34),
      a = u * tau + first
    if (n % 9 === 0) tower(frame(v.x, v.y, v.z), 2.3, 11.7, 6, n % 3 === 0 && rand() > 0.4)
    else if (n % 5 === 0) modelAt(n % 2 ? 'home_A_green' : 'blacksmith_blue', v.x, v.y - 0.2, v.z, 8, a)
    else if (rand() < 0.78)
      house(v.x, v.y - 0.21, v.z, range(0.84, 1.13), a + range(-0.18, 0.18), rand() < 0.69, false)
    else plant(v.x, v.y - 0.45, v.z, range(8, 11), 0)
    const t = spiral(u + 0.019, -0.57)
    plant(t.x, t.y - 0.5, t.z, range(1.2, 3.85), 2)
    n++
  }
  causeway(plant)
}
