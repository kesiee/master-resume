# Section: Interests

## Purpose
Signals personality and curiosity, provides interview conversation starters, and can demonstrate domain alignment — but only when the interests are specific and genuine.

## JSONB Structure
```json
{
  "interests": [
    {
      "interest": "Short label for the interest",
      "description": "Optional: 1 sentence that makes it specific and interesting, or shows professional relevance."
    }
  ]
}
```

## Validation Rules
- Target: 3–6 interests
- Target total words: 30–100
- The description field is optional but strongly recommended for anything non-obvious

## User-Facing Writing Prompt
Only include interests that are either:
(a) Genuinely interesting to talk about in an interview — something you could discuss for 10 minutes enthusiastically
(b) Relevant to target roles and companies

"Hiking and cooking" is generic filler that every resume has. "Maintaining a 500-star CLI tool" or "competitive chess (USCF 1850 rating)" is specific and interesting.

## LLM Context
Interests section is included in tailored resume only sparingly. Include when:
1. The company has strong culture values where interests signal fit
2. An interest is directly relevant to the role (e.g., open source maintainer applying to GitHub)
3. The candidate is early career and interests add personality

Keep to 3-5 one-liners maximum. Never include in resume if the list is generic.

## Example Content
```json
{
  "interests": [
    {
      "interest": "Open source development",
      "description": "Maintainer of PayTrace (400+ stars), a distributed tracing library for Python async applications."
    },
    {
      "interest": "Competitive programming",
      "description": "Active on Codeforces (rating: 1842, Expert). Use it to stay sharp on algorithms and data structures."
    },
    {
      "interest": "Technical writing",
      "description": "Write about distributed systems and Python internals at alexchen.dev — 2,000+ monthly readers."
    },
    {
      "interest": "Distance running",
      "description": null
    }
  ]
}
```

## Common Mistakes
- "Hiking, cooking, reading, traveling" — this is on 90% of resumes and signals nothing
- Listing interests without any specificity ("music" vs. "jazz piano, played at SF Jazz Festival 2022")
- Including controversial or divisive interests that could create bias
- More than 6 interests — this section should be brief
