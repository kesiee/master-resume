# Section: Honors and Awards

## Purpose
Lists competitive awards, scholarships, and recognition that distinguish you from other candidates — especially relevant for new graduates or candidates targeting prestige-conscious employers.

## JSONB Structure
```json
{
  "entries": [
    {
      "award": "Award name",
      "issuer": "Organization or institution that granted the award",
      "year": 2022,
      "context": "What did you win this for? How competitive was it (acceptance rate, number of applicants)? What does it demonstrate? (1-2 sentences)"
    }
  ]
}
```

## Validation Rules
- Target total words: 50–200
- Include only meaningful competitive awards — not participation trophies

## User-Facing Writing Prompt
List awards that genuinely distinguish you. Include context: "Top 3 of 200 applicants" is more meaningful than just "Award." Competitive scholarships, hackathon wins, and academic honors belong here. Employee of the month from 5 years ago does not.

## LLM Context
Honors section is included in tailored resume only when:
1. The candidate is a student or recent graduate (within 3 years)
2. Award is directly domain-relevant (e.g., best ML paper at ACL)
3. Award is highly prestigious (NSF, Rhodes Scholar, etc.)

## Example Content
```json
{
  "entries": [
    {
      "award": "NSF Graduate Research Fellowship",
      "issuer": "National Science Foundation",
      "year": 2020,
      "context": "Competitive fellowship awarded to top 12% of graduate school applicants nationwide. Provided 3 years of full funding and academic freedom to pursue independent research."
    },
    {
      "award": "1st Place — PayHack 2021",
      "issuer": "Stripe Developer Hackathon",
      "year": 2021,
      "context": "Won first place among 120 teams for building a real-time payment fraud detection prototype using ML embeddings. Judged by Stripe engineering leadership."
    }
  ]
}
```

## Common Mistakes
- Listing employee recognition that is routine or non-competitive
- No context for how competitive the award was
- Including honors from high school when you have college/professional ones
