"""
Utility functions: word counting, completeness calculation.
These are pure functions with no DB dependencies — easy to test.
"""
from app.config import settings


def calculate_word_count(content: dict | list | str | None) -> int:
    """Recursively count words across all string values in a JSON structure."""
    if content is None:
        return 0
    if isinstance(content, str):
        return len(content.split())
    if isinstance(content, dict):
        return sum(calculate_word_count(v) for v in content.values())
    if isinstance(content, list):
        return sum(calculate_word_count(item) for item in content)
    return 0


def calculate_completeness(
    sections: list,        # List[ResumeSection]
    experiences: list,     # List[Experience]
    education_entries: list,  # List[Education]
) -> float:
    """
    Calculate resume completeness as a float 0.0–1.0.

    Score per section = min(word_count / optimal_words, 1.0) * weight
    Total score = sum(section scores) / 100.0

    Completeness weights and optimal word counts are configured in app/config.py.
    """
    weights = settings.COMPLETENESS_WEIGHTS
    optimal = settings.OPTIMAL_WORDS
    total_possible = sum(weights.values())  # Should be 100
    earned = 0.0

    # Flat sections (personal, skills, projects, etc.)
    section_map = {s.section_type: s for s in sections}
    for section_type, weight in weights.items():
        if section_type in ("experience", "education"):
            continue  # Handled separately below

        section = section_map.get(section_type)
        if section and section.word_count > 0:
            opt = optimal.get(section_type, 50)
            ratio = min(section.word_count / opt, 1.0)
            earned += weight * ratio

    # Experience (aggregate all entries)
    if experiences:
        exp_weight = weights.get("experience", 35)
        total_exp_words = sum(e.word_count for e in experiences)
        # Optimal = optimal_per_entry * number of entries (capped at 3)
        entry_count = min(len(experiences), 3)
        opt = optimal.get("experience", 400) * entry_count
        ratio = min(total_exp_words / opt, 1.0)
        earned += exp_weight * ratio

    # Education (having at least one entry = full credit)
    if education_entries:
        edu_weight = weights.get("education", 10)
        earned += edu_weight

    return round(earned / total_possible, 4)
