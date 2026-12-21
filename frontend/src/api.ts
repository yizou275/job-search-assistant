import type { AnalysisResult, Language } from './types'

const UNREACHABLE = 'Cannot reach the backend. Check that it is running on port 8000.'

export async function analyze(jd: string, language: Language): Promise<AnalysisResult> {
  const response = await fetch('/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ jd, language }),
  }).catch(() => {
    throw new Error(UNREACHABLE)
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    if (typeof body?.detail === 'string') throw new Error(body.detail)
    if (response.status === 422) throw new Error('The job description must be 1 to 50,000 characters.')
    // The dev proxy answers 500 or 502 with no detail when the backend is down.
    if (response.status >= 500) throw new Error(`${UNREACHABLE} (HTTP ${response.status})`)
    throw new Error(`HTTP ${response.status}`)
  }
  return response.json()
}
