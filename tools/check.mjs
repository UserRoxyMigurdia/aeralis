import { chromium } from 'playwright-core'
import { strict as assert } from 'node:assert'
import { pathToFileURL } from 'node:url'
import fs from 'node:fs'
fs.mkdirSync('.test', { recursive: true })
const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: ['--enable-gpu', '--enable-webgl', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'],
})
const url = pathToFileURL(process.argv[2] || '风栖之境.html').href
const errors = []
const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 720 } })
page.on('pageerror', (e) => errors.push(e.message))
page.on('console', (msg) => {
  if (msg.type() === 'error') errors.push(msg.text().slice(0, 420))
})
page.on('request', (r) => {
  if (r.url().startsWith('http') || (r.url().startsWith('file:') && r.url() !== url)) errors.push(r.url())
})
await page.addInitScript(() => {
  const RealAudio = Audio
  window.Audio = class extends RealAudio {
    constructor(src) {
      super(src)
      window.playback = this
    }
  }
})
const click = (sel) => page.locator(sel).click()
const key = (k) => page.keyboard.press(k)
const wait = (n) => page.waitForTimeout(n)
try {
  await page.goto(url)
  await page.waitForSelector('body.ready', { timeout: 45000 })
  await wait(850)
  const labels = ['麦风原野', '白石钟楼', '世界树城', '环枝长街', '云端花冠']
  for (let i = 0; i < labels.length; i++) {
    await click('#spots button:nth-child(' + (i + 1) + ')')
    await wait(880)
    assert.equal(await page.locator('#place').innerText(), labels[i])
    assert.equal(await page.locator('#spots .active').innerText(), labels[i])
  }
  await key('1')
  await wait(850)
  await key('f')
  assert(await page.locator('body.flying').count())
  await page.keyboard.down('Space')
  await page.keyboard.down('w')
  await wait(370)
  await page.keyboard.up('Space')
  await page.keyboard.up('w')
  await page.mouse.move(300, 250)
  await page.mouse.down()
  await page.mouse.move(459, 367, { steps: 5 })
  await page.mouse.up()
  await page.mouse.wheel(0, -180)
  await key('f')
  assert.equal(await page.locator('body.flying').count(), 0)
  await key('p')
  await wait(900)
  assert.equal(await page.locator('#tour').innerText(), '结束游览')
  await key('w')
  assert.equal(await page.locator('#tour').innerText(), '自动游览')
  await click('#music')
  await wait(950)
  const time = await page.evaluate(() => window.playback.currentTime)
  console.log('audio time', time)
  assert(time > 0.2)
  await key('m')
  assert(await page.evaluate(() => window.playback.paused))
  await click('#info')
  assert(await page.locator('dialog').isVisible())
  await key('Escape')
  await key('h')
  await wait(500)
  await page.waitForFunction(() => getComputedStyle(document.getElementById('hud')).opacity === '0', null, {
    timeout: 4000,
  })
  await key('h')
  await key('t')
  await wait(1940)
  await click('#full')
  await wait(550)
  assert(await page.evaluate(() => !!document.fullscreenElement))
  await click('#full')
  await page.setViewportSize({ width: 412, height: 884 })
  await key('1')
  await wait(1280)
  await page.screenshot({ path: '.test/mobile.jpg', quality: 90 })
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 412)
  assert.deepEqual(errors, [])
  console.log(
    'Single HTML offline, five viewpoints, shortcuts, flight, tour, audio, help, full screen, portrait layout OK',
  )
} finally {
  await browser.close()
}
