import * as T from 'three'
import {
  abs,
  cos,
  sin,
  exp,
  hypot,
  max,
  min,
  noise,
  pow,
  smoothstep,
  lerp,
  scene,
  V,
  TX,
  TZ,
  CX,
  CZ,
  texture,
  shades,
  clock,
  dusk,
  pi,
} from './world'

// The road, crops, foot controller and mesh share a height field.
export function road(z: number) {
  const t = 90 - z
  return (
    lerp(-1.28 * sin(t * 0.19) - 3.2 * sin(t * 0.075) + 0.083 * t, 32, smoothstep(t, 65, 116)) +
    6.2 * sin((t - 50) * 0.106) * smoothstep(t, 32, 67) * (1 - smoothstep(t, 85, 116))
  )
}
export function height(x: number, z: number) {
  const d = hypot(x - CX, z - CZ),
    l = hypot(x - TX, z - TZ)
  const wide = smoothstep(hypot(x, z - 53), 22, 200)
  const hills = 1.6 * sin(x * 0.045 + z * 0.022) + 1.5 * cos(z * 0.056) + noise(x * 0.018, z * 0.018) * 1.35
  const valley =
    hills * (0.38 + 0.52 * wide) +
    wide * (7 * noise(x * 0.007, z * 0.007) + 2.3 * noise(x * 0.024, z * 0.024))
  const hill = 21 * exp(-pow(d / 70, 2))
  const base = lerp(24, hill + valley, smoothstep(d, 24, 61))
  const wild = smoothstep(max(abs(x + 50), abs(z + 65)), 241, 423)
  return (
    lerp(10, base, smoothstep(l, 58, 136)) +
    wild * (19 + 32 * noise(0.009 * x, 0.009 * z) + 7 * noise(0.035 * x, 0.035 * z))
  )
}
export function pathDist(x: number, z: number) {
  return z < -52 || z > 158 ? 1000 : abs(x - road(z))
}
export function field(x: number, z: number) {
  const d = pathDist(x, z)
  if (z < -14 || z > 136 || d < 1.55 || d > 65) return 0
  const n = noise(x * 0.055, z * 0.07)
  const open = smoothstep(z, 20, 50)
  return (
    smoothstep(d, 1.55, 2.25) *
    smoothstep(65 - d, 0, 24) *
    smoothstep(z, -14, 8) *
    smoothstep(136 - z, 0, 30) *
    smoothstep(n + open * 1.68 + 0.16 * sin(x * 0.5), -0.07, 0.38)
  )
}
export function ground() {
  const size = 1536,
    world = 768
  const ao = new Uint8Array(size * size).fill(255)
  for (const { x, z, r, a } of shades) {
    const cx = (x / world + 0.5) * size,
      cz = (z / world + 0.5) * size,
      s = (size / world) * r
    for (let i = max(0, Math.floor(cx - s)); i < min(cx + s, size); i++) {
      for (let j = max(0, Math.floor(cz - s)); j < min(cz + s, size); j++) {
        const d = ((i - cx) ** 2 + (j - cz) ** 2) / (s * s)
        if (d < 1) ao[i + j * size] *= 1 - a * (1 - d) ** 2
      }
    }
  }
  const shadowMap = new T.DataTexture(ao, size, size, T.RedFormat)
  shadowMap.needsUpdate = true
  shadowMap.magFilter = T.LinearFilter
  const surface = new T.MeshLambertMaterial()
  surface.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      meadow: { value: texture.meadow },
      track: { value: texture.grass },
      pebbles: { value: texture.trail },
      pavers: { value: texture.cobble },
      shadeTex: { value: shadowMap },
    })
    shader.vertexShader =
      'attribute vec3 blend; varying vec3 vMix; varying vec2 land;\n' +
      shader.vertexShader.replace(
        '#include <begin_vertex>',
        '#include <begin_vertex>\n vMix = blend; land = position.xz;',
      )
    shader.fragmentShader =
      'varying vec3 vMix; varying vec2 land; uniform sampler2D meadow,track,pebbles,pavers,shadeTex;\n' +
      shader.fragmentShader.replace(
        '#include <map_fragment>',
        `
    vec3 grass=texture2D(meadow,land*.135).rgb;
    vec3 dirt=texture2D(track,land*.28).rgb;
    float stones=texture2D(pebbles,land*.32).r;
    float moor=texture2D(meadow,land*.022).g;
    float p=vMix.x+(dirt.g-.19)*1.85+(stones-.3)*.45;
    float path=1.-smoothstep(.91,1.47,p);
    float center=(1.-smoothstep(.03,.25,p))*.56;
    vec3 sunGrass=mix(vec3(.11,.21,.032),vec3(.46,.56,.13),smoothstep(.08,.31,moor+.35*grass.g));
    sunGrass*=.4+grass.g*2.9+dirt.g*.72;
    sunGrass=mix(sunGrass,vec3(.63,.38,.065)*(.5+grass.g*2.3),vMix.y);
    vec3 pathway=mix(dirt*vec3(1.7,1.55,1.28)*(.55+2.*stones),sunGrass,center);
    vec3 col=mix(sunGrass,pathway,path);
    col=mix(col,texture2D(pavers,land*.25).rgb*1.48,vMix.z);
    float shade=texture2D(shadeTex,land/768.+.5).r;
    diffuseColor.rgb=col*mix(vec3(.07,.12,.18),vec3(1.),shade);`,
      )
  }
  // Closely spaced vertices along the meadow. Shared seam at patch borders.
  function patch(x0: number, z0: number, x1: number, z1: number, nx: number, nz: number) {
    const g = new T.PlaneGeometry(x1 - x0, z1 - z0, nx, nz)
    g.rotateX(-pi / 2).translate((x1 + x0) / 2, 0, (z1 + z0) / 2)
    const pos = g.attributes.position,
      weights = []
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i),
        z = pos.getZ(i),
        d = pathDist(x, z)
      pos.setY(i, height(x, z))
      const square = max(abs(x - CX) - 14, abs(z - CZ) - 14)
      const court = 1 - smoothstep(square + noise(x * 0.4, z * 0.4), -1, 2)
      weights.push(
        min(d, 6),
        field(x, z),
        max(court, (1 - smoothstep(d, 1.65, 2.5)) * (1 - smoothstep(z, -36, -27))),
      )
    }
    g.setAttribute('blend', new T.Float32BufferAttribute(weights, 3))
    g.computeVertexNormals()
    const m = new T.Mesh(g, surface)
    m.receiveShadow = true
    scene.add(m)
  }
  const columns = [
    [-490, -78, 128],
    [-78, 92, 262],
    [92, 490, 128],
  ]
  const rows = [
    [-508, -98, 136],
    [-98, 155, 390],
    [155, 480, 108],
  ]
  for (const [x0, x1, nx] of columns) for (const [z0, z1, nz] of rows) patch(x0, z0, x1, z1, nx, nz)
  // Distant alpine ridges
  for (let j = 0; j < 3; j++) {
    const g = new T.PlaneGeometry(1, 1, 540, 30),
      p = g.attributes.position,
      cols = []
    for (let i = 0; i < p.count; i++) {
      const a = (p.getX(i) + 0.5) * pi * 2,
        v = p.getY(i) + 0.5
      const radius = 345 + 160 * j + v * 150,
        x = cos(a) * radius,
        z = sin(a) * radius
      const ridge =
        noise(x * 0.004, z * 0.004) * 26 +
        abs(noise(x * 0.012, z * 0.012)) * 13 +
        noise(x * 0.05, z * 0.05) * 4 +
        noise(x * 0.12, z * 0.12) * 2
      const y = -54 + v * (85 + 26 * j + ridge)
      p.setXYZ(i, x - 52, y, z - 80)
      const c = new T.Color(0x7296b3).lerp(
        new T.Color(0xfbfdff),
        smoothstep(y + noise(x * 0.05, z * 0.05) * 15, 114, 147),
      )
      cols.push(c.r, c.g, c.b)
    }
    g.setAttribute('color', new T.Float32BufferAttribute(cols, 3))
    g.computeVertexNormals()
    scene.add(new T.Mesh(g, new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide })))
  }
}
export function atmosphere() {
  const sky = new T.Mesh(
    new T.SphereGeometry(1080, 52, 36),
    new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: { panorama: { value: texture.sky }, time: clock, evening: dusk },
      vertexShader: `varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 dir; uniform sampler2D panorama; uniform float time,evening;
  void main(){
    vec3 v=normalize(dir);
    float a=atan(v.x,-v.z)/3.14159265+.33+time*.00028;
    float h=asin(clamp(v.y,-1.,1.));
    float u=1.-abs(fract(a*.5)*2.-1.);
    vec3 p=texture2D(panorama,vec2(u,(h+.12)/1.09)).rgb;
    p=mix(p,vec3(.028,.105,.28),smoothstep(.75,1.4,h));
    p=mix(vec3(.69,.83,.94),p,smoothstep(-.21,.13,h));
    float lum=dot(p,vec3(.3,.55,.15));
    vec3 twilight=mix(vec3(.04,.06,.20),vec3(1.,.57,.23),pow(lum,.72)) + vec3(.38,.13,.08)*(1.-smoothstep(0.,.6,h));
    vec3 sun=normalize(mix(vec3(-.89,.87,.43),vec3(-.59,.22,-.83),evening));
    float d=max(dot(v,sun),0.);
    p=mix(p,twilight,evening)+vec3(1.,.73,.37)*(.46*pow(d,9.)+1.8*pow(d,560.)+4.*smoothstep(.9996,.99985,d));
    gl_FragColor=vec4(p,1.);
    #include <colorspace_fragment>
  }`,
    }),
  )
  sky.renderOrder = -100
  sky.frustumCulled = false
  sky.onBeforeRender = (_, __, camera) => {
    sky.position.copy(camera.position)
    sky.updateMatrixWorld()
  }
  scene.add(sky)
  const sun = new T.DirectionalLight(0xfff1ce, 3.0),
    ambient = new T.HemisphereLight(0xe0f1ff, 0xa3a9bc, 1.65)
  scene.add(ambient, sun, sun.target)
  const fog = (scene.fog = new T.FogExp2(0xbcd7e9, 0.00205))
  sun.castShadow = true
  const c = sun.shadow.camera
  Object.assign(c, { left: -85, right: 85, top: 85, bottom: -85, near: 1, far: 520 })
  c.updateProjectionMatrix()
  sun.shadow.mapSize.set(2048, 2048)
  sun.shadow.normalBias = 0.072
  sun.shadow.bias = -0.00014
  sun.shadow.autoUpdate = false
  sun.shadow.needsUpdate = true
  const center = new V(1000, 0, 0)
  let old = -1
  return (camera: T.Camera) => {
    const t = dusk.value
    const pos = camera.getWorldDirection(new V()).multiplyScalar(36).add(camera.position)
    if (center.distanceTo(pos) > 19 || abs(old - t) > 0.02 || (t !== old && (t === 1 || t === 0))) {
      old = t
      center.copy(pos)
      sun.target.position.copy(center)
      sun.position
        .copy(center)
        .addScaledVector(new V(-0.89, 0.87, 0.43).lerp(new V(-0.59, 0.22, -0.83), t).normalize(), 260)
      sun.color.setHex(0xffeed1).lerp(new T.Color(0xff9943), t)
      sun.intensity = lerp(4.1, 3.86, t)
      ambient.color.setHex(0xd6e7ff).lerp(new T.Color(0x9ca0ea), t)
      ambient.intensity = lerp(1.46, 1.15, t)
      fog.color.setHex(0xb3d2ed).lerp(new T.Color(0xfcb997), t)
      sun.shadow.needsUpdate = true
    }
  }
}
