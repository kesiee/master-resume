# Section: Leadership

## Purpose
Documents formal and informal leadership roles outside of direct employment — demonstrating ability to lead teams, initiatives, or communities beyond what appears in experience entries.

## JSONB Structure
```json
{
  "entries": [
    {
      "role": "Engineering Lead / Club President / Conference Chair / Mentor",
      "organization": "Name of company (for internal roles), organization, or program",
      "period": "2021–2023",
      "team_size": 5,
      "description": "What did you lead? How many people? What was the scope? What tangible outcome resulted from your leadership? (2-4 sentences)"
    }
  ]
}
```

## Validation Rules
- Target total words: 100–300
- Required per entry: role, organization, period, description

## User-Facing Writing Prompt
Describe formal and informal leadership roles: tech lead responsibilities, mentorship programs, engineering guilds, conference organizing, open source project maintainership, student organizations. Focus on scope, team size, and outcomes — not just the title.

## LLM Context
Leadership section documents roles where the candidate led people or initiatives. When generating content:
1. Include when JD requires leadership experience or mentions "senior" or "lead" level
2. Keep concise: role, organization, period, and 1 bullet on outcome
3. Emphasize team size and outcomes over responsibilities

## Example Content
```json
{
  "entries": [
    {
      "role": "Tech Lead",
      "organization": "Acme Corp — Payments Platform Team",
      "period": "2022–2023",
      "team_size": 5,
      "description": "Led a team of 5 engineers building the company's next-generation payment processing platform. Ran weekly design reviews, owned the technical roadmap, and mentored 2 junior engineers who were both promoted within the year. Delivered the project 3 weeks ahead of schedule."
    },
    {
      "role": "Engineering Mentor",
      "organization": "CodePath.org",
      "period": "2021–Present",
      "team_size": 8,
      "description": "Volunteer mentor for 8 early-career engineers from underrepresented backgrounds in software engineering. Weekly 1-on-1 sessions on career development, technical interview prep, and code review. 6 of 8 mentees are now employed at FAANG or Series B+ startups."
    }
  ]
}
```

## Common Mistakes
- Listing "team lead" without describing what you actually led
- Confusing leadership with management (informal leadership counts)
- No outcomes or impact — describe what changed because of your leadership
