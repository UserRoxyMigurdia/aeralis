import { chromium } from 'playwright-core'
import { pathToFileURL } from 'node:url'
import fs from 'node:fs'
fs.mkdirSync('.test', { recursive: true })
const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: [
    '--enable-gpu',
    '--ignore-gpu-blocklist',
    '--disable-background-timer-throttling',
    '--disable-backgrounding-occluded-windows',
  ],
})
const page = await browser.newPage({ viewport: { width: 1440, height: 810 } })
try {
  await page.goto(pathToFileURL('风栖之境.html').href)
  await page.waitForSelector('body.ready')
  await page.waitForTimeout(1150)
  await page.keyboard.press('h')
  await page.keyboard.press('p')
  await page.waitForTimeout(940)
  await page.evaluate(() => {
    const chunks = []
    const canvas = document.querySelector('canvas')
    const rec = (window.rec = new MediaRecorder(canvas.captureStream(30), {
      mimeType: 'video/webm;codecs=vp9',
      videoBitsPerSecond: 11500000,
    }))
    rec.ondataavailable = (e) => {
      chunks.push(e.data)
    }
    window.done = new Promise(
      (resolve) =>
        (rec.onstop = () => {
          window.data = new Blob(chunks)
          resolve(window.data.size)
        }),
    )
    rec.start(2000)
  })
  for (let i = 1; i <= 17; i++) {
    await page.waitForTimeout(5060)
    console.log(i, await page.locator('#place').textContent())
    if (process.env.SHOTS) await page.screenshot({ path: '.test/route' + i + '.jpg', quality: 82 })
    if (i === 11) await page.keyboard.press('t')
  }
  const size = await page.evaluate(() => {
    window.rec.stop()
    return window.done
  })
  const fd = fs.openSync('.test/world.webm', 'w')
  const chunk = 1024 * 1024 * 2
  for (let i = 0; i < size; i += chunk) {
    const part = await page.evaluate(
      ([i, chunk]) =>
        new Promise((resolve) => {
          const r = new FileReader()
          r.onload = () => resolve(r.result.split(',')[1])
          r.readAsDataURL(window.data.slice(i, i + chunk))
        }),
      [i, chunk],
    )
    fs.writeSync(fd, Buffer.from(part, 'base64'))
  }
  fs.closeSync(fd)
  console.log(size)
} finally {
  await browser.close()
}
