import { strict as assert } from 'node:assert'
import { chromium } from 'playwright-core'
const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: ['--enable-gpu', '--ignore-gpu-blocklist'],
})
try {
  const page = await browser.newPage({ viewport: { width: 900, height: 600 } })
  await page.goto('http://127.0.0.1:5184/')
  await page.waitForSelector('body.ready')
  const result = await page.evaluate(async () => {
    const { blockers } = window
    const { spiral, cityFloor } = await import('/src/city.ts')
    const { trip } = await import('/src/travel.ts')
    const { height, road } = await import('/src/land.ts')
    const hits = {},
      walk = {},
      travel = {},
      gaps = []
    const test = (obj, x, y, z) => {
      for (const [i, b] of blockers.entries()) {
        if (y < b.y - 2 || y > b.y + b.h) continue
        if (Math.hypot(x - b.x, z - b.z) < b.r + 0.3) obj[i] = [b.x, b.y, b.z, b.r].map((n) => +n.toFixed(1))
      }
    }
    for (let z = 90; z > -38; z -= 0.1) test(walk, road(z), height(road(z), z), z)
    let prev = 10
    for (let i = 0.0001; i < 8.18; i += 0.00087) {
      const v = spiral(i, 3.2)
      test(walk, v.x, v.y, v.z)
      const floor = cityFloor(v.x, v.z, prev)
      if (Math.abs(floor - v.y) > 0.24) gaps.push(i)
      prev = floor
    }
    const end = spiral(1.26, 4)
    for (let t = 0; t <= 1; t += 0.001) {
      let x = 10 + (end.x - 10) * t,
        z = -66 + (end.z + 66) * t,
        y = 24 + (end.y - 24) * t
      test(hits, x, y, z)
    }
    let low = 1e3
    for (let t = 0; t < 1; t += 0.001) {
      const v = trip.getPoint(t)
      test(travel, v.x, v.y, v.z)
      low = Math.min(low, v.y - height(v.x, v.z))
    }
    return { walk, hits, travel, low, gaps: gaps.length, total: blockers.length }
  })
  console.log(JSON.stringify(result))
  assert(result.total > 50)
  assert.equal(result.gaps, 0)
  assert(result.low > 1.8)
  for (const list of [result.walk, result.hits, result.travel]) assert.deepEqual(list, {})
} finally {
  await browser.close()
}
