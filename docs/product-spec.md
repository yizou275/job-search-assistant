# Product Spec (MVP)

Paste a job description (JD) and decide within 30 seconds whether to apply and what to emphasize on the resume. The user always makes the final decision and submits applications themselves.

## Scope

- Only full-time roles are evaluated. Internships are labeled "not evaluated in this version".
- One round trip per analysis: **JD text + candidate profile + output language → one JSON result**.
- All facts about the candidate (graduation date, degree, work authorization, sponsorship needs, preferences) come from the local profile. None are hard-coded in prompts or code.

## Verdicts

`strongly_recommend` / `worth_applying` / `stretch` / `low_priority` / `not_eligible`

## Screening rules

Only **required** qualifications can lower or block a verdict. Preferred qualifications never do.

### Skip (`not_eligible`)

- The candidate needs sponsorship now or later, and the JD rules out sponsorship both now and in the future.
- The JD requires citizenship, permanent residency, "US person" status, or a security clearance that the candidate's status does not satisfy.
- The JD requires 3+ years of experience and does not say internships or academic projects count.
- The JD requires a degree higher than the candidate has or will have at graduation (for example, a required Master's or PhD for a Bachelor's candidate).
- The graduation window excludes the candidate's graduation date.
- The required start date is earlier than the candidate's graduation date. If there are several start cohorts and any is on or after graduation, do not skip.

Every skip must quote the JD, and the backend verifies that the quote appears in the JD. If verification fails, the verdict becomes `low_priority` with a warning to check manually.

### Capped at `low_priority`

- The JD says "we do not sponsor visas" without mentioning the future, and the candidate needs sponsorship.
- The JD requires 1+ years of professional experience and does not say internships count.
- "Master's or equivalent experience" for a candidate without a Master's (mark as needing confirmation).
- "Start immediately / ASAP" with no date, unless the JD explicitly welcomes the candidate's graduating class.

### Capped at `stretch`

- The JD asks for 1–2 years of experience, without the word "professional" and without mentioning internships.

### Flag only (no effect on the verdict)

- "Must be authorized to work in the US" with nothing about sponsorship: likely fine, needs confirmation.
- Sponsorship is not mentioned: label it `not_mentioned`. Never assume the employer does not sponsor.
- A security clearance that is only preferred.
- Location does not match the candidate's preferences.

### Pass

- The experience range starts at 0 (for example, "0–2 years").
- Any number of years, when the JD explicitly counts internships or academic projects.
- The JD explicitly welcomes the candidate's work authorization or offers sponsorship. If it also rules out future sponsorship, the skip rule wins.
- "Bachelor's or Master's" and "Master's preferred".
- When requirements differ by degree (for example, "BS + 2 years or MS + 0 years"), use the tier that matches the candidate's degree.
- The major is not used as a filter.

### How the verdict is computed

1. If any skip rule matches, the verdict is `not_eligible`.
2. Otherwise start from technical fit: `strong` → `strongly_recommend`, `moderate` → `worth_applying`, `weak` → `stretch`.
3. If the JD explicitly targets new grads or the candidate's graduating class, raise the verdict one level and tag it.
4. Apply the caps above last. The new grad boost never exceeds a cap.

## Output

```json
{
  "job": {"title": "", "company": "", "location": "", "type": "full_time", "salary": null, "summary": ["up to three lines on responsibilities"]},
  "recommendation": {"verdict": "", "new_grad": false, "summary": "", "uncertainties": []},
  "sponsorship": {"status": "", "evidence": [], "note": ""},
  "experience": {"status": "", "evidence": [], "note": ""},
  "education": {"status": "", "evidence": [], "note": ""},
  "technical_fit": {"level": "", "matched": [], "missing_required": [], "missing_preferred": [], "transferable": []},
  "resume_focus": {"highlight": [{"experience_id": "", "emphasize": ""}], "deprioritize": []}
}
```

Information missing from the JD is `null` or "not mentioned"; never guess. Resume suggestions may only reference experience IDs that exist in the profile.

## Candidate profile

A local JSON file, edited by hand and never committed.

- Education: school, degree, graduation date, coursework
- Work authorization: current status and whether sponsorship is needed now or later
- Skills: languages, frameworks, data, tools
- Experiences: internships and projects, each with an ID, technologies, and factual bullet points
- Preferences: target roles, locations, dealbreakers

## UI and language

- The verdict is shown at the top, with four indicators: sponsorship, experience, education, technical fit.
- The output language is chosen before analysis: Chinese (default) or English. Quotes from the JD stay in the original English.
