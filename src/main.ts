import './style.css'
import { BloomEffect, EffectComposer, EffectPass, RenderPass } from 'postprocessing'
import * as T from 'three'
import { blockers, scene, loadAssets, flush, clock, update } from './world'
import { ground, atmosphere } from './land'
import { forestSetup, plant, nature } from './flora'
import { villages } from './village'
import { treeCity } from './city'
import { details } from './details'
import { skylife } from './skylife'
import { controls } from './travel'

async function start() {
  const renderer = new T.WebGLRenderer({
    antialias: false,
    powerPreference: 'high-performance',
    alpha: false,
  })
  const camera = new T.PerspectiveCamera(62, 1, 0.12, 1560)
  const canvas = renderer.domElement
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  document.body.prepend(canvas)
  const composer = new EffectComposer(renderer, {
    multisampling: Math.min(4, renderer.capabilities.maxSamples),
    frameBufferType: renderer.extensions.has('EXT_color_buffer_float') ? T.HalfFloatType : T.UnsignedByteType,
  })
  composer.addPass(new RenderPass(scene, camera))
  const bloom = new BloomEffect({
    mipmapBlur: true,
    luminanceThreshold: 0.8,
    luminanceSmoothing: 0.3,
    radius: 0.65,
    intensity: 0.24,
  })
  composer.addPass(new EffectPass(camera, bloom))
  const fit = () => {
    camera.aspect = innerWidth / innerHeight
    camera.fov = camera.aspect < 1 ? 76 : 61
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5, Math.sqrt(2550000 / (innerWidth * innerHeight))))
    composer.setSize(innerWidth, innerHeight)
  }
  addEventListener('resize', fit)
  fit()
  const meter = document.querySelector('progress')!
  await loadAssets((n) => (meter.value = n * 0.74))
  forestSetup()
  villages()
  treeCity(plant)
  nature()
  details()
  flush()
  meter.value = 0.84
  await new Promise((resolve) => setTimeout(resolve, 10))
  ground()
  skylife(camera)
  const light = atmosphere()
  const move = controls(camera, canvas)
  meter.value = 0.95
  let last = 0
  function animate(now: number) {
    const dt = Math.min(0.075, Math.max(0, (now - last) / 1000))
    last = now
    clock.value += dt
    move(dt)
    light(camera)
    update.forEach((fn) => fn(clock.value, dt))
    composer.render(dt)
  }
  animate(performance.now())
  meter.value = 1
  if (import.meta.env.DEV) Object.assign(window, { blockers, camera, renderer, scene })
  renderer.setAnimationLoop(animate)
  requestAnimationFrame(() => document.body.classList.add('ready'))
}
start().catch((e) => {
  console.error(e)
  document.querySelector('#message')!.textContent = '未能载入世界，请使用开启硬件加速的 Chrome 或 Edge 重试。'
})
