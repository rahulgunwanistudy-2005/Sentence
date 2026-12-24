import { writeFile } from 'node:fs/promises'
import { cpus, platform } from 'node:os'
import { chromium } from 'playwright'

const endpoint = process.argv[2] || 'http://127.0.0.1:8000'
const options = process.env.PLAYWRIGHT_EXECUTABLE_PATH
  ? { executablePath: process.env.PLAYWRIGHT_EXECUTABLE_PATH } : {}
const browser = await chromium.launch({ headless: true, ...options })

function summarize(samples) {
  const sorted = [...samples].sort((a, b) => a - b)
  const median = (values) => {
    const half = Math.floor(values.length / 2)
    return values.length % 2 ? values[half] : (values[half - 1] + values[half]) / 2
  }
  let seed = 123
  const next = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 2 ** 32)
  const boot = Array.from({ length: 1000 }, () => {
    const sample = samples.map(() => samples[Math.floor(next() * samples.length)])
    return median(sample.sort((a, b) => a - b))
  }).sort((a, b) => a - b)
  return { n: samples.length, samples_ms: samples, median_ms: median(sorted),
    worst_ms: Math.max(...samples), median_ci95_ms: [boot[25], boot[974]] }
}

try {
  const result = {
    system: platform(), cpu: cpus()[0]?.model, browser: await browser.version(),
    metric: 'Click to the original line after the reveal animation, on local synthetic replay',
    viewports: {},
  }
  for (const [name, viewport] of [
    ['desktop', { width: 1440, height: 850 }],
    ['emulated_360', { width: 360, height: 800 }],
  ]) {
    const samples = []
    const page = await browser.newPage({ viewport })
    for (let trial = 0; trial < 6; trial += 1) {
      await page.goto(endpoint)
      await page.waitForFunction(() => document.querySelector('[data-demo=inbox-count]')?.textContent.includes('600'))
      const elapsed = await page.evaluate(async () => {
        const click = document.querySelector('[data-demo=start-replay]')
        const start = performance.now()
        const appeared = new Promise((resolve) => {
          const observer = new MutationObserver(() => {
            const line = document.querySelector('[data-demo=verbatim]')
            if (line?.textContent === 'Your bank transfer was approved.') {
              observer.disconnect()
              requestAnimationFrame(async () => {
                const sheet = document.querySelector('[data-demo=rescue-result]')
                await Promise.allSettled((sheet?.getAnimations() || []).map((animation) => animation.finished))
                requestAnimationFrame(() => resolve(performance.now() - start))
              })
            }
          })
          observer.observe(document.body, { childList: true, subtree: true, characterData: true })
          setTimeout(() => { observer.disconnect(); resolve(null) }, 8000)
        })
        click?.click()
        const value = await appeared
        if (value === null) throw new Error('No original line arrived during browser timing.')
        return Math.round(value)
      })
      samples.push(elapsed)
    }
    result.viewports[name] = summarize(samples)
    await page.close()
  }
  await writeFile(new URL('../eval/browser.json', import.meta.url), JSON.stringify(result, null, 2) + '\n')
  console.log(JSON.stringify(result))
} finally {
  await browser.close()
}
