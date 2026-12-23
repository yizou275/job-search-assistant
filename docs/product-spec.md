# Product Spec (MVP)

Paste a job description (JD) and decide within 30 seconds whether to apply based on eligibility rules and a quick read of the role. The user always makes the final decision and submits applications themselves.

## Scope

- Only full-time roles are evaluated. Internships are labeled "not evaluated in this version".
- Technical skill matching and resume suggestions are out of scope for now.
- One round trip per analysis: **JD text + candidate profile + output language → one JSON result**.
- Dates, degree, and preferences come from the local profile. The work authorization rules are written for one kind of candidate: needs sponsorship, not a citizen or permanent resident, no security clearance.

## Who decides what

- The LLM reads the JD and judges each of four checks (sponsorship and work authorization, experience, education, timing) by the screening rules below. Each check has a level, a short reason, and verbatim quotes.
- The backend verifies the quotes and computes the verdict from the levels and the role direction.
- The LLM receives the JD plus the profile's education, work authorization, and preferred locations. It never receives names or resumes. Preferred directions are used only by the backend.

### Levels

| Level | Meaning | Caps the verdict at |
|---|---|---|
| `pass` | Meets the requirement | no cap |
| `not_mentioned` | The JD says nothing | no cap |
| `unclear` | Stated, but vague, contradictory, or not covered by the rules; the user should check | no cap, highlighted |
| `stretch` | Possible but a reach | `stretch` |
| `low` | Clear risk | `low_priority` |
| `blocker` | Hard mismatch | `not_eligible` |

The LLM also reports the input quality: `complete`, `partial` (show the result with a warning), or `not_a_jd` (return an error instead of a verdict).

## Verdicts

`strongly_recommend` / `worth_applying` / `stretch` / `low_priority` / `not_eligible`

## Screening rules

The full wording the LLM follows is in `backend/app/prompt.md`; keep the two in step. Only required qualifications lower a verdict. The exceptions are a preferred security clearance and a preferred Master's or PhD.

| Check | `blocker` | `low` | `stretch` | `unclear` | `pass` |
|---|---|---|---|---|---|
| Sponsorship | Citizenship, residency, "US person", or clearance required; no sponsorship now or in the future; no sponsorship including OPT | "We do not sponsor" without more detail; "permanent" or "unrestricted" authorization; clearance preferred | No sponsorship, but OPT explicitly accepted | Only "must be authorized to work" | Sponsorship offered or OPT welcomed, with no refusal |
| Experience | 2+ professional years; 3+ years of any kind | 1 year or less professional; "1+", "1-2", or 2 years; industry experience or Senior/Staff with no number | 1 year or less, not professional | 3+ years in a role aimed at students; years tied to one technology | Minimum 0; internships or projects count; years only preferred |
| Education | Higher degree required, including "Master's or equivalent" | | Master's or PhD preferred | Must be enrolled or return to school | Candidate's degree accepted |
| Timing | Graduation window excludes the candidate; start required before graduation | Immediate start with no date; degree required at application | | Start time too coarse to compare | Window and start date fit |

- A check the JD says nothing about is `not_mentioned`. Never assume the employer does not sponsor.
- Tiers by degree use the candidate's degree. Among alternative ways to qualify, use the most favorable.
- Immediate start is `pass` if the JD welcomes the candidate's graduating class. Several start cohorts are fine if any is after graduation.
- The major is not a filter, and GPA requirements are ignored.
- A location outside the preferred ones is noted in the uncertainties only.

Within one check: a specific exception overrides the general rule; separate requirements take the most severe level (`blocker` > `low` > `stretch` > `unclear` > `pass` > `not_mentioned`); contradicting statements about one requirement are `unclear`.

Every blocker must quote the JD. The backend checks each quote, ignoring case, spacing, and curly punctuation. A blocker with no quote or a quote that is not in the JD is downgraded to `low` with a warning. Unmatched quotes on other levels only add a warning.

### How the verdict is computed

1. An internship, or any `blocker`, gives `not_eligible`.
2. Otherwise start from `worth_applying`.
3. Raise it to `strongly_recommend` if the JD explicitly targets new grads or the candidate's graduating class, or if the primary direction is one of the candidate's preferred directions. A direction that is not preferred never lowers the verdict.
4. Apply the strictest cap from the four checks last. No boost exceeds a cap.

## Vibe check

A rough, qualitative read of the role. No scores and no keyword matching.

### Direction

Based on what the person does day to day, not on technology names. Exactly one primary direction and at most two secondary ones. Only the primary direction is compared with the candidate's preferences.

| Value | Main work |
|---|---|
| `backend` | Server logic, APIs, databases, distributed services |
| `frontend` | Web interfaces |
| `full_stack` | Both frontend and backend |
| `mobile` | iOS and Android apps |
| `infra` | Deployment, reliability, cloud, internal platforms |
| `data_engineering` | Data pipelines and warehouses |
| `data_analytics` | Analysis, experiments, decision support |
| `ml` | Training, evaluating, and serving models |
| `ai_application` | Products built on existing models (LLM apps, agents, RAG) |
| `security` | Security engineering |
| `systems` | OS, database internals, compilers, networking, high performance |
| `embedded` | Firmware, drivers, hardware-facing software |
| `solutions` | Customer-facing technical roles (forward deployed, solutions engineering) |
| `other` | Anything else, such as QA or quant |

`tags` holds up to five free-form technology names (for example RAG, Kafka) and does not affect the verdict.

### Ownership

`high` / `normal` / `unclear`, judged from the JD only.

### Company

Size (`big_tech` / `mid` / `startup` / `unknown`) and one sentence on what the company does, from a light web search (one or two searches) with source links. If nothing reliable is found, or the name is ambiguous, use `unknown` instead of guessing. Company information does not affect the verdict. Web search is not connected yet; until it is, company info is always `unknown`.

## Output

```json
{
  "warnings": [],
  "job": {"title": "", "company": "", "location": "", "type": "full_time", "salary": null, "summary": ["up to three lines on responsibilities"]},
  "recommendation": {"verdict": "", "new_grad": false, "summary": "", "uncertainties": []},
  "sponsorship": {"level": "", "reason": "", "quotes": []},
  "experience": {"level": "", "reason": "", "quotes": []},
  "education": {"level": "", "reason": "", "quotes": []},
  "timing": {"level": "", "reason": "", "quotes": []},
  "direction": {"primary": "", "secondary": []},
  "tags": [],
  "ownership": "",
  "company_info": {"size": "", "what_they_do": "", "sources": []}
}
```

Information missing from the JD is `null` or "not mentioned"; never guess.

## Candidate profile

A local JSON file, edited by hand and never committed.

- Education: degree and graduation date
- Work authorization: current status and whether sponsorship is needed now or later
- Preferences: preferred directions and locations

Skills and detailed experiences will be added when skill matching or resume suggestions are in scope.

## UI and language

- The verdict is shown at the top, with indicators for sponsorship, experience, education, timing, plus the role direction. When any check is `unclear`, the verdict carries a "needs confirmation" mark.
- The output language is chosen before analysis: Chinese (default) or English. Quotes from the JD stay in the original English.
