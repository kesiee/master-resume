# Section: Languages

## Purpose
Lists human languages spoken with proficiency levels — relevant for international teams, global companies, or roles with language requirements.

## JSONB Structure
```json
{
  "languages": [
    {
      "language": "Spanish",
      "proficiency": "native|fluent|professional|conversational|basic"
    }
  ]
}
```

### Proficiency Definitions
- `native` — grew up speaking this language; full fluency in all contexts
- `fluent` — can conduct meetings, write documents, and have nuanced conversations
- `professional` — can handle work-related conversations and written communication competently
- `conversational` — can handle everyday conversations; struggle with technical or formal contexts
- `basic` — can understand and produce simple phrases; not suitable for work contexts

## Validation Rules
- Always list English if applying to English-speaking companies as a non-native speaker
- Target total words: 20–50 (this section is intentionally brief)

## User-Facing Writing Prompt
List languages you speak and your honest proficiency level. Be accurate — over-claiming is easily discovered in an interview or on the job. If you're conversational but not professional in a language, say conversational.

## LLM Context
Languages section is included in tailored resume only when:
1. JD explicitly requires or prefers bilingual or multilingual candidates
2. The company serves international markets and the language is relevant
3. For non-English-speaking markets, always include if applicable

## Example Content
```json
{
  "languages": [
    {
      "language": "English",
      "proficiency": "native"
    },
    {
      "language": "Mandarin",
      "proficiency": "fluent"
    },
    {
      "language": "Spanish",
      "proficiency": "conversational"
    }
  ]
}
```

## Common Mistakes
- Claiming fluency in a language you learned in high school but haven't used in 10 years
- Listing "English: native" when native English is assumed (omit for US/UK applications unless you have other languages)
- Using vague terms like "intermediate" instead of the defined proficiency values
