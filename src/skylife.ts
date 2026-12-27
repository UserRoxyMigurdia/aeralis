import * as T from 'three'
import { TX, TZ, clock, scene, dusk, update, cos, sin, range, texture, gltf, pi, smoothstep } from './world'
import { clone } from 'three/addons/utils/SkeletonUtils.js'

export function skylife(camera: T.Camera) {
  const sunTint = new T.Color(0xffb177)
  for (let i = 0; i < 79; i++) {
    const near = i < 23,
      a = i * 2.39996,
      width = near ? range(22, 68) : range(106, 271)
    const r = near ? range(45, 105) : range(290, 510)
    const y = near ? range(32, 193) : range(21, 89)
    const alpha = near ? range(0.34, 0.6) : range(0.48, 0.97)
    const m = new T.SpriteMaterial({
      map: texture.cloud,
      transparent: true,
      opacity: alpha,
      depthWrite: false,
      fog: false,
    })
    const cloud = new T.Sprite(m)
    cloud.position.set((near ? TX : -50) + cos(a) * r, y, (near ? TZ : -88) + sin(a) * r)
    const x = cloud.position.x
    cloud.scale.set(width, width * (near ? range(0.25, 0.42) : range(0.28, 0.54)), 1)
    scene.add(cloud)
    update.push((t) => {
      cloud.position.x = x + sin(t * 0.018 + i) * 24
      m.color.set(0xffffff).lerp(sunTint, dusk.value * 0.72)
      m.opacity = alpha * smoothstep(camera.position.distanceTo(cloud.position), width * 0.18, width * 1.3)
    })
  }
  const dragon = gltf.sun
  for (let i = 0; i < 3; i++) {
    const model = clone(dragon.scene),
      o = new T.Group()
    scene.add(o)
    o.add(model)
    model.scale.setScalar([1.56, 1.32, 1.04][i])
    const mixer = new T.AnimationMixer(model)
    mixer.clipAction(dragon.animations[0]).play()
    mixer.setTime(i * 0.39)
    const r = [110, 86, 108][i]
    update.push((t, dt) => {
      const a = t * (0.109 + 0.011 * i) + [0.62, 2.34, 5.41][i]
      o.position.set(TX + sin(a) * r, [87, 58, 154][i] + sin(a * 2 + i) * 9, TZ + cos(a) * r)
      o.rotation.set(-0.14 * cos(a * 2 + i), pi / 2 + a, 0.22 * sin(a) - 0.21, 'YXZ')
      mixer.update(dt * 0.66)
    })
  }
  const seeds = new T.BufferGeometry()
  const coords = [] as number[]
  for (let i = 0; i < 500; i++) coords.push(range(-24, 24), range(-14, 14), range(-24, 24))
  seeds.setAttribute('position', new T.Float32BufferAttribute(coords, 3))
  const dust = new T.Points(
    seeds,
    new T.ShaderMaterial({
      uniforms: { time: clock },
      depthWrite: false,
      transparent: true,
      blending: T.AdditiveBlending,
      vertexShader: `uniform float time;varying float brightness;
   void main(){
     vec3 p=position+vec3(.82*time,.25*time+sin(time*.83+position.x),cos(time*.6+position.z));
     vec3 bounds=vec3(48.,28.,48.);
     vec3 delta=mod(p-cameraPosition+.5*bounds,bounds)-.5*bounds;
     vec4 mv=viewMatrix*vec4(delta+cameraPosition,1.);
     float d=length(delta);
     brightness=(1.-smoothstep(8.,21.,d))*(.48+.33*sin(position.z+time*1.4));
     gl_Position=projectionMatrix*mv;
     gl_PointSize=clamp(32./d,1.,5.);
   }`,
      fragmentShader: `varying float brightness;
    void main(){gl_FragColor=vec4(1.,.88,.5,brightness*(1.-smoothstep(.1,.5,length(gl_PointCoord-.5))));}`,
    }),
  )
  dust.frustumCulled = false
  scene.add(dust)
}
