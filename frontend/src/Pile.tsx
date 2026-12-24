import { useEffect, useState } from 'react'
import { appError, read } from './api'
import type { ListResult, MailRow } from './api'

function PileItem({ item }: { item: MailRow }) {
  return (
    <details className="pile-message">
      <summary><strong dir="auto">{item.subject}</strong><span dir="auto">{item.domain}</span></summary>
      <p>{item.reason}</p>
      {item.quote && <blockquote dir="auto">{item.quote}</blockquote>}
    </details>
  )
}

export default function Pile(
  { session, status, revision }: { session: string; status: 'aside' | 'review'; revision: number },
) {
  const [query, setQuery] = useState('')
  const [offset, setOffset] = useState(0)
  const [page, setPage] = useState<ListResult | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    const params = new URLSearchParams({ q: query, offset: String(offset), status })
    const timer = window.setTimeout(() => {
      setBusy(true)
      setError('')
      void read<ListResult>(`/api/rescue/${session}/messages?${params}`, { signal: controller.signal })
        .then(setPage)
        .catch((failure: unknown) => {
          if (!controller.signal.aborted) setError(appError(failure))
        })
        .finally(() => {
          if (!controller.signal.aborted) setBusy(false)
        })
    }, query ? 160 : 0)
    return () => {
      controller.abort()
      window.clearTimeout(timer)
    }
  }, [session, status, query, offset, revision])

  const groups = new Map<string, MailRow[]>()
  for (const item of page?.items ?? []) {
    const group = item.group || item.id
    const existing = groups.get(group) ?? []
    existing.push(item)
    groups.set(group, existing)
  }

  return (
    <section className="detail-panel pile" aria-labelledby="pile-title" data-demo="pile">
      <div className="section-top">
        <div>
          <h2 id="pile-title">{status === 'aside' ? 'The set-aside pile' : 'Messages to check'}</h2>
          <p>Setting mail aside leaves the originals where they are. Open a row to see why it landed here.</p>
        </div>
        <label className="search-label">
          Search messages
          <input type="search" value={query} data-demo="pile-search" onChange={(event) => {
            setQuery(event.currentTarget.value)
            setOffset(0)
          }} />
        </label>
      </div>
      <p role="status" className="list-count">
        {busy ? 'Searching…' : page ? `${page.total} matching messages` : ''}
      </p>
      {error && <p className="form-error" role="alert">{error}</p>}
      {!busy && page?.total === 0 && <p>Try a different sender or subject.</p>}
      <div>
        {[...groups].map(([group, items]) => items.length > 1 ? (
          <details className="pile-group" key={group}>
            <summary>
              <strong>{group.split(' · ')[0]}</strong>
              <span>{items.length} on this page</span>
            </summary>
            {items.map((item) => <PileItem item={item} key={item.id} />)}
          </details>
        ) : items[0] && <PileItem item={items[0]} key={group} />)}
      </div>
      {page && page.total > 60 && (
        <div className="pagination">
          <button className="outline-button" type="button" disabled={offset === 0 || busy}
            onClick={() => setOffset(Math.max(0, offset - 60))}>Previous</button>
          <span>{offset + 1}–{Math.min(offset + 60, page.total)} of {page.total}</span>
          <button className="outline-button" type="button" disabled={offset + 60 >= page.total || busy}
            onClick={() => setOffset(offset + 60)}>Next</button>
        </div>
      )}
    </section>
  )
}
