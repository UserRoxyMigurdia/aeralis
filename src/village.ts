import * as T from 'three'
import {
  V,
  pi,
  sin,
  cos,
  hypot,
  range,
  rand,
  frame,
  block,
  shade,
  part,
  spire,
  drum,
  beam,
  modelAt,
  CX,
  CZ,
  abs,
  boxGeo,
} from './world'
import { height, road } from './land'

const chalk = 0xe5e1d3,
  oak = 0x654333,
  gold = 0xffc260,
  umber = 0xb3a8a0
const end = new T.BufferGeometry()
end.setAttribute('position', new T.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0, 1, 0], 3))
end.setAttribute('uv', new T.Float32BufferAttribute([0.04, 0.08, 0.96, 0.08, 0.5, 0.88], 2))
end.computeVertexNormals()
// Align shingle rows with the ridge.
const slope = boxGeo.clone()
const uv = slope.attributes.uv
for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i), uv.getX(i))
const reverse = slope.clone()
for (let i = 0; i < uv.count; i++) reverse.attributes.uv.setY(i, 1 - uv.getY(i))
function roof(
  f: T.Matrix4,
  base: number,
  w: number,
  d: number,
  h: number,
  tile: string,
  color: number,
  abbey = false,
) {
  const angle = Math.atan(h / (w / 2)),
    len = hypot(w / 2, h),
    th = w * 0.045
  for (const side of [-1, 1]) {
    const g = f.clone().multiply(frame(0, base, (side * d) / 2, side < 0 ? pi : 0))
    part(g, abbey ? 'wall' : 'plaster', abbey ? chalk : 0xffefd9, 0, 0, 0, w, h, 1, end)
    part(
      f,
      tile,
      color,
      side * w * 0.266,
      base + h * 0.47,
      0,
      len * 1.12,
      th,
      d + w * 0.17,
      side === 1 ? reverse : slope,
      -side * angle,
    )
    part(f, '', abbey ? umber : oak, side * w * 0.56, base - 0.057 * h, 0, th, th, d + w * 0.18)
    if (!abbey) {
      part(g, '', oak, 0, h * 0.46, 0.018, th * 0.6, h * 0.94, th * 0.4)
      part(g, '', oak, 0, h * 0.29, 0.012, w * 0.7, th * 0.7, th * 0.45)
      for (const k of [-1, 1]) {
        part(g, '', oak, k * w * 0.21, h * 0.26, 0.02, th * 0.5, h * 0.54, th * 0.54)
        part(g, '', oak, k * w * 0.265, h * 0.466, 0.044, len * 1.12, th * 1.03, th, boxGeo, -k * angle)
      }
    }
  }
  part(f, '', abbey ? 0x607389 : 0x563633, 0, base + h + 0.05, 0, th, th, d + w * 0.2)
}
export function house(x: number, y: number, z: number, s: number, a: number, blue = false, land = true) {
  const f = frame(x, y, z, a, s)
  const w = range(5.6, 7.4),
    d = range(5, 7.1),
    h = range(4.65, 5.5)
  const tint = rand() > 0.4 ? 0xf7eee6 : 0xe1ebed
  part(f, 'wall', umber, 0, -0.94, 0, w + 0.23, 2, d + 0.23)
  part(f, 'side', tint, 0, h * 0.5, 0, w, h, d)
  part(f, land && x > 0 ? 'country' : 'house', tint, 0, h * 0.5, d * 0.5, w - 0.045, h, 0.035)
  part(f, '', oak, 0, h - 0.08, 0, w + 0.19, 0.26, d + 0.2)
  part(f, '', oak, 0, h * 0.55, 0, w + 0.17, 0.14, d + 0.17)
  for (const i of [-1, 1])
    for (const j of [-1, 1]) part(f, '', oak, (i * w) / 2, h / 2, (j * d) / 2, 0.18, h, 0.18)
  roof(
    f,
    h,
    w,
    d,
    range(3.4, 5.15),
    blue ? 'blue' : land ? 'rust' : 'tile',
    blue ? 0xb7dbdd : rand() > 0.5 ? 0xd1a692 : 0xf4d9bd,
  )
  const chimneyX = -w * 0.31
  part(f, 'wall', 0xd1c4ad, chimneyX, h + 1.4, -d * 0.2, 0.81, 5.65, 0.84)
  part(f, '', oak, chimneyX, h + 4.11, -d * 0.2, 1, 0.25, 1)
  if (rand() < 0.52) {
    part(f, '', oak, -0.6, 2.84, d * 0.5 + 0.43, 3.2, 0.2, 1.23, boxGeo)
    for (const side of [-1, 1]) part(f, '', oak, -0.6 + side * 1.45, 1.42, d * 0.5 + 0.83, 0.14, 2.84, 0.14)
  }
  block(x, y, z, w * s * 0.565, s * 7.7)
  if (land) shade(x, z, s * w * 1.55, 0.93)
}
export function tower(f: T.Matrix4, r: number, h: number, top: number, teal = true) {
  part(f, 'wall', chalk, 0, h * 0.46, 0, r * 2, h * 1.08, r * 2, drum)
  for (const n of [0.15, 0.78, 0.97]) part(f, 'wall', umber, 0, h * n, 0, r * 2.23, 0.17 * r, r * 2.23, drum)
  part(f, 'abbey', 0xf6edde, 0, h * 0.886, 0, r * 2.04, 0.179 * h, r * 2.04, drum)
  part(
    f,
    teal ? 'blue' : 'tile',
    teal ? 0xbed9e2 : 0xdabca7,
    0,
    h + top / 2,
    0,
    r * 2.63,
    top,
    r * 2.63,
    spire,
  )
  part(f, '', gold, 0, h + top + 0.11, 0, r * 0.086, 1.6, r * 0.086)
}
function belfry(f: T.Matrix4) {
  part(f, 'wall', 0xf5f6ed, 0, 15, 0, 7.6, 31, 7.6)
  for (const y of [1, 4, 18, 25, 30, 31, 38])
    part(f, 'wall', y === 30 ? umber : chalk, 0, y, 0, 8.45, 0.62, 8.45)
  for (let i = 0; i < 4; i++) {
    const a = f.clone().multiply(frame(0, 0, 0, (i * pi) / 2))
    part(a, 'abbey', 0xfff9f5, 0, 22, 3.82, 5.3, 6, 0.16)
    part(a, 'abbey', 0xfff9f5, 0, 11, 3.83, 3.2, 6.9, 0.16)
    part(a, 'wall', chalk, 3.62, 18, 3.64, 0.98, 38, 0.98)
    part(a, 'wall', chalk, 3.64, 34, 0, 1, 7, 1)
    part(a, 'blue', 0xbbd7df, 3.62, 40, 3.64, 1.4, 4, 1.4, spire)
    part(a, 'wall', umber, 0, 37.3, 3.7, 7.7, 1.4, 0.68)
  }
  part(f, '', 0x856634, 0, 34.7, 0, 3.5, 3.1, 3.5, drum)
  part(f, 'blue', 0x8eb1c7, 0, 40, 0, 11, 4.5, 11, new T.CylinderGeometry(0.33, 0.5, 1, 8))
  part(f, 'blue', 0x8eb1c7, 0, 49.1, 0, 7.48, 15, 7.48, spire)
  part(f, '', gold, 0, 57.2, 0, 0.17, 4, 0.17)
  part(f, '', gold, 0, 58, 0, 1.78, 0.17, 0.17)
}
function cathedral() {
  const f = frame(CX, 24, CZ, -0.68)
  part(f, 'wall', umber, 0, 0.43, 0, 20, 1.3, 25.5)
  part(f, 'wall', chalk, 0, 8.5, 0, 13, 16, 23)
  part(f, 'wall', chalk, 0, 4.4, 0, 18, 8.3, 24)
  roof(f, 16.3, 13, 23, 10.5, 'blue', 0xa6bcc9, true)
  for (const j of [-1, 1]) {
    part(f, 'blue', 0x91a9bc, 7.5 * j, 10, 0, 5.8, 0.66, 25, boxGeo, -j * 0.68)
    for (let i = -2; i <= 2; i++) {
      part(f, 'abbey', chalk, 6.49 * j, 14.2, i * 4.5, 0.16, 4.52, 4.6)
      part(f, 'abbey', chalk, 9 * j, 5.1, i * 4.5, 0.16, 6.18, 4.6)
    }
    for (let i = -3; i <= 3; i++) {
      part(f, 'wall', chalk, j * 9, 4.72, i * 4, 1.08, 8.9, 1)
      part(f, 'wall', chalk, j * 7.9, 11.45, i * 4, 1.07, 6.2, 0.8, boxGeo, j * 0.43)
    }
    tower(f.clone().multiply(frame(7 * j, 0, 11)), 1.76, 15, 8)
  }
  belfry(f.clone().multiply(frame(0, 0, 10)))
  for (let i = -2; i <= 2; i++) {
    const p = new V(0, 0, i * 5).applyMatrix4(f)
    block(p.x, p.y, p.z, 9, 25)
  }
  shade(CX, CZ, 27, 0.94)
  // Split the front wall at the uphill road.
  for (let i = 0; i < 22; i++) {
    const a = ((i + 0.5) * pi) / 11
    if (i === 0 || i === 21 || i === 14 || i === 15) continue
    const x = CX + sin(a) * 26,
      z = CZ + cos(a) * 26
    const m = frame(x, 24, z, a)
    part(m, 'wall', chalk, 0, -1.5, 0, 7.65, 10, 1.75)
    part(m, 'wall', umber, 0, 3.4, 0, 7.7, 0.35, 1.99)
    for (let j = -2; j <= 2; j++) part(m, 'wall', chalk, j * 1.48, 3.94, 0, 0.8, 1.1, 1.76)
    for (const j of [-2, 0, 2]) block(x + j * 1.27 * cos(a), 23, z - j * 1.27 * sin(a), 1.59, 5)
    shade(x, z, 7, 0.64)
  }
  for (const i of [1, 4, 8, 11, 16, 18, 21]) {
    const a = (i * pi) / 11,
      x = CX + sin(a) * 26,
      z = CZ + cos(a) * 26
    tower(frame(x, 20, z, a), 2.38, 12, 6.4, i % 2 === 0)
    block(x, 21, z, 2.52, 12)
  }
  for (const i of [-1, 1]) modelAt('flag_blue', CX + i * 4.45, 24, -29, 4, i)
  for (const [x, z] of [
    [15, -50],
    [47, -60],
    [49, -49],
    [18, -68],
  ])
    house(x, 24, z, 0.74, range(-pi, pi), rand() > 0.5)
  modelAt('well_blue', 23, 24, -39, 5)
  modelAt('market_green', 43, 24, -39, 6, -0.4)
}
export function villages() {
  cathedral()
  for (const [x, z, s, a, b] of [
    [-18, 64, 0.8, 1.16, 0],
    [19, 60, 0.95, -0.04, 0],
    [27, 53, 0.73, -0.94, 1],
    [-31, 49, 0.72, 0.34, 1],
    [-13, 11, 0.8, 0.43, 0],
    [-21, 8, 1.02, 1, 1],
    [14, -6, 0.72, 0.54, 0],
    [5, -11, 0.86, 1.2, 1],
    [58, -19, 0.97, -0.4, 0],
    [69, -18, 1.08, -0.96, 0],
    [52, -11, 0.64, -0.76, 1],
    [7, -25, 0.84, 0.18, 0],
    [-6, -36, 0.92, 0.77, 0],
    [62, -49, 0.93, 0, 1],
    [29, 107, 1.24, -1.9, 1],
    [18, 111, 0.96, 2.8, 0],
    [-17, 127, 1, 2.5, 1],
    [-25, 120, 0.76, 2.67, 0],
    [-59, 64, 0.87, 0.93, 0],
    [-46, 66, 1, 0.77, 0],
    [-54, 78, 0.88, 2.97, 1],
  ]) {
    house(x, height(x, z) - 0.13, z, s, a, !!b)
  }
  for (let i = 0; i < 65; i++) {
    const x = range(-211, 171),
      z = range(-247, 149)
    if ((z > -95 && abs(x) < 82) || hypot(x + 154, z + 209) < 81) continue
    house(x, height(x, z) - 0.5, z, range(0.66, 1.35), rand() * pi, rand() < 0.47)
  }
  const decor: [string, number, number, number, number][] = [
    ['windmill_red', -21, 14, 9, 0.32],
    ['windmill_red', 82, 43, 13, -0.5],
    ['windmill_red', -52, 105, 9, 1],
    ['wheelbarrow', -10, 66, 4, 0.7],
    ['crate_A_big', -11.4, 66, 3, 0.4],
    ['barrel', -11, 65, 4, 0.4],
    ['sack', -10.3, 65, 4, 0.4],
    ['well_blue', -8, 16, 5, 0.9],
    ['blacksmith_blue', -4, -19, 8, 0.8],
    ['market_green', -17, 17, 7, -0.2],
    ['tavern_red', -26, -2, 9, 0.4],
    ['church_blue', -60, 69, 9, 0.6],
    ['castle_blue', 170, -241, 10, 1.1],
    ['barracks_blue', -218, 82, 9, 0.3],
    ['tower_A_red', -91, 43, 5, 0.2],
    ['home_A_green', -45, 15, 9, 0.5],
    ['tower_B_blue', 164, 80, 6, 0.2],
  ]
  for (const [key, x, z, s, a] of decor) {
    const y = height(x, z) - 0.09
    modelAt(key, x, y, z, s, a)
    shade(x, z, s * 0.94, 0.83)
    block(x, y, z, s * (s > 6 ? 0.42 : 0.15), s)
  }
  // Split-rail fences follow the bends in the lane.
  for (const [start, stop, side, offset] of [
    [99, 68, 1, 2.5],
    [60, 28, -1, 2.85],
    [28, -4, 1, 3.7],
    [138, 110, -1, 2.5],
    [43, 18, 1, 18],
  ]) {
    let prev: T.Vector3 | undefined
    for (let z = start; z >= stop; z -= 2.4) {
      const x = road(z) + side * (offset + range(-0.08, 0.08)),
        y = height(x, z)
      const p = new V(x, y, z)
      part(
        frame(x, y, z, range(-0.25, 0.25)),
        'wood',
        0xb0947b,
        0,
        0.49,
        0,
        0.17,
        range(1.2, 1.5),
        0.17,
        boxGeo,
        range(-0.12, 0.12),
      )
      if (prev) {
        for (const k of [0.39, 0.94])
          beam(
            prev.clone().add(new V(0, k, 0)),
            p.clone().add(new V(0, k, 0)),
            0.094,
            0.128,
            'wood',
            0xc4a58a,
          )
      }
      prev = p
      shade(x, z, 0.7)
    }
  }
}
