# Product Spec (MVP)

Paste a job description (JD) and decide within 30 seconds whether to apply based on eligibility rules and a quick read of the role. The user always makes the final decision and submits applications themselves.

## Scope

- Only full-time roles are evaluated. Internships are labeled "not evaluated in this version".
- Technical skill matching and resume suggestions are out of scope for now.
- One round trip per analysis: **JD text + candidate profile + output language → one JSON result**.
- All facts about the candidate (graduation date, degree, work authorization, sponsorship needs, preferences) come from the local profile. None are hard-coded in prompts or code.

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

Only **required** qualifications can lower or block a verdict. Preferred qualifications never do.

### Skip (`blocker`)

- The candidate needs sponsorship now or later, and the JD rules out sponsorship both now and in the future.
- The JD requires citizenship, permanent residency, "US person" status, or a security clearance that the candidate's status does not satisfy.
- The JD requires 3+ years of experience and does not say internships or academic projects count.
- The JD requires a degree higher than the candidate has or will have at graduation (for example, a required Master's or PhD for a Bachelor's candidate).
- The graduation window excludes the candidate's graduation date.
- The required start date is earlier than the candidate's graduation date. If there are several start cohorts and any is on or after graduation, do not skip.

Every blocker must quote the JD. The backend checks each quote, ignoring case, spacing, and curly punctuation. A blocker with no quote or a quote that is not in the JD is downgraded to `low` with a warning. Unmatched quotes on other levels only add a warning.

### Level `low`

- The JD says "we do not sponsor visas" without mentioning the future, and the candidate needs sponsorship.
- The JD requires 1+ years of professional experience and does not say internships count.
- "Master's or equivalent experience" for a candidate without a Master's (mark as needing confirmation).
- "Start immediately / ASAP" with no date, unless the JD explicitly welcomes the candidate's graduating class.

### Level `stretch`

- The JD asks for 1–2 years of experience, without the word "professional" and without mentioning internships.

### No effect on the verdict

- "Must be authorized to work in the US" with nothing about sponsorship: `unclear` (likely fine, needs confirmation).
- Sponsorship is not mentioned: label it `not_mentioned`. Never assume the employer does not sponsor.
- A security clearance that is only preferred: `unclear`.
- Location does not match the candidate's preferences: noted in the uncertainties.

### Pass

- The experience range starts at 0 (for example, "0–2 years").
- Any number of years, when the JD explicitly counts internships or academic projects.
- The JD explicitly welcomes the candidate's work authorization or offers sponsorship. If it also rules out future sponsorship, the skip rule wins.
- "Bachelor's or Master's" and "Master's preferred".
- When requirements differ by degree (for example, "BS + 2 years or MS + 0 years"), use the tier that matches the candidate's degree.
- The major is not used as a filter.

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

Size (`big_tech` / `mid` / `startup` / `unknown`) and one sentence on what the company does, from a light web search (one or two searches) with source links. If nothing reliable is found, or the name is ambiguous, use `unknown` instead of guessing. Company information does not affect the verdict.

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

- The verdict is shown at the top, with indicators for sponsorship, experience, education, timing, plus the role direction.
- The output language is chosen before analysis: Chinese (default) or English. Quotes from the JD stay in the original English.
