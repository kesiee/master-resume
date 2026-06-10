# Section: Certifications

## Purpose
Lists professional certifications with context about what skills they demonstrate and where those skills have been applied — going beyond a credential list.

## JSONB Structure
```json
{
  "certifications": [
    {
      "name": "Official certification name",
      "issuer": "AWS, Google Cloud, HashiCorp, etc.",
      "year_obtained": 2023,
      "expiry_year": 2026,
      "credential_id": "Optional: credential verification ID or URL",
      "what_it_demonstrates": "What skills does this certification prove you have? What topics does it cover? (1-2 sentences)",
      "why_pursued": "Why did you get this cert? Project requirement, job transition, personal goal, employer sponsored? (1 sentence)",
      "how_used": "Have you applied these skills in production? In what context? (1-2 sentences)"
    }
  ]
}
```

## Validation Rules
- Required per certification: name, issuer, year_obtained
- Target words per certification: 50–100

## User-Facing Writing Prompt
List your certifications but go beyond the name and year. Explain what the cert demonstrates and whether you've used those skills in production. A cert you've applied is far more valuable than one you passed for the paper qualification.

## LLM Context
Certifications section lists professional credentials. When generating tailored content:
1. Include certifications only when JD mentions certification requirements or when the certification is directly relevant to required_skills
2. List name, issuer, and year in a simple format
3. Include the what_it_demonstrates context when it reinforces JD requirements

## Example Content
```json
{
  "certifications": [
    {
      "name": "AWS Solutions Architect — Professional",
      "issuer": "Amazon Web Services",
      "year_obtained": 2022,
      "expiry_year": 2025,
      "credential_id": "AWS-PSA-12345",
      "what_it_demonstrates": "Deep knowledge of AWS architecture patterns: multi-region HA, cost optimization, network design, and security. Covers EC2, RDS, S3, VPC, IAM, CloudFormation, and Kubernetes on EKS.",
      "why_pursued": "Employer sponsored as part of our team's cloud migration initiative.",
      "how_used": "Applied these patterns designing the multi-region architecture for our payment processing service. Led the VPC design and IAM policy structure for the team."
    }
  ]
}
```

## Common Mistakes
- Listing an expired certification (update or omit)
- Listing a cert you got years ago for a role you no longer target
- No context about how the skills were applied — cert with no production use is weak
