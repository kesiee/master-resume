"""
Tests for latex_template.py — tex_escape() and render_latex().
These are pure functions; no DB or auth needed.
"""
import pytest
from app.services.latex_template import tex_escape, render_latex


# ── tex_escape ────────────────────────────────────────────────

def test_tex_escape_ampersand():
    assert tex_escape("A & B") == r"A \& B"

def test_tex_escape_percent():
    assert tex_escape("50%") == r"50\%"

def test_tex_escape_dollar():
    assert tex_escape("$100") == r"\$100"

def test_tex_escape_hash():
    assert tex_escape("#1 pick") == r"\#1 pick"

def test_tex_escape_underscore():
    assert tex_escape("snake_case") == r"snake\_case"

def test_tex_escape_braces():
    assert tex_escape("{x}") == r"\{x\}"

def test_tex_escape_tilde():
    assert tex_escape("~home") == r"\textasciitilde{}home"

def test_tex_escape_caret():
    assert tex_escape("x^2") == r"x\textasciicircum{}2"

def test_tex_escape_backslash():
    assert tex_escape("a\\b") == r"a\textbackslash{}b"

def test_tex_escape_empty_string():
    assert tex_escape("") == ""

def test_tex_escape_none():
    assert tex_escape(None) == ""

def test_tex_escape_non_string_coerced():
    assert tex_escape(42) == "42"

def test_tex_escape_multiple_specials():
    assert tex_escape("100% & $50") == r"100\% \& \$50"

def test_tex_escape_plain_text():
    result = tex_escape("Hello World")
    assert result == "Hello World"


# ── render_latex ──────────────────────────────────────────────

MINIMAL_CONTENT = {
    "personal": {"name": "Jane Doe", "email": "jane@example.com"},
    "summary": "",
    "experience": [],
    "skills": {},
    "education": [],
    "projects": [],
}


def test_render_latex_returns_string():
    result = render_latex(MINIMAL_CONTENT)
    assert isinstance(result, str)


def test_render_latex_contains_documentclass():
    result = render_latex(MINIMAL_CONTENT)
    assert r"\documentclass" in result


def test_render_latex_name_appears():
    result = render_latex(MINIMAL_CONTENT)
    assert "Jane Doe" in result


def test_render_latex_empty_content_uses_default_name():
    result = render_latex({})
    assert "Resume" in result


def test_render_latex_summary_included():
    content = {**MINIMAL_CONTENT, "summary": "Experienced engineer."}
    result = render_latex(content)
    assert "Experienced engineer." in result


def test_render_latex_experience_bullets():
    content = {
        **MINIMAL_CONTENT,
        "experience": [
            {
                "role": "Engineer",
                "company": "Acme",
                "start_date": "2020-01",
                "end_date": "2023-01",
                "is_current": False,
                "location": {"city": "Austin", "state": "TX"},
                "bullets": ["Built systems.", "Led team of 5."],
            }
        ],
    }
    result = render_latex(content)
    assert "Acme" in result
    assert "Built systems." in result
    assert r"\item" in result


def test_render_latex_skills_section():
    content = {
        **MINIMAL_CONTENT,
        "skills": {"programming_languages": ["Python", "Go"], "frameworks": []},
    }
    result = render_latex(content)
    assert "Python" in result
    assert "Go" in result


def test_render_latex_education_section():
    content = {
        **MINIMAL_CONTENT,
        "education": [
            {
                "institution": "State U",
                "degree": "BS Computer Science",
                "field": "CS",
                "graduation_year": "2020",
            }
        ],
    }
    result = render_latex(content)
    assert "State U" in result
    assert "BS Computer Science" in result


def test_render_latex_projects_section():
    content = {
        **MINIMAL_CONTENT,
        "projects": [
            {
                "name": "MyApp",
                "description": "A web application.",
                "url": "github.com/me/myapp",
                "tech_stack": ["Python", "FastAPI"],
            }
        ],
    }
    result = render_latex(content)
    assert "MyApp" in result
    assert "A web application." in result


def test_render_latex_escapes_special_chars_in_name():
    content = {**MINIMAL_CONTENT, "personal": {"name": "O'Brien & Co"}}
    result = render_latex(content)
    assert r"\&" in result


def test_render_latex_links_in_header():
    content = {
        **MINIMAL_CONTENT,
        "personal": {
            "name": "Jane",
            "email": "jane@example.com",
            "linkedin": "linkedin.com/in/jane",
            "github": "github.com/jane",
        },
    }
    result = render_latex(content)
    assert r"\href" in result
    assert "linkedin.com/in/jane" in result
    assert "github.com/jane" in result
