// Mirrors AnalysisResult in backend/app/schemas.py.
export type Language = 'zh' | 'en'

export type Verdict =
  | 'strongly_recommend'
  | 'worth_applying'
  | 'stretch'
  | 'low_priority'
  | 'not_eligible'

export interface Check {
  level: 'pass' | 'not_mentioned' | 'unclear' | 'stretch' | 'low' | 'blocker'
  reason: string
  quotes: string[]
}

export interface AnalysisResult {
  warnings: string[]
  job: {
    title: string | null
    company: string | null
    location: string | null
    type: 'full_time' | 'internship' | 'unknown'
    salary: string | null
    summary: string[]
  }
  recommendation: {
    verdict: Verdict
    new_grad: boolean
    summary: string
    uncertainties: string[]
  }
  sponsorship: Check
  experience: Check
  education: Check
  timing: Check
  direction: { primary: string; secondary: string[] }
  tags: string[]
  ownership: 'high' | 'normal' | 'unclear'
  company_info: {
    size: 'big_tech' | 'mid' | 'startup' | 'unknown'
    what_they_do: string | null
    sources: string[]
  }
}
