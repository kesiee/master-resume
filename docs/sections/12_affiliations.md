# Section: Professional Affiliations

## Purpose
Lists membership in professional organizations and standards bodies, signaling engagement with the broader professional community and commitment to the field.

## JSONB Structure
```json
{
  "memberships": [
    {
      "organization": "ACM, IEEE, USENIX, Python Software Foundation, etc.",
      "role": "Member / Senior Member / Chair / Committee Member / etc.",
      "since": 2020,
      "involvement": "Description of active involvement beyond paying dues. (1 sentence)"
    }
  ]
}
```

## Validation Rules
- Target total words: 50–150
- Only include if actively engaged — membership alone without involvement is weak

## User-Facing Writing Prompt
List professional organizations you actively participate in — not just memberships. Serving on a committee, reviewing papers, or presenting at events is meaningful. Paying dues without engagement is not worth listing.

## LLM Context
Affiliations section is rarely included in tailored resumes unless the JD explicitly values community engagement or the candidate is senior/research-focused. Include for academic or research roles.

## Example Content
```json
{
  "memberships": [
    {
      "organization": "ACM (Association for Computing Machinery)",
      "role": "Senior Member",
      "since": 2019,
      "involvement": "Program committee member for SIGMOD 2023. Reviewed 12 papers on distributed database systems."
    },
    {
      "organization": "Python Software Foundation",
      "role": "Contributing Member",
      "since": 2021,
      "involvement": "Volunteer at PyCon 2022 and 2023. Contributed two accepted PEPs for type system improvements."
    }
  ]
}
```

## Common Mistakes
- Listing memberships with no involvement ("Member since 2018" tells nothing)
- Listing organizations not relevant to your target field
