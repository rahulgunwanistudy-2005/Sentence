import { mkdir } from 'node:fs/promises'
import { join } from 'node:path'
import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page, type TestInfo } from '@playwright/test'

async function capture(page: Page, info: TestInfo, view: string) {
  const directory = process.env.SIGNALKEPT_CAPTURE_DIR
  if (!directory) return
  await mkdir(directory, { recursive: true })
  await page.screenshot({ path: join(directory, `${info.project.name}-${view}.png`), fullPage: true })
}

async function axe(page: Page) {
  const result = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze()
  expect(result.violations.map(({ id, nodes }) => ({ id, elements: nodes.map(({ target }) => target) })))
    .toEqual([])
}

test('reads the synthetic flood, reveals the original line, and searches the pile', async ({ page }, info) => {
  await page.goto('/')
  await expect(page.getByTestId('inbox-count')).toHaveText('600 emails')
  await expect(page.locator('.mail-field i')).toHaveCount(600)
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(/600 emails.*One that.*matters/s)
  await capture(page, info, 'opening')
  await axe(page)

  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.locator('main')).toBeFocused()
  await page.getByTestId('start-replay').focus()
  await page.keyboard.press('Enter')

  await expect(page.getByTestId('verbatim')).toHaveText('Your bank transfer was approved.')
  await expect(page.getByText('Simulated sender verification')).toBeVisible()
  await expect(page.getByTestId('inbox-count')).toHaveText('1 for review')
  await expect(page.getByTestId('open-pile')).toHaveText('Review 599 set aside')
  await capture(page, info, 'found')
  await axe(page)

  await page.getByTestId('open-pile').click()
  await page.getByTestId('pile-search').fill('password')
  await expect(page.getByTestId('pile').getByRole('status')).toHaveText(/\d+ matching messages/)
  await expect(page.getByTestId('pile').locator('summary').first()).toBeVisible()
  await page.getByTestId('pile').locator('summary').first().click()
  await capture(page, info, 'pile')
})

test('covers empty and multiple outcomes with reduced motion', async ({ page }, info) => {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/')
  await page.getByTestId('replay-scenario').selectOption('none')
  await page.getByTestId('start-replay').click()
  await expect(page.getByText('We didn’t find one. That isn’t proof there wasn’t one.')).toBeVisible()
  await expect(page.locator('.mail-field')).toHaveCSS('animation-name', 'none')
  await capture(page, info, 'none')
  await page.getByTestId('replay-scenario').selectOption('several')
  await page.getByTestId('start-replay').click()
  await expect(page.getByRole('heading', { name: 'Check these messages' })).toBeVisible()
  expect(await page.getByTestId('kept-message').count()).toBeGreaterThan(1)
  await expect(page.getByText('Ihre Karte wurde für einen Onlinekauf belastet.')).toBeVisible()
  await expect(page.getByText('Sender verification failed')).toBeVisible()
  await axe(page)
  await capture(page, info, 'several')
})

test('runs a fictional challenge and shows its actual result', async ({ page }, info) => {
  await page.goto('/')
  await page.getByTestId('open-challenge').click()
  await capture(page, info, 'challenge')
  await axe(page)
  await page.getByTestId('challenge-subject').fill('Unrecognized bank activity')
  await page.getByTestId('challenge-body').fill('We approved a transfer of 82 credits from your account.')
  await page.getByLabel('I’m using invented details.').check()
  await page.getByTestId('challenge-submit').click()
  await expect(page.getByTestId('challenge-result')).toContainText('Gemini did not check that message')
  await expect(page.getByTestId('challenge-result')).toContainText(/surfaced|stayed in the pile/)
  await page.evaluate(() => { window.location.hash = `rescue/${'b'.repeat(32)}` })
  await expect(page.getByRole('alert')).toHaveText('This rescue link is missing or has expired.')
  await expect(page.getByTestId('challenge-result')).toHaveCount(0)
})

test('uploads an original and exposes the measured evidence', async ({ page }, info) => {
  await page.goto('/#inbox')
  await expect(page.getByTestId('upload-files')).toBeVisible()
  await capture(page, info, 'inbox')
  await axe(page)
  await page.getByTestId('upload-files').setInputFiles({
    name: 'synthetic.eml',
    mimeType: 'message/rfc822',
    buffer: Buffer.from(
      'From: test@fiction.example\r\nSubject: Security notice\r\n\r\n'
      + 'A new device signed in to your account.',
    ),
  })
  await page.getByTestId('upload-submit').click()
  await expect(page.getByText('Sender unconfirmed')).toBeVisible()
  await expect(page.getByText('Local checks only')).toBeVisible()
  await page.getByRole('link', { name: 'How well it works' }).click()
  const benchmark = page.getByRole('region', { name: 'Benchmark comparison' })
  await expect(benchmark.getByRole('table')).toBeVisible()
  const file = await (await page.request.get('/api/evaluation')).json()
  const baseline = (file.final_test ?? file).modes.swiss_keywords.alerts
  await expect(benchmark.getByRole('row', { name: /Swiss keyword/ }))
    .toContainText(`${baseline.found} of ${baseline.total}`)
  if (file.live_model_comparison) {
    const live = file.live_model_comparison.modes.full
    await expect(page.getByRole('region', { name: 'Live Gemini comparison' })
      .getByRole('row', { name: /SignalKept with Gemini/ }))
      .toContainText(`${live.alerts.found} of ${live.alerts.total}`)
  }
  await axe(page)
  await capture(page, info, 'evidence')
})

test('an expired private rescue gives an actionable error', async ({ page }) => {
  await page.goto(`/#rescue/${'a'.repeat(32)}`)
  await expect(page.getByRole('alert')).toHaveText('This rescue link is missing or has expired.')
  await expect(page.getByRole('link', { name: 'Replay', exact: true })).toBeVisible()
})
