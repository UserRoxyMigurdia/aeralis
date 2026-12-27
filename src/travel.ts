import * as T from 'three'
import { gsap } from 'gsap'
import {
  createIcons,
  Volume2,
  VolumeX,
  Sun,
  Sunset,
  Maximize,
  Minimize,
  CircleHelp,
  Compass,
  X,
  Feather,
  Footprints,
  Play,
  Pause,
  Mouse,
  Church,
  Wheat,
  Trees,
  Castle,
  Cloud,
} from 'lucide'
import { V, TX, TZ, resource, clamp, pi, sin, blockers, dusk, hypot, max, lerp } from './world'
import { height } from './land'
import { cityFloor, spiral } from './city'

const $ = (id: string) => document.getElementById(id)!
const icons = {
  Volume2,
  VolumeX,
  Sun,
  Sunset,
  Maximize,
  Minimize,
  CircleHelp,
  Compass,
  X,
  Feather,
  Footprints,
  Play,
  Pause,
  Mouse,
  Church,
  Wheat,
  Trees,
  Castle,
  Cloud,
}
const draw = () => createIcons({ icons, attrs: { 'stroke-width': 1.6 } })
const icon = (s: string) => '<i data-lucide="' + s + '"></i>'
const eye = 1.88
const landing = spiral(4.22, 3.2)
const spots = [
  {
    name: '麦风原野',
    en: 'WINDSONG FIELDS',
    ic: 'wheat',
    p: new V(0.12, height(0.12, 90) + eye, 90),
    aim: new V(-4, 16, -55),
    fly: false,
  },
  {
    name: '白石钟楼',
    en: 'IVORY BELFRY',
    ic: 'church',
    p: new V(52, 41, 31),
    aim: new V(23, 42, -53),
    fly: true,
  },
  {
    name: '世界树城',
    en: 'THE ELDER TREE',
    ic: 'trees',
    p: new V(TX + 55, 44, TZ + 153),
    aim: new V(TX, 111, TZ),
    fly: true,
  },
  {
    name: '环枝长街',
    en: 'BOUGH WALK',
    ic: 'castle',
    p: landing.clone().add(new V(0, eye, 0)),
    aim: spiral(4.265, 4.3).add(new V(0, eye + 0.5, 0)),
    fly: false,
  },
  {
    name: '云端花冠',
    en: 'CROWN OF CLOUDS',
    ic: 'cloud',
    p: new V(-280, 253, -108),
    aim: new V(-105, 139, -134),
    fly: true,
  },
]
function spline(points: number[][]) {
  return new T.CatmullRomCurve3(
    points.map(([x, y, z]) => new V(x, y, z)),
    true,
  )
}
export const trip = spline([
  [0, 4, 90],
  [-4, 7, 56],
  [-2, 12, 22],
  [23, 27, 2],
  [66, 48, -23],
  [73, 70, -81],
  [2, 72, -107],
  [-68, 48, -80],
  [-156, 33, -78],
  [-250, 64, -143],
  [-274, 127, -235],
  [-188, 184, -369],
  [-12, 236, -326],
  [27, 170, -165],
  [-49, 91, -37],
  [-77, 51, 84],
  [-26, 21, 143],
])
const gaze = spline([
  [0, 15, -24],
  [8, 19, -18],
  [27, 33, -55],
  [30, 46, -53],
  [25, 55, -56],
  [3, 55, -74],
  [-145, 73, -213],
  [-165, 95, -190],
  [-154, 103, -209],
  [-154, 118, -209],
  [-154, 147, -209],
  [-154, 173, -209],
  [-164, 147, -183],
  [-150, 89, -203],
  [-87, 38, -140],
  [-8, 14, -30],
  [1, 5, 55],
])

export function controls(camera: T.PerspectiveCamera, canvas: HTMLCanvasElement) {
  const keys = new Set<string>(),
    pos = camera.position
  const help = document.querySelector('dialog')!
  const sound = new Audio(resource(import.meta.env.BASE_URL + 'world/breeze.mp3'))
  sound.loop = true
  sound.volume = 0.56
  let fly = false,
    playing = false,
    travelTime = 0,
    slot = -1,
    vel = 0,
    yaw = 0,
    pitch = 0,
    bob = 0,
    busy = false,
    evening = false
  const stick = new T.Vector2()
  const angle = () => {
    const dir = camera.getWorldDirection(new V())
    yaw = Math.atan2(-dir.x, -dir.z)
    pitch = Math.asin(dir.y)
  }
  function button(id: string, sym: string, text = '', title = '') {
    const el = $(id)
    el.innerHTML = icon(sym) + text
    if (title) el.title = title
    el.setAttribute('aria-label', el.title)
    draw()
  }
  function setFlight(b: boolean) {
    fly = b
    vel = 0
    document.body.classList.toggle('flying', fly)
    button('fly', fly ? 'footprints' : 'feather', fly ? '切回步行' : '自由飞行')
    $('action').innerHTML = fly ? '<b>空格 / Q</b> 升降' : '<b>Shift</b> 加速'
  }
  function show(i: number) {
    if (i === slot) return
    slot = i
    $('place').textContent = spots[i].name
    $('english').textContent = spots[i].en
    Array.from($('spots').children).forEach((el, k) => {
      el.classList.toggle('active', i === k)
      el.setAttribute('aria-pressed', String(i === k))
    })
  }
  function stop() {
    if (!playing) return
    playing = false
    angle()
    button('tour', 'play', '自动游览')
  }
  function cut(fn: () => void) {
    if (busy) return
    busy = true
    gsap.to('#fade', {
      opacity: 1,
      duration: 0.23,
      onComplete: () => {
        fn()
        busy = false
        gsap.to('#fade', { opacity: 0, duration: 0.48 })
      },
    })
  }
  function waypoint(i: number) {
    stop()
    const s = spots[i]
    pos.copy(s.p)
    camera.lookAt(s.aim)
    angle()
    show(i)
    setFlight(s.fly)
    camera.fov = innerWidth < innerHeight ? 76 : i === 2 ? 76 : i === 1 ? 62 : 61
    camera.updateProjectionMatrix()
  }
  spots.forEach((s, i) => {
    const b = document.createElement('button')
    b.title = s.name + ' · ' + (i + 1)
    b.innerHTML = icon(s.ic) + '<span>' + s.name + '</span>'
    b.onclick = () => cut(() => waypoint(i))
    $('spots').appendChild(b)
  })
  $('fly').onclick = () => {
    stop()
    setFlight(!fly)
    if (fly) pos.y += 0.75
  }
  $('tour').onclick = () => {
    if (playing) {
      stop()
      return
    }
    cut(() => {
      playing = true
      travelTime = 0
      setFlight(true)
      button('tour', 'pause', '结束游览')
      camera.fov = innerWidth < innerHeight ? 76 : 64
      camera.updateProjectionMatrix()
    })
  }
  $('music').onclick = async () => {
    if (sound.paused) await sound.play()
    else sound.pause()
    button(
      'music',
      sound.paused ? 'volume-x' : 'volume-2',
      '',
      sound.paused ? '开启环境声 · M' : '关闭环境声 · M',
    )
  }
  $('sun').onclick = () => {
    evening = !evening
    gsap.to(dusk, { value: +evening, duration: 1.65, overwrite: true, ease: 'sine.inOut' })
    button('sun', evening ? 'sunset' : 'sun', '', evening ? '切换至白昼 · T' : '切换至黄昏 · T')
  }
  $('full').onclick = () =>
    document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
  document.onfullscreenchange = () =>
    button(
      'full',
      document.fullscreenElement ? 'minimize' : 'maximize',
      '',
      document.fullscreenElement ? '退出全屏' : '全屏',
    )
  $('info').onclick = () => {
    keys.clear()
    help.showModal()
  }
  $('close').onclick = $('resume').onclick = () => help.close()
  $('restore').onclick = () => document.body.classList.remove('hide')
  document.querySelectorAll('button').forEach((el) => {
    if (el.title) el.setAttribute('aria-label', el.title)
  })
  const shortcuts: Record<string, string> = {
    KeyF: 'fly',
    KeyM: 'music',
    KeyT: 'sun',
    KeyP: 'tour',
    Slash: 'info',
  }
  window.addEventListener('keydown', (e) => {
    if (e.altKey || e.metaKey || help.open) return
    if (e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault()
    if (e.repeat) return
    const k = e.code
    if (/^Digit[1-5]$/.test(k)) {
      cut(() => waypoint(Number(k.at(-1)) - 1))
      return
    }
    if (shortcuts[k]) $(shortcuts[k]).click()
    if (k === 'KeyH') document.body.classList.toggle('hide')
    if (k === 'Escape') {
      stop()
      document.body.classList.remove('hide')
    }
    if (['KeyW', 'KeyS', 'KeyA', 'KeyD', 'Space', 'KeyQ', 'KeyE'].includes(k) || k.startsWith('Arrow')) stop()
    keys.add(k)
  })
  window.addEventListener('keyup', (e) => keys.delete(e.code))
  window.addEventListener('blur', () => {
    keys.clear()
    stick.set(0, 0)
  })
  let sx = 0,
    sy = 0
  canvas.onpointerdown = (e) => {
    stop()
    canvas.setPointerCapture(e.pointerId)
    sx = e.clientX
    sy = e.clientY
  }
  canvas.onpointermove = (e) => {
    if (!canvas.hasPointerCapture(e.pointerId)) return
    const k = (camera.fov * pi) / 180 / innerHeight
    yaw += (e.clientX - sx) * k
    pitch = clamp(pitch + (e.clientY - sy) * k, -1.53, 1.53)
    sx = e.clientX
    sy = e.clientY
  }
  canvas.onwheel = (e) => {
    camera.fov = clamp(camera.fov + e.deltaY * 0.04, 30, 96)
    camera.updateProjectionMatrix()
  }
  const pad = $('touchpad')
  pad.onpointerdown = (e) => {
    stop()
    pad.setPointerCapture(e.pointerId)
  }
  pad.onpointermove = (e) => {
    if (!pad.hasPointerCapture(e.pointerId)) return
    const r = pad.getBoundingClientRect()
    stick.set((e.clientX - r.left - 49) / 34, (e.clientY - r.top - 49) / 34).clampLength(0, 1)
    ;(pad.firstElementChild as HTMLElement).style.transform =
      'translate(' + stick.x * 33 + 'px,' + stick.y * 33 + 'px)'
  }
  pad.onlostpointercapture = () => {
    stick.set(0, 0)
    ;(pad.firstElementChild as HTMLElement).style.transform = ''
  }
  for (const [id, key] of [
    ['up', 'Space'],
    ['down', 'KeyQ'],
  ]) {
    $(id).onpointerdown = (e) => {
      stop()
      $(id).setPointerCapture(e.pointerId)
      keys.add(key)
    }
    $(id).onlostpointercapture = () => keys.delete(key)
  }
  waypoint(0)
  const pressed = (...arr: string[]) => +arr.some((k) => keys.has(k))
  return (dt: number) => {
    if (help.open) return
    if (playing) {
      travelTime = (travelTime + dt / 86) % 1
      trip.getPoint(travelTime, pos)
      camera.lookAt(gaze.getPoint(travelTime))
      angle()
    } else {
      const forward = pressed('KeyW', 'ArrowUp') - pressed('KeyS', 'ArrowDown') - stick.y
      const right = pressed('KeyD', 'ArrowRight') - pressed('KeyA', 'ArrowLeft') + stick.x
      const vert = pressed('Space', 'KeyE') - pressed('KeyQ', 'ControlLeft', 'ControlRight')
      const step = (fly ? 14.5 : 4.7) * (pressed('ShiftLeft', 'ShiftRight') ? (fly ? 3.6 : 2.12) : 1) * dt
      const dir = new V(right, 0, -forward).clampLength(0, 1)
      if (fly) dir.applyAxisAngle(new V(1, 0, 0), pitch)
      dir.applyAxisAngle(new V(0, 1, 0), yaw)
      if (fly) dir.y += vert
      pos.addScaledVector(dir, step)
      pos.x = clamp(pos.x, -353, 263)
      pos.z = clamp(pos.z, -377, 242)
      const feet = pos.y - eye
      if (!fly) {
        for (const b of blockers) {
          if (feet < b.y - 2 || feet > b.y + b.h || Math.abs(pos.x - b.x) > b.r + 0.28) continue
          const dx = pos.x - b.x,
            dz = pos.z - b.z,
            len = hypot(dx, dz)
          if (len < b.r + 0.28 && len > 0.0001) {
            pos.x = b.x + (dx / len) * (b.r + 0.28)
            pos.z = b.z + (dz / len) * (b.r + 0.28)
          }
        }
      }
      const floor = max(height(pos.x, pos.z), cityFloor(pos.x, pos.z, feet)) + eye
      if (!fly) {
        vel -= dt * 19
        pos.y += vel * dt
        if (pos.y < floor + 0.09) {
          vel = 0
          pos.y = lerp(pos.y, floor, 1 - Math.exp(-26 * dt))
        }
        if (dir.lengthSq() > 0.01) bob += step * 2.34
      }
      pos.y = clamp(pos.y, floor, 322)
      camera.rotation.set(pitch + (!fly && dir.lengthSq() > 0.01 ? 0.0025 * sin(bob) : 0), yaw, 0, 'YXZ')
    }
    const tree = hypot(pos.x - TX, pos.z - TZ)
    show(
      pos.y > 181
        ? 4
        : tree < 72 && pos.y > 25
          ? 3
          : tree < 178
            ? 2
            : hypot(pos.x - 32, pos.z + 55) < 96
              ? 1
              : 0,
    )
  }
}
