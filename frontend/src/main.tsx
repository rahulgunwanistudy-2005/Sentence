import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/manrope'
import '@fontsource/instrument-serif/latin-400.css'
import '@fontsource/instrument-serif/latin-400-italic.css'
import '@fontsource/jetbrains-mono/latin-500.css'
import '@fontsource/jetbrains-mono/latin-600.css'
import { appError, post, read } from './api'
import type { Config, RescueRef, Scenario, Snapshot } from './api'
import Tray from './Tray'
import Pile from './Pile'
import Evidence from './Evidence'
import { Challenge, MyInbox, TrustedNotice } from './Workflows'
import './style.css'

type Screen = 'replay' | 'inbox' | 'challenge' | 'evidence' | 'rescue'

function getLocation(): { screen: Screen; session: string | null } {
  const hash = window.location.hash.slice(1)
  if (hash === 'inbox' || hash === 'challenge' || hash === 'evidence') {
    return { screen: hash, session: null }
  }
  if (/^rescue\/[A-Za-z0-9_-]{32}$/.test(hash)) {
    return { screen: 'rescue', session: hash.slice(7) }
  }
  return { screen: 'replay', session: null }
}

function App() {
  const initial = getLocation()
  const [screen, setScreen] = useState<Screen>(initial.screen)
  const [session, setSession] = useState<string | null>(initial.session)
  const currentSession = useRef<string | null>(initial.session)
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null)
  const [config, setConfig] = useState<Config | null>(null)
  const [configError, setConfigError] = useState(false)
  const [previewCount, setPreviewCount] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)
  const [reconnect, setReconnect] = useState(0)
  const [pile, setPile] = useState<'aside' | 'review' | null>(null)
  const [scenario, setScenario] = useState<Scenario>('one')
  const [copyStatus, setCopyStatus] = useState('')
  const [showLink, setShowLink] = useState(false)
  const pileTarget = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const controller = new AbortController()
    const options = { signal: controller.signal }
    void read<Config>('/api/config', options).then(setConfig).catch(() => {
      if (!controller.signal.aborted) setConfigError(true)
    })
    void read<{ count: number }>('/api/replay-preview', options)
      .then((preview) => setPreviewCount(preview.count)).catch(() => {})
    function navigate() {
      const target = getLocation()
      setScreen(target.screen)
      if (target.session && target.session !== currentSession.current) {
        currentSession.current = target.session
        setSnapshot(null)
        setPile(null)
        setCopyStatus('')
        setShowLink(false)
        setSession(target.session)
      }
      setError('')
    }
    window.addEventListener('hashchange', navigate)
    return () => {
      controller.abort()
      window.removeEventListener('hashchange', navigate)
    }
  }, [])

  useEffect(() => {
    if (!session) return
    const path = `/api/rescue/${session}`
    const controller = new AbortController()
    const stream = new EventSource(`${path}/events`)
    stream.addEventListener('rescue', (event: MessageEvent<string>) => {
      if (currentSession.current !== session) return
      const latest = JSON.parse(event.data) as Snapshot
      setSnapshot(latest)
      setPending(false)
      if (latest.phase === 'done' || latest.phase === 'error') stream.close()
    })
    stream.onerror = () => {
      stream.close()
      void read<Snapshot>(path, { signal: controller.signal }).then((latest) => {
        if (currentSession.current !== session) return
        setSnapshot(latest)
        setPending(false)
        if (latest.phase !== 'done' && latest.phase !== 'error') {
          window.setTimeout(() => {
            if (!controller.signal.aborted) setReconnect((value) => value + 1)
          }, 1200)
        }
      }).catch((failure: unknown) => {
        if (!controller.signal.aborted && currentSession.current === session) {
          setError(appError(failure))
          setPending(false)
        }
      })
    }
    return () => {
      stream.close()
      controller.abort()
    }
  }, [session, reconnect])

  useEffect(() => {
    if (pile) pileTarget.current?.focus()
  }, [pile])

  function accept(reference: RescueRef, keepReplay = false) {
    setSnapshot(null)
    setError('')
    setPile(null)
    setCopyStatus('')
    setShowLink(false)
    currentSession.current = reference.id
    setSession(reference.id)
    setPending(true)
    if (!keepReplay) {
      setScreen('rescue')
      window.location.hash = `rescue/${reference.id}`
    }
  }

  async function startReplay() {
    if (busy) return
    setError('')
    setPending(true)
    setPile(null)
    try {
      accept(await post<RescueRef>('/demo/reset', { scenario }), true)
    } catch (failure) {
      setError(appError(failure))
      setPending(false)
    }
  }

  async function refresh() {
    if (!session) return
    setError('')
    try {
      await post(`/api/rescue/${session}/refresh`, {})
      setReconnect((value) => value + 1)
    } catch (failure) {
      setError(appError(failure))
    }
  }

  async function copyRescue() {
    try {
      await navigator.clipboard.writeText(window.location.href)
      setCopyStatus('Private link copied.')
      setShowLink(false)
    } catch {
      setCopyStatus('Select and copy your private link.')
      setShowLink(true)
    }
  }

  const busy = pending || snapshot?.phase === 'reading' || snapshot?.phase === 'queued'
    || snapshot?.phase === 'model'
  const isSession = screen === 'rescue'
  const active = isSession || (screen === 'replay' && snapshot?.source === 'replay') ? snapshot : null
  const tray = (
    <Tray snapshot={active} count={isSession ? 0 : previewCount} pending={pending}
      onPile={setPile} onRefresh={() => void refresh()} />
  )

  return (
    <>
      <a className="skip-link" href="#main-content" onClick={(event) => {
        event.preventDefault()
        document.getElementById('main-content')?.focus()
      }}>Skip to content</a>
      <header className="site-header">
        <div className="shell header-inner">
          <a className="brand" href="#replay" aria-label="SignalKept home">
            <span className="brand-mark" aria-hidden="true"><i /><i /><i /></span>SignalKept
          </a>
          <nav aria-label="Main navigation">
            <a href="#replay" aria-current={screen === 'replay' ? 'page' : undefined}>Replay</a>
            <a href="#inbox" aria-current={screen === 'inbox' ? 'page' : undefined}>Use my inbox</a>
            <a href="#evidence" aria-current={screen === 'evidence' ? 'page' : undefined}>How well it works</a>
          </nav>
        </div>
      </header>

      <main className="shell main" id="main-content" tabIndex={-1}>
        {screen === 'replay' && (
          <>
            <section className="workbench" data-demo="opening">
              <div className={`opening${active?.phase === 'done' ? ' is-finished' : ''}`}>
                <p className="source-label"><span aria-hidden="true" />Fictional replay</p>
                <h1>600 emails.<br /><em>One that<br className="desktop-break" /> matters.</em></h1>
                <p className="lede">Find the real alert buried in a flood of <span className="nowrap">sign-up</span> emails.</p>
                <button className={active?.phase === 'done' ? 'outline-button' : 'primary-button'} type="button" data-demo="start-replay" aria-disabled={busy}
                  onClick={() => void startReplay()}>
                  {busy ? 'Reading the inbox…' : active?.phase === 'done' ? 'Read the flood again' : 'Find the alert'}
                </button>
                {error && <p className="form-error" role="alert">{error}</p>}
              </div>
              <div className="tray-column">{tray}</div>
            </section>
            <div className="tools-row">
              <a className="challenge-link" href="#challenge" data-demo="open-challenge">Hide your own alert</a>
              <label className="scenario">Replay scenario
                <select value={scenario} data-demo="replay-scenario"
                  onChange={(event) => setScenario(event.currentTarget.value as Scenario)}>
                  <option value="one">One hidden alert</option>
                  <option value="several">Several alerts</option>
                  <option value="none">Nothing hidden</option>
                </select>
              </label>
            </div>
          </>
        )}

        {screen === 'inbox' && <MyInbox config={config} configError={configError} onAccept={accept} />}
        {screen === 'challenge' && <Challenge config={config} configError={configError} onAccept={accept} />}
        {screen === 'evidence' && <Evidence />}
        {isSession && (
          <section className="private-rescue" data-demo="private-rescue">
            <div className="section-top">
              <div>
                <h1>{snapshot?.source === 'custom' ? 'Your hidden alert' : 'Your rescue'}</h1>
                <p>{snapshot?.source === 'custom' ? 'A synthetic flood with your fictional message.'
                  : 'Keep this result link private. It expires after 24 hours.'}</p>
              </div>
              {session && snapshot && <button className="outline-button" type="button"
                onClick={() => void copyRescue()}>Copy private link</button>}
            </div>
            {copyStatus && <p className="copy-status" role="status">{copyStatus}</p>}
            {showLink && <input readOnly aria-label="Private rescue link"
              value={window.location.href} onFocus={(event) => event.currentTarget.select()} />}
            {error && <p className="form-error" role="alert">{error}</p>}
            {tray}
            {session && snapshot?.phase === 'done' && snapshot.source === 'rescue'
              && config?.notification_available && <TrustedNotice key={session} session={session} />}
          </section>
        )}

        {session && pile && (isSession || screen === 'replay') && (
          <div ref={pileTarget} tabIndex={-1} className="pile-target">
            <Pile key={`${session}-${pile}`} session={session} status={pile}
              revision={(snapshot?.model_calls ?? 0) + (snapshot?.phase === 'done' ? 1000 : 0)} />
          </div>
        )}
      </main>

      <footer className="shell site-footer">
        <span>{config?.commit && config.commit !== 'local'
          ? `Build ${config.commit.slice(0, 9)}` : 'Local build'}</span>
      </footer>
    </>
  )
}

const root = document.getElementById('root')
if (!root) throw new Error('App root is missing.')
createRoot(root).render(<App />)
