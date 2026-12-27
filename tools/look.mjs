import { chromium } from 'playwright-core'
import fs from 'node:fs'
fs.mkdirSync('.test', { recursive: true })
const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: [
    '--enable-gpu',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--disable-background-timer-throttling',
    '--enable-unsafe-swiftshader',
  ],
})
const page = await browser.newPage({
  viewport: { width: Number(process.env.W || 1440), height: Number(process.env.H || 850) },
})
page.setDefaultTimeout(60000)
page.on('pageerror', (e) => console.error(e))
page.on('console', (m) => {
  if (m.type() !== 'debug') console.log(m.text().slice(0, 1700))
})
page.on('requestfailed', (r) => console.error(r.url()))
const t = Date.now()
try {
  await page.goto(process.env.URL_TEST || 'http://127.0.0.1:5184/')
  await page.waitForSelector('body.ready', { timeout: 60000 })
  console.log('load ms', Date.now() - t)
  console.log(
    await page.evaluate(() => {
      const gl = document.querySelector('canvas').getContext('webgl2')
      return [
        gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),
        window.renderer?.info.render,
      ]
    }),
  )
  await page.waitForTimeout(1100)
  const shots = process.argv.slice(2)
  for (const [i, s] of (shots.length ? shots : ['1', '2', '3', '4', '5']).entries()) {
    if (s !== '1' || i !== 0) {
      await page.keyboard.press(s)
      await page.waitForTimeout(1300)
    }
    await page.screenshot({
      path: '.test/' + (process.env.PRE || '') + s + '.jpg',
      quality: 92,
      timeout: 30000,
    })
    console.log(
      s,
      await page.evaluate(() => [
        document.getElementById('place').textContent,
        window.camera?.position,
        window.renderer?.info.render,
      ]),
    )
  }
} finally {
  await browser.close()
}
