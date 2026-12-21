import { useState, type FormEvent } from 'react'
import { analyze } from './api'
import ResultView from './ResultView'
import type { AnalysisResult, Language } from './types'

export default function App() {
  const [jd, setJd] = useState('')
  const [language, setLanguage] = useState<Language>('zh')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await analyze(jd, language))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught))
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">Job Search Assistant</h1>
      <form onSubmit={handleSubmit} className="space-y-3">
        <textarea
          className="h-56 w-full rounded-lg border border-slate-300 bg-white p-3"
          placeholder="Paste a job description"
          value={jd}
          onChange={(event) => setJd(event.target.value)}
        />
        <div className="flex items-center gap-3">
          <button
            type="submit"
            className="rounded-lg bg-slate-900 px-4 py-2 text-white disabled:opacity-40"
            disabled={loading || !jd.trim()}
          >
            {loading ? 'Analyzing…' : 'Analyze'}
          </button>
          <select
            aria-label="Output language"
            className="rounded-lg border border-slate-300 bg-white p-2"
            value={language}
            onChange={(event) => setLanguage(event.target.value as Language)}
          >
            <option value="zh">中文</option>
            <option value="en">English</option>
          </select>
        </div>
      </form>
      {error && (
        <p role="alert" className="rounded-lg bg-red-100 p-3 text-red-800">
          {error}
        </p>
      )}
      {result && <ResultView result={result} />}
    </main>
  )
}
