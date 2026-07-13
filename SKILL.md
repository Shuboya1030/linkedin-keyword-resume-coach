---
name: linkedin-keyword-resume-coach
description: This skill should be used when the user asks to "optimize my resume with LinkedIn keywords", "scan LinkedIn job postings", "find current hard skills and soft skills", "market research for resume", "what keywords should I put in my resume", "根据 LinkedIn 岗位改简历", "抓取岗位关键词", or provides a target industry and role combination for resume optimization.
version: 0.1.0
---

# LinkedIn Keyword Resume Coach

Use this skill to help users optimize resumes based on current market demand instead of guessing. The workflow scans recent LinkedIn job postings for a target industry + role combination, extracts recurring hard skills, soft skills, tools, and domain keywords, then translates the keyword report into resume guidance.

The skill answers one core question:

> What is the market asking for right now, and how should the resume reflect it?

---

## Core Principle

Do not start resume optimization from the resume alone.

Start from the market:

1. Define the target role and industry.
2. Read recent job postings.
3. Extract repeated skills, tools, and responsibilities.
4. Identify what the current resume already covers.
5. Identify missing language, missing proof, and weak positioning.
6. Rewrite resume bullets using market language without keyword stuffing.

A resume is not a self-introduction. It is a matching document.

---

## Inputs

Ask for or infer these inputs:

| Input | Example |
|---|---|
| Target industry | autonomous driving, fintech, digital health, AI infrastructure |
| Target role | Product Manager, AI Engineer, Research Scientist, Data PM |
| Location | United States, Canada, Remote, Bay Area |
| Time window | past week, past two weeks, past month |
| Job count | 50–100 by default |
| Resume | PDF, DOCX, Markdown, or pasted text |

If the user only provides a phrase such as “自动驾驶行业的 PM,” convert it into LinkedIn search keywords such as:

- `autonomous driving product manager`
- `autonomous vehicle product manager`
- `ADAS product manager`
- `mobility product manager`

---

## Workflow

### 1. Scan Recent Job Postings

Use `scripts/linkedin_keyword_scan.py` when a live market scan is needed.

The script uses LinkedIn guest job endpoints:

- Search endpoint: `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search`
- Detail endpoint: `https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}`

Collect:

- job title
- company
- location
- time posted
- job description
- seniority
- employment type
- job function
- industry

Prefer recent postings sorted by date. Use the past week or past two weeks when the user asks for “current” or “最近.”

### 2. Extract Skills and Keywords

For each job description, extract:

- hard skills
- soft skills
- tools and technologies
- domain keywords
- responsibilities
- seniority signals
- repeated phrases that appear in job requirements

Group results by frequency:

| Tier | Meaning |
|---|---|
| Must-have | appears repeatedly across many postings |
| Nice-to-have | appears often, but not everywhere |
| Differentiator | appears less often, but can make a candidate stand out |

### 3. Produce a Market Keyword Report

Generate a concise report with:

- top hard skills
- top soft skills
- top tools / platforms
- role-specific keywords
- repeated responsibility language
- example job links
- resume implications

Use `examples/report-template.md` as the output structure.

### 4. Compare Against the Resume

If the user provides a resume, identify:

- keywords already covered well
- market keywords missing from the resume
- skills present in experience but not named clearly
- bullets that should be reframed using market language
- claims that need stronger proof or metrics

Do not blindly insert keywords. Translate actual experience into the language employers currently use.

### 5. Recommend Resume Changes

For each recommendation, explain:

- market signal: what job postings repeatedly ask for
- current resume gap: what is missing or weak
- suggested rewrite direction
- example phrasing

Focus on truthful alignment. Never fabricate experience.

---

## Output Style

Make the report practical and decision-oriented.

Avoid vague advice such as:

- “make the resume stronger”
- “highlight leadership”
- “add AI keywords”

Prefer specific guidance:

- “Add model evaluation language because current AI PM postings repeatedly mention evaluation, benchmarking, accuracy thresholds, human-in-the-loop review, and auditability.”
- “Replace generic ‘built AI features’ with a bullet that names roadmap ownership, model quality evaluation, cross-functional alignment, and user-facing workflow impact.”

---

## Example Use Cases

### Industry + Role Keyword Scan

User asks:

> I want to apply for autonomous driving PM roles. What keywords should my resume include?

Run a LinkedIn keyword scan for autonomous driving / mobility product manager roles, summarize current hard and soft skills, then recommend resume positioning.

### Resume Gap Analysis

User provides a resume and asks:

> Compare my resume against recent AI PM job postings.

Scan current postings, extract keyword priorities, then identify where the resume matches and where it lacks market language.

### Career Pivot

User asks:

> I am moving from research to AI product. What language should I add?

Scan AI PM and applied AI product roles, then translate research experience into product-market language: roadmap, evaluation, user workflow, stakeholder alignment, adoption, and business impact.

---

## Additional Resources

- `references/workflow.md` — detailed workflow and market-scan logic
- `references/full-resume-workflow.md` — end-to-end resume workflow from market scan to final resume
- `references/resume-rewrite.md` — how to turn market keywords into truthful resume bullets
- `examples/report-template.md` — recommended output format
- `scripts/linkedin_keyword_scan.py` — configurable LinkedIn job scan script

---

## Guardrails

- Do not claim the scan represents the entire market. It represents sampled recent LinkedIn postings.
- Do not fabricate skills the user does not have.
- Do not recommend keyword stuffing.
- Do not overfit the resume to one job unless the user asks for a specific application.
- Always distinguish market signal from resume rewrite recommendation.
- Treat LinkedIn scraping as best-effort; endpoints may change or rate-limit requests.
