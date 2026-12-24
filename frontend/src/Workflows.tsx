import { useRef, useState, type FormEvent } from 'react'
import { appError, post, read } from './api'
import type { Config, RescueRef } from './api'

interface FlowProps {
  config: Config | null
  configError: boolean
  onAccept: (reference: RescueRef) => void
}

export function Challenge({ config, configError, onAccept }: FlowProps) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!config) return
    const values = new FormData(event.currentTarget)
    setSubmitting(true)
    setError('')
    try {
      const reference = await post<RescueRef>('/api/challenge', {
        subject: values.get('subject'), body: values.get('body'), consent: true, use_model: config.model_available,
      })
      onAccept(reference)
    } catch (failure) {
      setError(appError(failure))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section className="forms detail-panel" data-demo="challenge">
      <div>
        <h1>Hide your own alert</h1>
        <p>Write a fictional email. We’ll bury it in a fresh flood and show you whether it surfaced.</p>
        <p>{config?.model_available
          ? 'The reader sends likely messages to Google Gemini. Google may use free-tier requests to improve its products.'
          : config ? 'The reader can search this batch without Gemini.'
          : configError ? 'Could not check how this instance reads your message. Reload this page.'
          : 'Checking how this instance reads your message…'}</p>
      </div>
      <form onSubmit={(event) => void send(event)}>
        <label>Subject<input maxLength={120} name="subject" required data-demo="challenge-subject" /></label>
        <label>Message<textarea maxLength={1200} minLength={6} rows={5} name="body" required data-demo="challenge-body" /></label>
        <label className="checkbox">
          <input name="consent" type="checkbox" required />
          <span>I’m using invented details.</span>
        </label>
        {error && <p role="alert" className="form-error">{error}</p>}
        <button className="primary-button" type="submit" disabled={submitting || !config} data-demo="challenge-submit">
          {submitting ? 'Starting the reader…' : 'Bury it and search'}
        </button>
      </form>
    </section>
  )
}

export function MyInbox({ config, configError, onAccept }: FlowProps) {
  const [files, setFiles] = useState<File[]>([])
  const [working, setWorking] = useState(false)
  const [error, setError] = useState('')
  const key = useRef<string>('')

  async function upload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (files.length === 0) return
    const bytes = files.reduce((size, file) => size + file.size, 0)
    if (bytes > 11_800_000) {
      setError('Choose a smaller batch, under 12 MB.')
      return
    }
    setError('')
    setWorking(true)
    key.current ||= crypto.randomUUID()
    const form = new FormData()
    files.forEach((file) => form.append('files', file))
    try {
      onAccept(await read<RescueRef>('/api/upload', {
        method: 'POST', body: form, headers: { 'Idempotency-Key': key.current },
      }))
    } catch (failure) {
      setError(appError(failure))
    } finally {
      setWorking(false)
    }
  }

  async function address() {
    setError('')
    setWorking(true)
    try {
      onAccept(await post<RescueRef>('/api/rescue-address', {}))
    } catch (failure) {
      setError(appError(failure))
    } finally {
      setWorking(false)
    }
  }

  return (
    <section className="forms detail-panel" data-demo="my-inbox">
      <div>
        <h1>Use it on my inbox</h1>
        <p>Send original emails so SignalKept can read their subject and visible text.
          Keep your rescue link private. SignalKept keeps results and short excerpts for 24 hours.</p>
        <p>Your original mailbox stays untouched. The reader works on the copies you provide.</p>
        {configError && <p role="alert" className="form-error">Could not load inbox options. Reload this page.</p>}
      </div>
      <div className="inbox-methods">
        <section>
          <h2>Forward to a rescue address</h2>
          <p>Agentboxd receives the attachments. SignalKept checks them without Gemini.</p>
          {config?.forward_available ? (
            <button className="primary-button" type="button" onClick={() => void address()} disabled={working}>
              Create a rescue address
            </button>
          ) : <p className="muted">Rescue addresses are unavailable on this instance.</p>}
        </section>
        <section>
          <h2>Read original files</h2>
          <p>Choose .eml or .mbox files. The files go to this SignalKept instance. It reads them without Gemini.</p>
          {config?.upload_available ? (
            <form onSubmit={(event) => void upload(event)}>
              <label>Original email files<input multiple required type="file" accept=".eml,.mbox"
                data-demo="upload-files" onChange={(event) => {
                  setFiles(Array.from(event.currentTarget.files ?? []))
                  key.current = ''
                  setError('')
                }} /></label>
              <button className="outline-button" type="submit" disabled={working || files.length === 0}
                data-demo="upload-submit">Read files</button>
            </form>
          ) : <p className="muted">Run SignalKept locally to upload email files.</p>}
        </section>
        {error && <p role="alert" className="form-error">{error}</p>}
      </div>
    </section>
  )
}

interface Draft {
  recipient: string
  subject: string
  text: string
  approval: string
}

export function TrustedNotice({ session }: { session: string }) {
  const [draft, setDraft] = useState<Draft | null>(null)
  const [error, setError] = useState('')
  const [sent, setSent] = useState(false)
  const [busy, setBusy] = useState(false)
  const path = `/api/rescue/${session}`

  async function prepare(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    setError('')
    setBusy(true)
    try {
      setDraft(await post<Draft>(`${path}/draft`, { address: fields.get('address') }))
    } catch (failure) {
      setError(appError(failure))
    } finally {
      setBusy(false)
    }
  }

  async function approve() {
    if (!draft) return
    setBusy(true)
    setError('')
    try {
      await post(`${path}/send`, { approval: draft.approval })
      setSent(true)
    } catch (failure) {
      setError(appError(failure))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="detail-panel notice">
      <h2>Notify a trusted person</h2>
      {sent ? <p role="status">Notice queued by Agentboxd.</p> : draft ? (
        <>
          <p>To {draft.recipient}</p><h3>{draft.subject}</h3><p>{draft.text}</p>
          <button className="primary-button" type="button" onClick={() => void approve()} disabled={busy}>
            Approve and send
          </button>
          <button className="text-button" type="button" disabled={busy} onClick={() => setDraft(null)}>
            Edit recipient
          </button>
        </>
      ) : (
        <form onSubmit={(event) => void prepare(event)}>
          <label>Trusted email address<input type="email" name="address" required /></label>
          <button className="outline-button" type="submit" disabled={busy}>Prepare a draft</button>
        </form>
      )}
      {error && <p role="alert" className="form-error">{error}</p>}
    </section>
  )
}
