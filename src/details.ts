import * as T from 'three'
import {
  CX,
  CZ,
  scene,
  frame,
  part,
  instance,
  boxGeo,
  cos,
  sin,
  pi,
  drum,
  spire,
  dusk,
  mat,
  texture,
  update,
  V,
  range,
  rand,
  modelAt,
} from './world'
import { height, road } from './land'
import { spiral } from './city'
import { plant } from './flora'

const bronze = 0x66442d,
  brass = 0xe2ad58
function bells() {
  // The tower's four clock faces share their housings and markers.
  const tower = frame(CX, 24, CZ, -0.68).multiply(frame(0, 0, 10))
  const dial = new T.CircleGeometry(1, 36)
  const rim = new T.TorusGeometry(1, 0.055, 5, 36)
  for (let i = 0; i < 4; i++) {
    const face = tower
      .clone()
      .multiply(frame(0, 0, 0, (pi * i) / 2))
      .multiply(frame(0, 27.85, 3.853))
    part(face, '', 0x29394a, 0, 0, 0, 1.91, 1.91, 1, dial)
    part(face, '', brass, 0, 0, 0, 1.9, 1.9, 1, rim)
    part(face, '', brass, 0, 0, 0.025, 1.51, 1.51, 0.59, rim)
    for (let j = 0; j < 12; j++) {
      const a = (pi * j) / 6
      part(face, '', brass, 1.69 * sin(a), 1.69 * cos(a), 0.031, 0.095, 0.22, 0.08, boxGeo, -a)
    }
    for (const [a, l] of [
      [0.8, 1.08],
      [-0.52, 1.48],
    ])
      part(face, '', 0xffdf9e, (sin(a) * l) / 2, (cos(a) * l) / 2, 0.06, 0.12, l, 0.12, boxGeo, -a)
    part(face, '', brass, 0, 0, 0.14, 0.16, 0.16, 1, dial)
  }
  const arch = new T.Shape()
  arch.moveTo(-1.71, 0)
  arch.lineTo(1.71, 0)
  arch.lineTo(1.71, 3.35)
  arch.bezierCurveTo(1.71, 4.46, 0.9, 5, 0, 5.6)
  arch.bezierCurveTo(-0.9, 5, -1.71, 4.46, -1.71, 3.35)
  const door = new T.ShapeGeometry(arch)
  const uv = door.attributes.uv
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3, uv.getY(i) / 5)
  const entry = tower.clone().multiply(frame(0, 0.04, 3.86))
  part(entry, 'wood', 0x563826, 0, 0, 0, 1, 1, 1, door)
  part(entry, '', 0x2f2721, 0, 2.81, 0.04, 0.12, 5.6, 0.05)
  for (const k of [-1, 1]) {
    for (const h of [1.2, 2.85]) part(entry, '', bronze, k * 0.85, h, 0.05, 1.6, 0.15, 0.09)
    part(entry, '', brass, k * 0.25, 1.91, 0.11, 0.13, 0.13, 0.09, rim)
    part(entry, 'wall', 0xfff9ea, k * 1.93, 1.88, 0, 0.51, 3.77, 0.58, drum)
    for (let j = 0; j < 11; j++) {
      const a = (j / 10) * 1.3
      part(
        entry,
        'wall',
        0xfff7df,
        k * (1.88 - 2.42 * (1 - cos(a))),
        3.42 + 2.42 * sin(a),
        0,
        0.51,
        0.32,
        0.48,
        boxGeo,
        a * k,
      )
    }
  }
  const abbey = frame(CX, 24, CZ, -0.68)
  for (let i = 0; i < 12; i++) {
    const side = i % 2 === 0 ? -1 : 1
    const start = range(-11, 9),
      h = range(2, 9)
    for (let j = 0; j < h; j += 0.67) {
      const p = new V(side * 9.1, j, start + 0.36 * sin(j * 1.22)).applyMatrix4(abbey)
      plant(p.x, p.y, p.z, range(0.92, 2.32) * (1 - (0.5 * j) / h), 2)
    }
  }
}
export function details() {
  bells()
  const lit = new T.MeshBasicMaterial()
  const panes = new T.CylinderGeometry(0.19, 0.158, 0.43, 6)
  const post = (f: T.Matrix4) => {
    const b = 0x39393c
    part(f, '', b, 0, 1.31, 0, 0.11, 2.69, 0.11, drum)
    part(f, '', b, 0, 0.34, 0, 0.21, 0.8, 0.21, drum)
    for (const y of [0.69, 2.33, 2.69]) part(f, '', brass, 0, y, 0, 0.16, 0.09, 0.16, drum)
    part(f, '', b, 0.22, 2.55, 0, 0.94, 0.08, 0.1)
    part(f, '', b, 0.49, 2.29, 0, 0.04, 0.6, 0.04)
    part(f, '', b, 0.49, 2.3, 0, 0.62, 0.31, 0.62, spire)
    instance(panes, lit, f.clone().multiply(frame(0.49, 1.93, 0)))
    for (let j = 0; j < 4; j++) {
      const a = (j * pi) / 2
      part(f, '', b, 0.49 + sin(a) * 0.178, 1.93, cos(a) * 0.178, 0.027, 0.44, 0.027)
    }
    part(f, '', b, 0.49, 1.68, 0, 0.42, 0.09, 0.42, drum)
  }
  const flower = new T.MeshLambertMaterial({ map: texture.flowers, alphaTest: 0.34, side: T.DoubleSide })
  const strip = new T.PlaneGeometry(1, 1).translate(0, 0.48, 0)
  for (let u = 0.024; u < 8.18; u += 0.01) {
    const a = u * pi * 2 - 0.86
    const p = spiral(u, 6.02)
    if (Math.round(u * 100) % 10 === 2) post(frame(p.x, p.y, p.z, a + pi / 2))
    for (let j = 0; j < 3; j++) {
      const q = spiral(u + j * 0.0025, j === 0 ? 0.77 : 5.67)
      const b = frame(q.x, q.y - 0.04, q.z, a + range(-1, 1), range(0.38, 0.78)).scale(new V(2.4, 1, 1))
      instance(strip, flower, b, 0xffffff, false)
    }
    if (Math.round(u * 100) % 20 === 4) {
      const q = spiral(u, 0.25)
      modelAt(rand() > 0.5 ? 'barrel' : 'sack', q.x, q.y, q.z, 2.65, a)
    }
  }
  for (const z of [46, 19, 2, -12, -25, -33]) {
    const x = road(z) + (z % 2 === 0 ? 1 : -1) * 2.12
    post(frame(x, height(x, z), z, z % 2 === 0 ? pi : 0))
  }
  update.push(() => {
    const evening = dusk.value
    lit.color.setRGB(0.87 + evening * 4.7, 0.7 + evening * 1.31, 0.38 - 0.1 * evening)
  })
  // Warm light behind upper storey windows at dusk.
  for (const key of ['side', 'country', 'house']) {
    const m = mat(key)
    const offset = key === 'house' ? '.31,.748' : key === 'side' ? '.234,.756' : '.268,.722'
    m.customProgramCacheKey = () => key
    m.onBeforeCompile = (shader) => {
      shader.uniforms.dusk = dusk
      shader.fragmentShader =
        'uniform float dusk;\n' +
        shader.fragmentShader.replace(
          '#include <emissivemap_fragment>',
          `
     #include <emissivemap_fragment>
     vec2 off=abs(vMapUv.xx-vec2(${offset}));
     float glass=smoothstep(0.,.013,.072-min(off.x,off.y))*smoothstep(0.,.022,.095-abs(vMapUv.y-.766));
     totalEmissiveRadiance+=glass*dusk*dusk*vec3(1.45,.58,.115)*(.27+diffuseColor.r*4.);
    `,
        )
    }
  }
  scene.updateMatrixWorld()
}
