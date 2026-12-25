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
  colorScheme: 'light',
  rippleColor: '#264FCC',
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
      steps: [
        { do: 'click', sel: replay },
        { do: 'waitFor', sel: line },
        { do: 'click', sel: '[data-demo="open-pile"]' },
        { do: 'waitFor', sel: '[data-demo="pile"] summary' },
        { do: 'type', sel: '[data-demo="pile-search"]', text: 'password', delay: 55 },
        { do: 'wait', ms: 440 },
        { do: 'click', sel: '[data-demo="pile"] summary' },
        { do: 'screenshot', name: 'pile' },
        { do: 'wait', ms: 2200 },
      ],
    },
    s05: {
      start: '/#challenge',
      steps: [
        { do: 'type', sel: '[data-demo="challenge-subject"]', text: 'A note about your account', delay: 23 },
        { do: 'type', sel: '[data-demo="challenge-body"]', text: 'A new device signed in to your account this morning.', delay: 19 },
        { do: 'click', sel: 'input[name=consent]' },
        { do: 'click', sel: '[data-demo="challenge-submit"]' },
        { do: 'waitFor', sel: '[data-demo="challenge-result"]' },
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
        await page.screenshot({ path: new URL('./raw/shots/empty.png', import.meta.url).pathname })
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
        { do: 'wait', ms: 1200 },
      ],
    },
  },
}
