# Section: Personal Information

## Purpose
Provides the recruiter and LLM with structured contact details to use as the document header — no prose is generated from this section.

## JSONB Structure
```json
{
  "name": "Full legal name as it should appear on the resume",
  "email": "Professional email address (avoid cute usernames)",
  "phone": "Phone number with country code, e.g. +1-555-123-4567",
  "location": "City, State — or 'Remote' if fully remote",
  "linkedin": "linkedin.com/in/username (omit https://)",
  "github": "github.com/username (optional but strongly recommended for tech roles)",
  "portfolio": "yoursite.com — optional personal site or portfolio",
  "website": "Any other relevant URL — personal blog, published work, etc."
}
```

## Validation Rules
- Required fields: name, email
- Recommended: linkedin
- Word count not tracked — structured data, not prose
- Email must be professional (not company-issued — you'll leave companies)

## User-Facing Writing Prompt
Your contact information. Use a professional email address you control long-term. LinkedIn and GitHub links are strongly recommended for technical roles — recruiters check them before calling. Location affects remote-eligible jobs; list "Remote" if you're flexible.

## LLM Context
Personal section provides contact details only. Do not generate prose from this section. Use name, email, phone, location, linkedin, and github to populate the document header. This section is never rewritten — it is copied verbatim into the generated resume.

## Example Content
```json
{
  "name": "Alex Chen",
  "email": "alex.chen@gmail.com",
  "phone": "+1-415-555-0147",
  "location": "San Francisco, CA",
  "linkedin": "linkedin.com/in/alexchen",
  "github": "github.com/alexchen",
  "portfolio": "alexchen.dev"
}
```

## Common Mistakes
- Using a work email (you lose it when you leave)
- Listing full address instead of just City, State
- Omitting GitHub when applying to technical roles
- LinkedIn URL with the default numeric ID (customize it)
