import { memo } from 'react'
import type { MailRow, Snapshot } from './api'

const marks = ['faint', 'soft', 'soft', 'deep', 'faint', 'soft', 'deep', 'gold', 'deep', 'soft', 'faint']

const MailField = memo(function MailField({ count, cleared }: { count: number; cleared: boolean }) {
  const length = Math.min(count, 600)
  return (
    <div className={`mail-field${cleared ? ' is-cleared' : ''}`} aria-hidden="true">
      {Array.from({ length }, (_, index) => (
        <i key={index} className={marks[(index * 19 + Math.floor(index / 31)) % marks.length]} />
      ))}
    </div>
  )
})

function senderLabel(item: MailRow, fictional: boolean): string {
  if (item.authentication === 'aligned') {
    return fictional ? 'Simulated sender verification' : 'Sender verified'
  }
  if (item.authentication === 'failed') return 'Sender verification failed'
  return 'Sender unconfirmed'
}

export function Message({ item, fictional }: { item: MailRow; fictional: boolean }) {
  return (
    <article className={`message${item.authentication === 'failed' ? ' message-caution' : ''}`}
      data-demo="kept-message">
      <div className="message-head">
        <div>
          <h3 dir="auto">{item.subject}</h3>
          {item.domain && <p className="sender" dir="ltr">{item.domain}</p>}
        </div>
        <span className={`sender-status sender-${item.authentication}`}>
          {senderLabel(item, fictional)}
        </span>
      </div>
      {item.quote && <blockquote dir="auto" data-demo="verbatim">{item.quote}</blockquote>}
      <p className="mail-reason">{item.reason}
        {item.authentication === 'failed' && ' Use contact details you find independently.'}
      </p>
    </article>
  )
}

function modeText(snapshot: Snapshot): string {
  if (snapshot.mode === 'fallback') return 'Finished with local checks. The model became unavailable.'
  if (snapshot.mode === 'local') return 'Local checks only'
  if (snapshot.cached_calls > 0) {
    return `${snapshot.model_calls} live model checks, ${snapshot.cached_calls} reused model answers`
  }
  return snapshot.model_calls > 0 ? `${snapshot.model_calls} live model checks` : 'Model check in progress'
}

interface TrayProps {
  snapshot: Snapshot | null
  count: number | null
  pending: boolean
  onPile: (status: 'aside' | 'review') => void
  onRefresh: () => void
}

export default function Tray({ snapshot, count, pending, onPile, onRefresh }: TrayProps) {
  const done = snapshot?.phase === 'done'
  const reporting = done || snapshot?.phase === 'model'
  const fictional = !snapshot || snapshot.source === 'replay' || snapshot.source === 'custom'
  const isWaiting = snapshot?.phase === 'waiting'
  const broken = snapshot?.phase === 'error'
  const current = snapshot?.count ?? count
  const few = snapshot?.highlights ?? []
  const challenge = snapshot?.source === 'custom' && done
  let label = current === null ? 'Loading the fictional inbox' : 'Ready to read'
  if (pending || snapshot?.phase === 'queued') label = 'Rescue queued'
  if (snapshot?.phase === 'reading') label = 'Reading the inbox'
  if (snapshot?.phase === 'model') label = 'Still checking likely alerts'
  if (isWaiting) label = 'Waiting for forwarded mail'
  if (broken) label = 'Reading interrupted'
  if (done && snapshot) {
    label = snapshot.outcome === 'found' ? 'One alert surfaced'
      : snapshot.outcome === 'check these' ? 'Check these messages' : 'Nothing found'
  }
  const range = snapshot?.flood_start && snapshot.flood_end
    ? [
        new Date(snapshot.flood_start).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }),
        new Date(snapshot.flood_end).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }),
      ] : null
  return (
    <section className="tray" aria-label="Inbox tray" data-demo="inbox-tray">
      <div className="tray-head">
        <div className="tray-label"><span className="mail-symbol" aria-hidden="true" /> Inbox</div>
        <strong className="tray-count" data-demo="inbox-count">
          {reporting ? snapshot.matched : current ?? '…'}
          {current !== null && <small>{reporting ? ' for review' : ' emails'}</small>}
        </strong>
      </div>

      <div className="tray-stage">
        <MailField count={isWaiting ? 0 : current ?? 0} cleared={Boolean(reporting || broken || isWaiting)} />
        {reporting && (
          <div className="result" data-demo="rescue-result">
            <div className="result-heading">
              <h2>{label}</h2>
              <span className="result-mode">{fictional ? 'Synthetic mail' : 'Private rescue'}</span>
            </div>
            {challenge && (
              <p className="challenge-result" data-demo="challenge-result">
                {snapshot.challenge_found
                  ? 'Your hidden message surfaced.'
                  : 'Your hidden message stayed in the pile.'}
                {' '}{snapshot.challenge_model_checked
                  ? 'Gemini checked that message live.' : 'Gemini did not check that message.'}
              </p>
            )}
            {few.length > 0 && (
              <div className="kept">
                {few.slice(0, 3).map((item) => <Message key={item.id} item={item} fictional={fictional} />)}
              </div>
            )}
            {few.length > 3 && (
              <button type="button" className="text-button" onClick={() => onPile('review')}>
                See all {snapshot.matched} to review
              </button>
            )}
            {done && snapshot.outcome === 'nothing found' && (
              <p className="empty-note">We didn’t find one. That isn’t proof there wasn’t one.</p>
            )}
            {snapshot.held > 0 && (
              <p className="status-note">{snapshot.held} forwarded batches are held by Agentboxd.
                Release them there or upload the original files locally.</p>
            )}
            {snapshot.problem && <p className="status-note">{snapshot.problem}</p>}
            {done && (
              <div className="next-step">
                <strong>Check directly</strong>
                <p>Open the relevant account in its official app or website and check recent activity.
                  For bank activity, use the number on your card. Change any password you think
                  someone else used.</p>
              </div>
            )}
            {range && (
              <details className="trace">
                <summary>Estimated flood window</summary>
                <p>{range[0]} to {range[1]}.
                  {' '}{snapshot.flood_basis === 'batch arrival rate'
                    ? 'Based on timestamps in this batch.' : 'Compared with prior inbox activity.'}
                  {snapshot.flood_confidence && ` Confidence: ${snapshot.flood_confidence}.`}
                </p>
              </details>
            )}
          </div>
        )}
        {isWaiting && (
          <div className="result waiting" data-demo="rescue-address">
            <h2>Send the originals here</h2>
            <p className="address" dir="ltr">{snapshot.address}</p>
            <p>In Gmail on desktop, select the messages, open More, then choose
              <strong> Forward as attachment</strong>. Send in small batches.</p>
            {snapshot.problem && <p className="status-note">{snapshot.problem}</p>}
            <button className="outline-button" type="button" onClick={onRefresh}>Refresh rescue</button>
          </div>
        )}
        {broken && (
          <div className="result waiting" data-demo="rescue-error">
            <h2>Reading interrupted</h2>
            <p>{snapshot.problem}</p>
            {snapshot.source === 'rescue' && (
              <button className="outline-button" type="button" onClick={onRefresh}>Refresh rescue</button>
            )}
          </div>
        )}
      </div>

      <div className="tray-foot">
        <span data-demo="rescue-status">{reporting ? modeText(snapshot) : label}</span>
        {reporting ? (
          <button className="text-button" type="button" data-demo="open-pile" onClick={() => onPile('aside')}>
            Review {snapshot.aside} set aside
          </button>
        ) : null}
      </div>
      <p className="sr-only" role="status">
        {done && snapshot ? `${label}. ${snapshot.matched} for review, ${snapshot.aside} set aside.` : label}
      </p>
    </section>
  )
}
