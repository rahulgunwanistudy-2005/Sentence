// Capture the actual SignalKept process. No responses or UI are mocked.
const replay = '[data-demo="start-replay"]'
const line = '[data-demo="verbatim"]'
const result = '[data-demo="rescue-result"]'

export default {
  baseUrl: process.env.SIGNALKEPT_CAPTURE_URL || 'http://127.0.0.1:8000',
  auth: false,
  browser: 'chrome',
  viewport: { width: 1920, height: 1080 },
  deviceScaleFactor: 1,
  colorScheme: 'dark',
  rippleColor: '#FFC46B',
  scenes: {
    s03: {
      start: '/',
      steps: [
        { do: 'waitFor', sel: '.mail-field i' },
        { do: 'screenshot', name: 'opening' },
        { do: 'wait', ms: 1100 },
        { do: 'click', sel: replay },
        { do: 'waitFor', sel: line },
        { do: 'wait', ms: 850 },
        { do: 'mark', sel: line },
        { do: 'screenshot', name: 'payoff' },
        { do: 'wait', ms: 2800 },
      ],
    },
    s04: {
      start: '/',
      run: async (page, helpers) => {
        const pile = '[data-demo="pile"]'
        const group = `${pile} .pile-group`
        const message = `${group}[open] .pile-message`
        await helpers.click(replay)
        await page.locator(line).waitFor()
        await helpers.click('[data-demo="open-pile"]')
        await page.locator(`${pile} summary`).first().waitFor()
        await helpers.type('[data-demo="pile-search"]', 'password', { delay: 55 })
        await helpers.wait(440)
        await helpers.click(`${group} > summary`)
        await page.locator(pile).evaluate(element => {
          const top = window.scrollY + element.getBoundingClientRect().top - 100
          window.scrollTo({ top, behavior: 'instant' })
        })
        await helpers.click(`${message} > summary`)
        const expanded = page.locator(`${message}[open] p`).first()
        await expanded.waitFor()
        const bounds = await expanded.boundingBox()
        if (!bounds || bounds.y < 100 || bounds.y + bounds.height > 900) {
          throw new Error('The expanded message must be clear of the caption area')
        }
        await helpers.wait(400)
        await helpers.screenshot('pile')
        await helpers.wait(2200)
      },
    },
    s05: {
      start: '/#challenge',
      steps: [
        { do: 'type', sel: '[data-demo="challenge-subject"]', text: 'A note about your account', delay: 23 },
        { do: 'type', sel: '[data-demo="challenge-body"]', text: 'A new device signed in to your account this morning.', delay: 19 },
        { do: 'click', sel: 'input[name=consent]' },
        { do: 'click', sel: '[data-demo="challenge-submit"]' },
        { do: 'waitFor', sel: '[data-demo="challenge-result"]' },
        { do: 'wait', ms: 700 },
        { do: 'mark', sel: '[data-demo="challenge-result"]' },
        { do: 'screenshot', name: 'challenge' },
        { do: 'wait', ms: 2200 },
      ],
    },
    s06: {
      start: '/',
      run: async (page, helpers) => {
        await page.locator('[data-demo="replay-scenario"]').selectOption('none')
        await helpers.click(replay)
        await page.locator(result).waitFor()
        await helpers.wait(850)
        await page.evaluate(() => { const c = document.getElementById('__vk_cursor'); if (c) c.style.visibility = 'hidden' })
        await page.screenshot({ path: new URL('./raw/shots/empty.png', import.meta.url).pathname })
        await page.evaluate(() => { const c = document.getElementById('__vk_cursor'); if (c) c.style.visibility = 'visible' })
        await helpers.wait(2600)
      },
    },
    s07: {
      start: '/#evidence',
      steps: [
        { do: 'waitFor', sel: 'table' },
        { do: 'mark', sel: 'table' },
        { do: 'screenshot', name: 'benchmark' },
        { do: 'wait', ms: 2400 },
        { do: 'click', sel: 'summary:has-text("Messages kept and empty floods")' },
        { do: 'wait', ms: 1900 },
        { do: 'scroll', dy: 370 },
        { do: 'wait', ms: 600 },
        { do: 'screenshot', name: 'benchmark-expanded' },
        { do: 'wait', ms: 600 },
      ],
    },
  },
}
