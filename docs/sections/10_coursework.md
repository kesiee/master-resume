# Section: Relevant Coursework

## Purpose
Lists significant courses taken outside of or in addition to the degree program — particularly useful for career changers, bootcamp graduates, or candidates supplementing gaps in their formal education.

## JSONB Structure
```json
{
  "courses": [
    {
      "name": "Distributed Systems",
      "institution": "MIT OpenCourseWare / University name / Platform",
      "year": 2022,
      "relevance": "How does this course apply to the jobs you're targeting? What did you build or learn that is directly applicable? (1-2 sentences)"
    }
  ]
}
```

## Validation Rules
- Include only courses not obvious from the degree section
- Target: 3–6 courses maximum
- Target words total: 100–200

## User-Facing Writing Prompt
List courses that are directly relevant to your target roles and not already covered by your degree. This section is most valuable for candidates who:
- Changed careers and have formal training outside their degree
- Are recent graduates with meaningful MOOCs or online certificates
- Have specialized coursework relevant to a specific target role

Skip this section if your degree already covers the relevant technical ground.

## LLM Context
Coursework section supplements education. Include only when:
1. Courses are directly relevant to JD required_skills
2. The candidate is junior or making a career transition
3. Courses are from reputable sources (MIT OCW, Stanford, CMU, Coursera specializations)

## Example Content
```json
{
  "courses": [
    {
      "name": "CS144: Introduction to Computer Networking",
      "institution": "Stanford (via YouTube + course materials)",
      "year": 2021,
      "relevance": "Implemented TCP/IP stack from scratch in C++. Core foundation for understanding the network layer in my distributed systems work."
    },
    {
      "name": "Fast.ai Practical Deep Learning",
      "institution": "Fast.ai",
      "year": 2022,
      "relevance": "Hands-on deep learning with PyTorch. Built image classifiers, NLP models, and tabular data models. Applied techniques in the fraud detection ML project at Acme."
    }
  ]
}
```

## Common Mistakes
- Including introductory courses that your degree already covered (redundant)
- Listing a course without explaining what you learned or built
- Listing 10+ courses — quality over quantity; pick the most relevant
- Treating this as a substitute for the skills section
