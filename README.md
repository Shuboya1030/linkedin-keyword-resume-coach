# LinkedIn Keyword Resume Coach

A Claude Code skill for optimizing resumes with current LinkedIn job-market keywords.

This skill helps users stop guessing what to put on a resume. Instead, it scans recent LinkedIn job postings for a target industry + role combination, extracts recurring hard skills, soft skills, tools, and domain keywords, then turns the market signal into resume guidance.

The workflow is based on repeated resume coaching projects and now covers the full path: market scan, story extraction, gap analysis, resume rewrite, and final resume assembly.

## Core idea

A resume is not just a self-introduction. It is a matching document.

Before rewriting bullets, first ask:

> What does the market currently ask for?

## Example inputs

- Autonomous driving Product Manager
- FinTech AI Engineer
- Digital Health AI PM
- Trust & Safety Product Manager
- AI Infrastructure Product Manager

## Output

The workflow can produce:

- raw LinkedIn job list
- extracted skills CSV
- ranked hard skills
- ranked soft skills
- tools / technologies
- resume keyword gaps
- suggested rewrite direction
- before / after resume bullet suggestions based on real experience

## Repository structure

```text
linkedin-keyword-resume-skill/
├── SKILL.md
├── README.md
├── references/
│   └── workflow.md
├── examples/
│   └── report-template.md
└── scripts/
    └── linkedin_keyword_scan.py
```

## Quick start

```bash
python scripts/linkedin_keyword_scan.py \
  --keywords "AI Product Manager" \
  --location "United States" \
  --count 50 \
  --time-filter r1209600 \
  --out out
```

Time filters:

- `r86400` — past 24 hours
- `r604800` — past week
- `r1209600` — past two weeks
- `r2592000` — past month

## Important note

LinkedIn guest endpoints may change or rate-limit requests. Treat scans as a best-effort sample of recent market language, not as a complete representation of the entire job market.

## Philosophy

Do not stuff keywords.

Translate real experience into the language employers are currently using.
