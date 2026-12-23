import type { AnalysisResult, Check } from './types'

const LEVEL_STYLE: Record<Check['level'], string> = {
  pass: 'bg-green-100 text-green-900',
  not_mentioned: 'bg-slate-200 text-slate-700',
  unclear: 'bg-yellow-200 text-yellow-900',
  stretch: 'bg-amber-100 text-amber-900',
  low: 'bg-orange-200 text-orange-900',
  blocker: 'bg-red-100 text-red-900',
}

export default function ResultView({ result }: { result: AnalysisResult }) {
  const { job, recommendation, direction, company_info } = result
  const checks: [string, Check][] = [
    ['Sponsorship', result.sponsorship],
    ['Experience', result.experience],
    ['Education', result.education],
    ['Timing', result.timing],
  ]

  return (
    <section className="space-y-4 rounded-lg border border-slate-200 bg-white p-4 break-words">
      {result.warnings.map((warning, index) => (
        <p key={index} className="rounded bg-amber-100 p-2 text-sm text-amber-900">
          {warning}
        </p>
      ))}
      <div>
        <p className="text-xl font-semibold">
          {recommendation.verdict}
          {checks.some(([, check]) => check.level === 'unclear') && (
            <span className="ml-2 rounded bg-yellow-200 px-2 py-1 align-middle text-sm font-normal text-yellow-900">
              Needs confirmation
            </span>
          )}
        </p>
        <p>{[job.title, job.company, job.location].filter(Boolean).join(' · ')}</p>
        <p className="text-slate-600">{recommendation.summary}</p>
      </div>
      <div className="flex flex-wrap gap-2 text-sm">
        {checks.map(([label, check]) => (
          <span key={label} className={`rounded px-2 py-1 ${LEVEL_STYLE[check.level]}`}>
            {label}: {check.level}
          </span>
        ))}
        <span className="rounded bg-blue-100 px-2 py-1 text-blue-900">
          Direction: {direction.primary}
        </span>
      </div>
      <dl className="space-y-2 text-sm">
        {checks.map(([label, check]) => (
          <div key={label}>
            <dt className="font-medium">{label}</dt>
            <dd>{check.reason}</dd>
            {check.quotes.map((quote, index) => (
              <dd key={index} className="border-l-2 border-slate-300 pl-2 text-slate-600">
                “{quote}”
              </dd>
            ))}
          </div>
        ))}
      </dl>
      <p className="text-sm text-slate-600">
        {[...direction.secondary, ...result.tags].join(' · ')}
      </p>
      <p className="text-sm">
        Ownership: {result.ownership} · Company: {company_info.size}. {company_info.what_they_do}{' '}
        <span className="text-xs text-slate-500">(unverified)</span>
      </p>
      <ul className="list-disc pl-5 text-sm text-slate-600">
        {recommendation.uncertainties.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </section>
  )
}
