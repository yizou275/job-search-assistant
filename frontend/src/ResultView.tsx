import type { AnalysisResult, Check } from './types'

const STATUS_STYLE: Record<Check['status'], string> = {
  pass: 'bg-green-100 text-green-900',
  caution: 'bg-amber-100 text-amber-900',
  blocker: 'bg-red-100 text-red-900',
  not_mentioned: 'bg-slate-200 text-slate-700',
}

export default function ResultView({ result }: { result: AnalysisResult }) {
  const { job, recommendation, direction, company_info } = result
  const checks: [string, Check][] = [
    ['Sponsorship', result.sponsorship],
    ['Experience', result.experience],
    ['Education', result.education],
  ]

  return (
    <section className="space-y-4 rounded-lg border border-slate-200 bg-white p-4 break-words">
      {result.warnings.map((warning, index) => (
        <p key={index} className="rounded bg-amber-100 p-2 text-sm text-amber-900">
          {warning}
        </p>
      ))}
      <div>
        <p className="text-xl font-semibold">{recommendation.verdict}</p>
        <p>{[job.title, job.company, job.location].filter(Boolean).join(' · ')}</p>
        <p className="text-slate-600">{recommendation.summary}</p>
      </div>
      <div className="flex flex-wrap gap-2 text-sm">
        {checks.map(([label, check]) => (
          <span key={label} className={`rounded px-2 py-1 ${STATUS_STYLE[check.status]}`}>
            {label}: {check.status}
          </span>
        ))}
        <span className="rounded bg-blue-100 px-2 py-1 text-blue-900">
          Direction: {direction.primary}
        </span>
      </div>
      <p className="text-sm text-slate-600">
        {[...direction.secondary, ...result.tags].join(' · ')}
      </p>
      <p className="text-sm">
        Ownership: {result.ownership} · Company: {company_info.size}. {company_info.what_they_do}
      </p>
      <ul className="list-disc pl-5 text-sm text-slate-600">
        {recommendation.uncertainties.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </section>
  )
}
