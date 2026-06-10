"""
HTML/CSS resume + cover letter templates — rendered by WeasyPrint into PDF.

WeasyPrint-safe rules:
  - Use @page { margin } instead of body { padding } for reliable page layout
  - Use <table width="100%"> for two-column rows (title + dates) — most reliable
  - No flex / grid / gap
  - Inline spans + margin-right for skills chips
  - Jinja2 joiner() for separator lists
"""
from datetime import datetime
from jinja2 import Environment, BaseLoader
import html as html_lib


def fmt_date(date_val: object) -> str:
    if not date_val:
        return ''
    try:
        s = str(date_val)[:10]
        dt = datetime.strptime(s, '%Y-%m-%d')
        return dt.strftime('%b %Y')
    except (ValueError, TypeError):
        return str(date_val)


def esc(text: object) -> str:
    if not text:
        return ''
    return html_lib.escape(str(text))


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
@page {
  size: A4;
  margin: 0.5in 0.65in;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 10.5pt;
  color: #111;
  line-height: 1.5;
}

/* ── Header ─────────────────────────────── */
.header { margin-bottom: 12pt; }
.name { font-size: 20pt; font-weight: bold; letter-spacing: -0.2pt; margin-bottom: 3pt; }
.contact-row { font-size: 9pt; color: #444; margin-bottom: 1.5pt; }
.contact-line { font-size: 9pt; color: #444; margin-bottom: 1pt; }

/* ── Section headings ────────────────────── */
.section { margin-top: 10pt; }
.section-title {
  font-size: 7.5pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: #666;
  border-bottom: 0.75pt solid #bbb;
  padding-bottom: 2pt;
  margin-bottom: 5pt;
}

/* ── Experience ──────────────────────────── */
.exp-entry { margin-bottom: 8pt; }
.row-table { width: 100%; border-collapse: collapse; table-layout: fixed; }
.row-table td { padding: 0; vertical-align: baseline; }
.td-main { font-weight: bold; font-size: 10.5pt; }
.td-date {
  font-size: 9pt;
  color: #777;
  text-align: right;
  white-space: nowrap;
  width: 90pt;
}
ul.bullets { margin: 3pt 0 0 14pt; padding: 0; }
ul.bullets li { margin-bottom: 2pt; font-size: 10pt; color: #333; }

/* ── Skills ──────────────────────────────── */
.skills-row { margin-bottom: 3pt; line-height: 1.7; }
.cat { font-size: 7.5pt; font-weight: bold; color: #888; text-transform: capitalize; }
.skill-item { font-size: 9.5pt; color: #222; margin-left: 4pt; }

/* ── Education ───────────────────────────── */
.edu-entry { margin-bottom: 6pt; }
.edu-inst { font-weight: bold; font-size: 10.5pt; }
.edu-degree { font-size: 10pt; color: #444; margin-top: 1pt; }

/* ── Projects ────────────────────────────── */
.proj-entry { margin-bottom: 6pt; }
.proj-name { font-weight: bold; font-size: 10.5pt; }
.proj-stack { font-size: 9pt; color: #777; }
.proj-desc { font-size: 10pt; color: #444; margin-top: 2pt; }

/* ── Summary ─────────────────────────────── */
.summary-text { font-size: 10.5pt; color: #333; }
</style>
</head>
<body>

<!-- HEADER -->
<div class="header">
  <div class="name">{{ esc(personal.get('full_name') or personal.get('name', '')) }}</div>
  <div class="contact-row">
    {%- set sep = joiner(' &nbsp;&middot;&nbsp; ') -%}
    {%- if personal.get('phone') %}{{ sep()|safe }}{{ esc(personal.get('phone')) }}{%- endif -%}
    {%- if personal.get('email') %}{{ sep()|safe }}{{ esc(personal.get('email')) }}{%- endif -%}
    {%- if personal.get('location') %}{{ sep()|safe }}{{ esc(personal.get('location')) }}{%- endif -%}
  </div>
  {% if personal.get('github') %}<div class="contact-line">{{ esc(personal.get('github')) }}</div>{% endif %}
  {% if personal.get('linkedin') %}<div class="contact-line">{{ esc(personal.get('linkedin')) }}</div>{% endif %}
</div>

<!-- SUMMARY -->
{% if summary %}
<div class="section">
  <div class="section-title">Summary</div>
  <p class="summary-text">{{ esc(summary) }}</p>
</div>
{% endif %}

<!-- EXPERIENCE -->
{% if experience %}
<div class="section">
  <div class="section-title">Experience</div>
  {% for exp in experience %}
  <div class="exp-entry">
    <table class="row-table"><tr>
      <td class="td-main">{{ esc(exp.get('role', '')) }} &mdash; {{ esc(exp.get('company', '')) }}</td>
      <td class="td-date">
        {{- fmt_date(exp.get('start_date')) -}}
        {%- if exp.get('is_current') %}&nbsp;&ndash;&nbsp;Present
        {%- elif exp.get('end_date') %}&nbsp;&ndash;&nbsp;{{ fmt_date(exp.get('end_date')) }}
        {%- endif -%}
      </td>
    </tr></table>
    {% if exp.get('bullets') %}
    <ul class="bullets">
      {% for b in exp['bullets'] %}<li>{{ esc(b) }}</li>{% endfor %}
    </ul>
    {% endif %}
  </div>
  {% endfor %}
</div>
{% endif %}

<!-- SKILLS -->
{% if skills %}
<div class="section">
  <div class="section-title">Skills</div>
  {% for category, skill_list in skills.items() %}{% if skill_list %}
  <div class="skills-row">
    <span class="cat">{{ category.replace('_', ' ') }}</span>
    {%- for skill in skill_list %}<span class="skill-item">{{ esc(skill) }}</span>{% endfor %}
  </div>
  {% endif %}{% endfor %}
</div>
{% endif %}

<!-- EDUCATION -->
{% if education %}
<div class="section">
  <div class="section-title">Education</div>
  {% for edu in education %}
  <div class="edu-entry">
    <table class="row-table"><tr>
      <td class="edu-inst">{{ esc(edu.get('institution', '')) }}</td>
      <td class="td-date">{{ esc(edu.get('graduation_year', '')) }}</td>
    </tr></table>
    <div class="edu-degree">
      {{- esc(edu.get('degree', '')) -}}
      {%- if edu.get('field') or edu.get('field_of_study') %}, {{ esc(edu.get('field') or edu.get('field_of_study')) }}{%- endif -%}
      {%- if edu.get('gpa') %}&nbsp;&middot;&nbsp;GPA:&nbsp;{{ esc(edu.get('gpa')) }}{%- endif -%}
    </div>
  </div>
  {% endfor %}
</div>
{% endif %}

<!-- PROJECTS -->
{% if projects %}
<div class="section">
  <div class="section-title">Projects</div>
  {% for proj in projects %}
  <div class="proj-entry">
    <span class="proj-name">{{ esc(proj.get('name', '')) }}</span>
    {%- if proj.get('tech_stack') %}<span class="proj-stack"> &mdash; {{ proj['tech_stack']|join(', ') }}</span>{% endif %}
    {% if proj.get('description') %}<div class="proj-desc">{{ esc(proj.get('description')) }}</div>{% endif %}
  </div>
  {% endfor %}
</div>
{% endif %}

</body>
</html>
"""


COVER_LETTER_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
@page {
  size: A4;
  margin: 0.6in 0.72in;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 11pt;
  color: #111;
  line-height: 1.7;
}
.header { margin-bottom: 18pt; padding-bottom: 12pt; border-bottom: 0.75pt solid #ddd; }
.name { font-size: 20pt; font-weight: bold; margin-bottom: 4pt; }
.contact-row { font-size: 9pt; color: #555; margin-bottom: 1.5pt; }
.contact-line { font-size: 9pt; color: #555; margin-bottom: 1pt; }
.body-text { font-size: 11pt; color: #222; line-height: 1.75; white-space: pre-wrap; }
</style>
</head>
<body>

{% if has_header %}
<div class="header">
  {% if name %}<div class="name">{{ esc(name) }}</div>{% endif %}
  {% if phone or email or location %}
  <div class="contact-row">
    {%- set sep = joiner(' &nbsp;&middot;&nbsp; ') -%}
    {%- if phone %}{{ sep()|safe }}{{ esc(phone) }}{%- endif -%}
    {%- if email %}{{ sep()|safe }}{{ esc(email) }}{%- endif -%}
    {%- if location %}{{ sep()|safe }}{{ esc(location) }}{%- endif -%}
  </div>
  {% endif %}
  {% if github %}<div class="contact-line">{{ esc(github) }}</div>{% endif %}
  {% if linkedin %}<div class="contact-line">{{ esc(linkedin) }}</div>{% endif %}
</div>
{% endif %}

<div class="body-text">{{ esc(cover_letter_text) }}</div>

</body>
</html>
"""


def render_html(content: dict) -> str:
    env = Environment(loader=BaseLoader(), autoescape=False)
    env.globals['esc'] = esc
    env.globals['fmt_date'] = fmt_date
    template = env.from_string(HTML_TEMPLATE)
    safe = {
        "personal": content.get("personal") or {},
        "summary": content.get("summary") or "",
        "experience": content.get("experience") or [],
        "skills": {k: v for k, v in (content.get("skills") or {}).items() if v},
        "education": content.get("education") or [],
        "projects": content.get("projects") or [],
    }
    return template.render(**safe)


def render_cover_letter_html(content: dict) -> str:
    env = Environment(loader=BaseLoader(), autoescape=False)
    env.globals['esc'] = esc
    personal = content.get("personal") or {}
    name = personal.get("full_name") or personal.get("name") or ""
    phone = personal.get("phone") or ""
    email = personal.get("email") or ""
    location = personal.get("location") or ""
    github = personal.get("github") or ""
    linkedin = personal.get("linkedin") or ""
    has_header = bool(name or phone or email or location or github or linkedin)
    template = env.from_string(COVER_LETTER_TEMPLATE)
    return template.render(
        name=name, phone=phone, email=email, location=location,
        github=github, linkedin=linkedin, has_header=has_header,
        cover_letter_text=content.get("cover_letter") or "",
    )
