"""
LLM service — Groq API (OpenAI-compatible).
All external LLM calls go through this class.
No LangChain — direct httpx calls.
"""
import asyncio
import json
import re
import logging
from typing import Union

import httpx

from app.config import settings
from app.services.prompts import (
    JD_PARSE_SYSTEM, JD_PARSE_USER,
    SUMMARY_SYSTEM, SUMMARY_USER,
    EXPERIENCE_BULLETS_SYSTEM, EXPERIENCE_BULLETS_USER,
    SKILLS_PRIORITIZE_SYSTEM, SKILLS_PRIORITIZE_USER,
    PROJECTS_SELECT_SYSTEM, PROJECTS_SELECT_USER,
    COVER_LETTER_SYSTEM, COVER_LETTER_USER,
    OUTREACH_EMAIL_SYSTEM, OUTREACH_EMAIL_USER,
    SKILL_EXTRACT_SYSTEM, SKILL_EXTRACT_USER,
)

logger = logging.getLogger(__name__)


class LLMService:
    """Groq LLM client — OpenAI-compatible API, ultra-fast inference."""

    def __init__(self) -> None:
        self.api_key = settings.GROQ_API_KEY
        self.base_url = settings.GROQ_BASE_URL  # https://api.groq.com/openai/v1
        self.primary = settings.LLM_MODEL_PRIMARY   # llama-3.3-70b-versatile
        self.fast = settings.LLM_MODEL_FAST          # llama-3.1-8b-instant

    async def _call(
        self,
        system: str,
        user: str,
        model: str,
        max_tokens: int = 2048,
    ) -> str:
        """Make a single chat completion call to the Groq API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

    def _parse_json(self, text: str) -> Union[dict, list]:
        """Extract and parse JSON from LLM response, even if wrapped in prose."""
        # Try direct parse first
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        # Try to extract JSON object or array (handles markdown code blocks)
        match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', text)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        raise ValueError(f"No valid JSON in LLM response: {text[:300]}")

    async def parse_job_description(self, jd_text: str) -> dict:
        """Parse a job description into structured fields."""
        user_prompt = JD_PARSE_USER.format(jd_text=jd_text[:6000])
        raw = await self._call(JD_PARSE_SYSTEM, user_prompt, self.fast, max_tokens=1024)
        result = self._parse_json(raw)
        if not isinstance(result, dict):
            raise ValueError("JD parse returned non-dict")
        # Ensure required keys have defaults
        result.setdefault("required_skills", [])
        result.setdefault("preferred_skills", [])
        result.setdefault("key_responsibilities", [])
        result.setdefault("title", "")
        result.setdefault("seniority", "mid")
        return result

    async def generate_summary(self, jd: dict, master: dict) -> str:
        """Generate a 2-3 sentence tailored professional summary."""
        experiences = master.get("experiences", [])
        recent = experiences[0] if experiences else {}
        recent_content = self._flatten_content(recent.get("content", {}) or {})

        # Pass the candidate's full skill names so the LLM can't fabricate others
        all_candidate_skills = self._all_skill_names(master.get("sections", {}))

        impact_raw = str(recent_content.get("impact", "")).strip()

        user_prompt = SUMMARY_USER.format(
            job_title=jd.get("title", "") or "Not specified",
            company_type=jd.get("company_type", "") or "tech",
            domain=jd.get("domain", "") or "software engineering",
            seniority=jd.get("seniority", "") or "mid-level",
            required_skills=", ".join(jd.get("required_skills", [])[:8]) or "Not specified",
            recent_role=recent.get("role", "") or "Not specified",
            recent_company=recent.get("company", "") or "Not specified",
            years_exp=self._estimate_years(experiences),
            top_skills=all_candidate_skills or "(none listed — skip mentioning technologies)",
            key_impact=impact_raw[:300] if impact_raw else "(none available — skip quantified achievements)",
        )
        result = await self._call(SUMMARY_SYSTEM, user_prompt, self.primary, max_tokens=300)
        # Strip any surrounding quotes if the LLM added them
        return result.strip().strip('"').strip("'")

    @staticmethod
    def _flatten_content(content: dict) -> dict:
        """Flatten content.periods into legacy content fields for LLM prompts.

        New experiences store multiple role periods in content.periods.
        Each period has role, start_date, end_date + the 6 text fields.
        We join them so the LLM sees all content, prepending the role header
        so it understands which bullets belong to which period.
        """
        periods = content.get("periods")
        if not periods:
            return content  # already flat (legacy format)

        flat: dict = {}
        for field in ("context", "day_to_day", "technical", "projects", "skills_used", "impact"):
            parts = []
            for p in periods:
                val = (p.get(field) or "").strip()
                if val:
                    role_label = p.get("role", "")
                    header = f"[{role_label}] " if role_label else ""
                    parts.append(f"{header}{val}")
            flat[field] = "\n\n".join(parts)
        return flat

    async def generate_experience_bullets(
        self, exp: dict, jd: dict, num_bullets: int = 4
    ) -> list:
        """Generate ATS-optimized bullet points for one experience entry."""
        content = self._flatten_content(exp.get("content", {}) or {})
        user_prompt = EXPERIENCE_BULLETS_USER.format(
            num_bullets=num_bullets,
            required_skills=", ".join(jd.get("required_skills", [])[:10]),
            domain=jd.get("domain", ""),
            seniority=jd.get("seniority", ""),
            company=exp.get("company", ""),
            role=exp.get("role", ""),
            context=str(content.get("context", ""))[:300],
            day_to_day=str(content.get("day_to_day", ""))[:300],
            technical=str(content.get("technical", ""))[:400],
            projects=str(content.get("projects", ""))[:500],
            skills_used=str(content.get("skills_used", ""))[:300],
            impact=str(content.get("impact", ""))[:300],
        )
        # max_tokens: senior recent role can request 10 bullets (~50 tokens each) → 700 safe ceiling
        raw = await self._call(
            EXPERIENCE_BULLETS_SYSTEM, user_prompt, self.primary, max_tokens=900
        )
        bullets = self._parse_json(raw)
        if not isinstance(bullets, list):
            raise ValueError("Expected JSON array of bullets")
        return [str(b) for b in bullets[:num_bullets]]

    async def prioritize_skills(self, master: dict, jd: dict) -> dict:
        """Select and group skills from master resume that match the JD."""
        skills_section = master.get("sections", {}).get("skills", {})
        skills_content = skills_section.get("content", {}) if skills_section else {}
        skills = skills_content.get("skills", []) if skills_content else []

        # If the candidate has no skills recorded, return empty — never fabricate
        if not skills:
            logger.warning("Skills section is empty — skipping skills prioritization to prevent hallucination")
            return {}

        user_prompt = SKILLS_PRIORITIZE_USER.format(
            required_skills=", ".join(jd.get("required_skills", [])),
            preferred_skills=", ".join(jd.get("preferred_skills", [])),
            domain=jd.get("domain", ""),
            seniority=jd.get("seniority", ""),
            skills_json=json.dumps(skills, indent=2)[:3000],
        )
        raw = await self._call(
            SKILLS_PRIORITIZE_SYSTEM, user_prompt, self.fast, max_tokens=512
        )
        result = self._parse_json(raw)
        if not isinstance(result, dict):
            return {}

        # Safety filter: remove any skill not present in the candidate's own list
        candidate_names = {s["name"].lower() for s in skills if isinstance(s, dict) and s.get("name")}
        filtered = {}
        for category, skill_list in result.items():
            if not isinstance(skill_list, list):
                continue
            kept = [s for s in skill_list if isinstance(s, str) and s.lower() in candidate_names]
            if kept:
                filtered[category] = kept
        return filtered

    async def select_projects(self, master: dict, jd: dict) -> list:
        """Select 2-3 most relevant projects for the target job."""
        projects_section = master.get("sections", {}).get("projects", {})
        projects_content = projects_section.get("content", {}) if projects_section else {}

        user_prompt = PROJECTS_SELECT_USER.format(
            required_skills=", ".join(jd.get("required_skills", [])),
            domain=jd.get("domain", ""),
            projects_json=json.dumps(projects_content, indent=2)[:3000],
        )
        raw = await self._call(
            PROJECTS_SELECT_SYSTEM, user_prompt, self.primary, max_tokens=1024
        )
        result = self._parse_json(raw)
        return result if isinstance(result, list) else []

    async def generate_resume(self, master_data: dict, jd_analysis: dict) -> dict:
        """
        Orchestrate all LLM calls in parallel and assemble the final generated_content dict.
        Returns the complete generated_content JSONB structure.
        """
        experiences = master_data.get("experiences", [])

        # Run independent tasks in parallel for speed
        parallel_tasks = [
            self.generate_summary(jd_analysis, master_data),       # [0]
            self.prioritize_skills(master_data, jd_analysis),      # [1]
            self.select_projects(master_data, jd_analysis),        # [2]
            self.generate_cover_letter(master_data, jd_analysis),  # [3]
            self.generate_outreach_email(master_data, jd_analysis), # [4]
        ]

        # Generate bullets for up to 5 most recent experiences.
        # Bullet count scales by seniority (detected from job title) and recency.
        exp_bullet_tasks = [
            self.generate_experience_bullets(
                exp, jd_analysis,
                num_bullets=self._bullet_count(exp.get("role", ""), is_recent=(i == 0)),
            )
            for i, exp in enumerate(experiences[:5])
        ]

        all_results = await asyncio.gather(
            *parallel_tasks, *exp_bullet_tasks, return_exceptions=True
        )

        summary = all_results[0]
        skills = all_results[1]
        projects = all_results[2]
        cover_letter = all_results[3]
        outreach_email = all_results[4]
        bullets_list = all_results[5:]

        # Handle errors gracefully — log and use empty fallback
        if isinstance(summary, Exception):
            logger.error("Summary generation failed: %s", summary)
            summary = ""
        if isinstance(skills, Exception):
            logger.error("Skills prioritization failed: %s", skills)
            skills = {}
        if isinstance(projects, Exception):
            logger.error("Project selection failed: %s", projects)
            projects = []
        if isinstance(cover_letter, Exception):
            logger.error("Cover letter generation failed: %s", cover_letter)
            cover_letter = ""
        if isinstance(outreach_email, Exception):
            logger.error("Outreach email generation failed: %s", outreach_email)
            outreach_email = ""

        # Assemble experience entries with generated bullets
        experience_out = []
        for i, exp in enumerate(experiences[:5]):
            bullets = bullets_list[i] if i < len(bullets_list) else []
            if isinstance(bullets, Exception):
                logger.error("Bullets failed for exp %d: %s", i, bullets)
                bullets = []
            experience_out.append({
                "company": exp.get("company"),
                "role": exp.get("role"),
                "start_date": str(exp.get("start_date", "")),
                "end_date": str(exp.get("end_date", "")) if exp.get("end_date") else None,
                "is_current": exp.get("is_current", False),
                "location": exp.get("location"),
                "bullets": bullets,
            })

        # Extract personal section
        sections = master_data.get("sections", {})
        personal_section = sections.get("personal", {})
        personal_content = personal_section.get("content", {}) if personal_section else {}

        # Extract education entries
        education_out = [
            {
                "institution": edu.get("institution"),
                "degree": edu.get("degree"),
                "field": edu.get("field_of_study"),
                "graduation_year": str(edu.get("end_date", ""))[:4] if edu.get("end_date") else None,
            }
            for edu in master_data.get("education", [])
        ]

        # Full candidate skill list — used by frontend for JD match scoring
        skills_section = sections.get("skills", {})
        skills_content = (skills_section.get("content", {}) if skills_section else {}) or {}
        all_candidate_skills = [
            s["name"] for s in skills_content.get("skills", [])
            if isinstance(s, dict) and s.get("name")
        ]

        return {
            "personal": personal_content,
            "summary": summary,
            "experience": experience_out,
            "skills": skills,
            "education": education_out,
            "projects": projects,
            "cover_letter": cover_letter,
            "outreach_email": outreach_email,
            "all_candidate_skills": all_candidate_skills,
        }

    async def extract_skills_from_text(self, text: str) -> list:
        """Extract technical skills from freeform experience text. Returns [{name, category}]."""
        if len(text.strip()) < 20:
            return []
        user_prompt = SKILL_EXTRACT_USER.format(text=text[:3000])
        raw = await self._call(SKILL_EXTRACT_SYSTEM, user_prompt, self.fast, max_tokens=512)
        result = self._parse_json(raw)
        if not isinstance(result, list):
            return []
        valid_categories = {
            "programming_languages", "frameworks", "databases",
            "tools", "cloud", "ml", "soft_skills",
        }
        return [
            {
                "name": item["name"],
                "category": item.get("category", "tools") if item.get("category") in valid_categories else "tools",
            }
            for item in result
            if isinstance(item, dict) and item.get("name")
        ]

    async def generate_cover_letter(self, master_data: dict, jd_analysis: dict) -> str:
        """Generate a tailored cover letter."""
        experiences = master_data.get("experiences", [])
        recent = experiences[0] if experiences else {}
        recent_content = self._flatten_content(recent.get("content", {}) or {})
        sections = master_data.get("sections", {})
        personal_content = (sections.get("personal", {}) or {}).get("content", {}) or {}

        name = (
            personal_content.get("full_name")
            or personal_content.get("name")
            or "Candidate"
        )
        impact_raw = str(recent_content.get("impact", "")).strip()
        responsibilities = "\n".join(
            f"- {r}" for r in jd_analysis.get("key_responsibilities", [])[:4]
        )

        user_prompt = COVER_LETTER_USER.format(
            job_title=jd_analysis.get("title", "") or "the position",
            company=jd_analysis.get("company", "") or "your company",
            domain=jd_analysis.get("domain", "") or "this domain",
            required_skills=", ".join(jd_analysis.get("required_skills", [])[:8]),
            key_responsibilities=responsibilities or "(see job description)",
            name=name,
            years_exp=self._estimate_years(experiences),
            recent_role=recent.get("role", "") or "my recent role",
            recent_company=recent.get("company", "") or "my previous company",
            top_skills=self._all_skill_names(sections) or "(see resume)",
            key_impact=impact_raw[:400] if impact_raw else "(not specified)",
        )
        result = await self._call(COVER_LETTER_SYSTEM, user_prompt, self.primary, max_tokens=700)
        return result.strip()

    async def generate_outreach_email(self, master_data: dict, jd_analysis: dict) -> str:
        """Generate a cold outreach email to a recruiter or hiring manager."""
        experiences = master_data.get("experiences", [])
        recent = experiences[0] if experiences else {}
        recent_content = self._flatten_content(recent.get("content", {}) or {})
        sections = master_data.get("sections", {})
        personal_content = (sections.get("personal", {}) or {}).get("content", {}) or {}

        name = (
            personal_content.get("full_name")
            or personal_content.get("name")
            or "Candidate"
        )
        impact_raw = str(recent_content.get("impact", "")).strip()

        user_prompt = OUTREACH_EMAIL_USER.format(
            job_title=jd_analysis.get("title", "") or "the position",
            company=jd_analysis.get("company", "") or "your company",
            domain=jd_analysis.get("domain", "") or "this domain",
            name=name,
            years_exp=self._estimate_years(experiences),
            recent_role=recent.get("role", "") or "my recent role",
            recent_company=recent.get("company", "") or "my previous company",
            top_skills=self._all_skill_names(sections)[:150] or "(see resume)",
            key_impact=impact_raw[:300] if impact_raw else "(not specified)",
        )
        result = await self._call(OUTREACH_EMAIL_SYSTEM, user_prompt, self.primary, max_tokens=400)
        return result.strip()

    # ── Helpers ───────────────────────────────────────────────

    @staticmethod
    def _detect_seniority(role: str) -> str:
        """
        Classify a job title as 'senior', 'mid', or 'entry'.
        Used to decide how many bullet points to generate.
        """
        if not role:
            return 'mid'
        r = role.lower()

        senior_tokens = (
            'senior', 'sr.', ' sr ', 'lead', 'principal', 'staff ',
            'architect', 'manager', 'director', 'vp ', 'vice president',
            'head of', 'cto', 'ceo', 'coo', 'ciso', 'cpo', 'chief ',
            'distinguished', 'fellow', 'president', 'founder', 'co-founder',
        )
        entry_tokens = (
            'junior', 'jr.', ' jr ', 'intern', 'internship',
            'entry', 'trainee', 'graduate ', 'co-op', 'co op',
            'apprentice', 'associate engineer', 'associate developer',
            'associate software',
        )

        for t in senior_tokens:
            if t in r:
                return 'senior'
        for t in entry_tokens:
            if t in r:
                return 'entry'
        return 'mid'

    @staticmethod
    def _bullet_count(role: str, is_recent: bool) -> int:
        """
        Return bullet-point cap for one experience entry.

        Recent (index 0):   senior→10  mid→6  entry→4
        Non-recent (i≥1):   senior→6   mid→5  entry→4
        """
        seniority = LLMService._detect_seniority(role)
        if is_recent:
            return {'senior': 10, 'mid': 6, 'entry': 4}[seniority]
        return {'senior': 6, 'mid': 5, 'entry': 4}[seniority]

    def _estimate_years(self, experiences: list) -> int:
        """Rough estimate of total years of experience from start dates."""
        if not experiences:
            return 0
        try:
            from datetime import date
            earliest = min(
                exp.get("start_date") for exp in experiences
                if exp.get("start_date")
            )
            if earliest:
                delta = date.today() - (earliest if hasattr(earliest, "year") else date.fromisoformat(str(earliest)))
                return max(1, int(delta.days / 365))
        except Exception:
            pass
        return len(experiences) * 2  # fallback estimate

    def _all_skill_names(self, sections: dict) -> str:
        """Return ALL candidate skill names as a comma-separated string."""
        skills_section = sections.get("skills", {})
        skills_content = skills_section.get("content", {}) if skills_section else {}
        skills_data = skills_content.get("skills", []) if skills_content else []
        names = [s["name"] for s in skills_data if isinstance(s, dict) and s.get("name")]
        return ", ".join(names)

    def _top_skills(self, sections: dict, jd: dict) -> str:
        """Return comma-separated list of candidate skills that overlap with the JD (strict — no fabrication)."""
        skills_section = sections.get("skills", {})
        skills_content = skills_section.get("content", {}) if skills_section else {}
        skills_data = skills_content.get("skills", []) if skills_content else []

        required = {s.lower() for s in jd.get("required_skills", [])}
        matching = [
            s["name"] for s in skills_data
            if isinstance(s, dict) and s.get("name", "").lower() in required
        ]
        if matching:
            return ", ".join(matching[:6])
        # Fallback: first 5 skills from candidate's actual list only
        return ", ".join(
            s["name"] for s in skills_data[:5]
            if isinstance(s, dict) and s.get("name")
        )
