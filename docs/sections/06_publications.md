# Section: Publications

## Purpose
Lists academic or professional publications, demonstrating research depth and domain expertise to recruiters and hiring managers at research-heavy organizations.

## JSONB Structure
```json
{
  "publications": [
    {
      "title": "Full paper title as it appears in the publication",
      "authors": "Last, F., Last, F. — your name should appear exactly as it does in the paper",
      "venue": "Conference name / Journal name / Workshop (e.g. NeurIPS 2022, VLDB Journal)",
      "year": 2022,
      "url": "DOI URL or arxiv link",
      "contribution": "What was YOUR specific contribution to this paper? Did you design the experiments, write the proofs, implement the system? (2-3 sentences)",
      "impact": "Citation count if notable (e.g. 50+), workshop acceptance rate, how this work influenced subsequent research or practice. (1-2 sentences)"
    }
  ]
}
```

## Validation Rules
- Required per publication: title, venue, year
- Recommended: url, contribution
- Target words per publication: 50–150

## User-Facing Writing Prompt
List each paper with its full citation information. More importantly, describe what YOU personally contributed — not just "I was a co-author" but which parts of the work were yours. If the paper has been cited or influenced other work, mention it.

## LLM Context
Publications section lists academic work. When generating tailored resume content:
1. Include publications only when the JD requires research experience or explicitly lists research as valued
2. List as a simple citation format with contribution note
3. For ML/research roles: include all publications; for pure engineering: include only if highly relevant

## Example Content
```json
{
  "publications": [
    {
      "title": "Efficient Federated Learning Under Heterogeneous Network Conditions",
      "authors": "Chen, A., Kim, S., Patel, R.",
      "venue": "NeurIPS 2022",
      "year": 2022,
      "url": "https://arxiv.org/abs/2210.12345",
      "contribution": "Led the system implementation and ran all distributed training experiments. Designed the novel gradient compression algorithm that is the core contribution. Kim provided theoretical analysis; Patel handled dataset curation.",
      "impact": "87 citations as of 2024. Approach adopted in two follow-up papers from MIT and CMU. Code open-sourced with 340 GitHub stars."
    }
  ]
}
```

## Common Mistakes
- Not specifying your individual contribution (assumes you're hiding that it's minor)
- Listing workshop papers as conference papers without clarifying venue type
- Omitting the URL — always include arxiv or DOI when available
