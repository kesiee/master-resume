# Section: Volunteer Work

## Purpose
Documents volunteer experience that demonstrates professional skills, community investment, or values alignment — especially relevant for mission-driven companies.

## JSONB Structure
```json
{
  "entries": [
    {
      "organization": "Organization name",
      "role": "Your volunteer role or title",
      "period": "2020–2022",
      "description": "What did you do? What skills did you apply or develop? Why does this matter professionally or personally? (2-3 sentences)"
    }
  ]
}
```

## Validation Rules
- Target total words: 50–200
- Include only if genuinely meaningful or professionally relevant

## User-Facing Writing Prompt
Describe volunteer work that either uses your professional skills or reflects values relevant to your target roles. Generic charity work listed without context adds little. Volunteering as a technical mentor, building tools for a nonprofit, or leading a community event is worth describing.

## LLM Context
Volunteer section is included only when it adds meaningful signal for the target role. Include when:
1. JD mentions community involvement or values alignment
2. Volunteer work directly uses relevant technical or leadership skills
3. Organization is well-known and demonstrates values fit

## Example Content
```json
{
  "entries": [
    {
      "organization": "Girl Develop It — San Francisco Chapter",
      "role": "Workshop Instructor",
      "period": "2020–2022",
      "description": "Led monthly workshops on Python fundamentals and web development for adult learners entering the tech industry. Developed curriculum for beginner and intermediate tracks. Approximately 200 students attended over 2 years."
    }
  ]
}
```

## Common Mistakes
- Listing volunteering with no professional connection (e.g., "cleaned up local park")
- Not explaining what you actually did (just listing the organization name)
- Including outdated or one-time volunteer activities from 10+ years ago
