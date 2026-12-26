export type Scenario = 'one' | 'none' | 'several'
export type Source = 'replay' | 'custom' | 'upload' | 'rescue'
export type Phase = 'waiting' | 'queued' | 'reading' | 'model' | 'done' | 'error'

export interface MailRow {
  id: string
  subject: string
  domain: string
  quote: string
  reason: string
  authentication: 'aligned' | 'failed' | 'unknown'
  status: 'found' | 'check' | 'aside'
  group: string | null
  model_checked: boolean
}

export interface Snapshot {
  phase: Phase
  source: Source
  count: number
  read: number
  aside: number
  matched: number
  mode: 'local' | 'gemini' | 'fallback'
  model_calls: number
  cached_calls: number
  outcome: 'found' | 'check these' | 'nothing found' | null
  highlights: MailRow[]
  held: number
  address: string | null
  problem: string | null
  challenge_found: boolean | null
  challenge_model_checked: boolean | null
  flood_start: string | null
  flood_end: string | null
  flood_basis: string | null
  flood_confidence: string | null
  duration_ms: number | null
}

export interface Config {
  model_available: boolean
  upload_available: boolean
  forward_available: boolean
  notification_available: boolean
  commit: string
}

export interface RescueRef {
  id: string
  address?: string
}

export interface Interval {
  found: number
  total: number
  ci95: [number, number] | null
}

interface Estimate {
  mean?: number
  median?: number
  n: number
  ci95: [number, number]
}

export interface ModeReport {
  status?: string
  alerts?: Interval
  nothing_hidden?: Interval
  by_language?: Record<string, Interval>
  by_type?: Record<string, Interval>
  first_match_compute_ms?: Estimate
  worst_first_match_compute_ms?: number
  harmless_kept_per_flood?: Estimate
}

export interface Report {
  split: string
  floods: number
  messages: number
  modes: Record<string, ModeReport>
  final_test?: Pick<Report, 'split' | 'floods' | 'messages' | 'modes'>
  greeting_sensitivity?: Record<string, Interval>
  out_of_distribution?: { mails_read: number; local_kept: Interval; swiss_kept: Interval }
  first_pass_performance?: { cpu: string; messages_per_trial: number; median_ms: Estimate; worst_ms: number }
  browser_performance?: { viewports: Record<string, { n: number; median_ms: number; worst_ms: number }> }
  live_model_comparison?: {
    floods: number
    messages: number
    modes: Record<string, ModeReport & { model_calls?: number }>
  }
}

export interface ListResult {
  items: MailRow[]
  total: number
  offset: number
}

export async function read<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init)
  if (!response.ok) {
    const message: unknown = await response.json().catch(() => null)
    const detail = message && typeof message === 'object' && 'detail' in message
      ? message.detail : null
    throw new Error(typeof detail === 'string' ? detail : 'This request did not finish. Try again.')
  }
  return response.json() as Promise<T>
}

export function post<T>(path: string, body: unknown): Promise<T> {
  return read<T>(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
}

export function appError(error: unknown): string {
  return error instanceof Error ? error.message : 'Something went wrong. Try again.'
}
