# Section: Education

## Purpose
Provides educational background context beyond the degree name and dates, so the LLM can highlight relevant coursework, research, or achievements when targeting specific roles.

## JSONB Structure (per education entry — stored in `education` table)
```json
{
  "context": "What was the program environment? Research university or teaching-focused? Cohort size? Any notable aspects of the program? (1-2 sentences)",
  "thesis_or_capstone": "If applicable: what was your thesis or capstone project? What problem, what approach, what result? Any publication or deployment? (2-4 sentences)",
  "relevant_coursework": "3-5 courses most relevant to your target roles, with a sentence on what you learned or built in each. Only courses not obvious from the degree name. (2-4 sentences)",
  "achievements": "GPA if above 3.5, honors, dean's list, fellowships, teaching assistantships, research positions, competitive scholarships. (1-3 sentences)",
  "why_it_mattered": "What thinking frameworks, research skills, or specific knowledge from this degree do you still apply in your work? (1-2 sentences)"
}
```

## Validation Rules
- Required fields in JSONB: none (degree, institution, field_of_study, dates are structured columns)
- Recommended: relevant_coursework if targeting technical roles; thesis_or_capstone if graduate
- Target words per entry: 100–200

## User-Facing Writing Prompt
Go beyond listing your degree. What did you actually study, build, or research? What skills or ways of thinking came from this education that you still use in your work? If you did research, what was it about? If you had a capstone project, describe it as you would a work project.

## LLM Context
Education entries contain rich prose about the academic experience. When generating tailored content:
1. Include relevant_coursework only when courses match JD domain or required skills
2. Mention thesis/capstone research if the domain overlaps with the target role
3. Include GPA or honors only if explicitly strong (above 3.5) or required by JD
4. For junior candidates, education section carries more weight — expand detail
5. For candidates with 5+ years experience, keep education brief unless highly relevant

## Example Content (Graduate)
```json
{
  "context": "Top-10 CS research university with strong ML and systems groups. Worked in the Distributed Systems Lab under Professor Sarah Kim. Cohort of 12 PhD students.",
  "thesis_or_capstone": "Thesis: 'Efficient Federated Learning Under Heterogeneous Network Conditions.' Developed a novel gradient compression algorithm reducing communication overhead by 73% while maintaining within 2% of centralized training accuracy. Results published at NeurIPS 2022.",
  "relevant_coursework": "Distributed Systems (built a Raft consensus implementation from scratch). Advanced ML (PyTorch, federated learning). Operating Systems (kernel development in C). Database Systems (built a simple B-tree storage engine).",
  "achievements": "NSF Graduate Research Fellowship (2020). Teaching assistant for undergraduate Algorithms course (2021). Dean's Fellowship for academic merit.",
  "why_it_mattered": "The PhD gave me the ability to read and implement research papers quickly and to reason rigorously about distributed systems consistency guarantees — skills I use weekly in my current role."
}
```

## Common Mistakes
- Listing the degree and nothing else
- Listing every course taken rather than the 3-5 most relevant
- Mentioning GPA below 3.5 (omit it if below)
- Not describing thesis/capstone if you have one — this is a differentiator
