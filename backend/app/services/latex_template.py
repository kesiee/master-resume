"""
LaTeX template rendering for generated resumes.
Uses Jinja2 to fill the template from generated_content dict.
ATS-safe: single column, no graphics, standard fonts, parseable text.
"""
import re
from jinja2 import Environment, BaseLoader


# ── LaTeX special character escaping ──────────────────────────

_SPECIAL_CHARS = {
    '&': r'\&',
    '%': r'\%',
    '$': r'\$',
    '#': r'\#',
    '_': r'\_',
    '{': r'\{',
    '}': r'\}',
    '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
    '\\': r'\textbackslash{}',
}

_ESCAPE_PATTERN = re.compile('|'.join(re.escape(k) for k in _SPECIAL_CHARS))


def tex_escape(text: object) -> str:
    """Escape special LaTeX characters in a string."""
    if not text:
        return ''
    return _ESCAPE_PATTERN.sub(lambda m: _SPECIAL_CHARS[m.group()], str(text))


# ── LaTeX Template ────────────────────────────────────────────

LATEX_TEMPLATE = r"""
\documentclass[11pt,letterpaper]{article}
\usepackage[left=0.75in,right=0.75in,top=0.7in,bottom=0.7in]{geometry}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{titlesec}
\usepackage{parskip}

% ATS-safe fonts — no special font packages
\usepackage[T1]{fontenc}

% Section formatting — uppercase with rule
\titleformat{\section}{\large\bfseries\uppercase}{}{0em}{}[\titlerule]
\titlespacing{\section}{0pt}{10pt}{4pt}

% No page numbers
\pagestyle{empty}

% Tight bullet lists
\setlist[itemize]{leftmargin=*, itemsep=0pt, parsep=0pt, topsep=2pt}

\begin{document}

%--- HEADER ---
\begin{center}
    {\LARGE \textbf{ [[- personal.name | tex_escape -]] }}\\[4pt]
    [% if personal.email %][[ personal.email | tex_escape ]][% endif %]
    [% if personal.phone %] $\cdot$ [[ personal.phone | tex_escape ]][% endif %]
    [% if personal.location %] $\cdot$ [[ personal.location | tex_escape ]][% endif %]\\[2pt]
    [% if personal.linkedin %]\href{https://[[ personal.linkedin | tex_escape ]]}{\small [[ personal.linkedin | tex_escape ]]}[% endif %]
    [% if personal.github %] $\cdot$ \href{https://[[ personal.github | tex_escape ]]}{\small [[ personal.github | tex_escape ]]}[% endif %]
    [% if personal.portfolio %] $\cdot$ \href{https://[[ personal.portfolio | tex_escape ]]}{\small [[ personal.portfolio | tex_escape ]]}[% endif %]
\end{center}

%--- SUMMARY ---
[% if summary %]
\section{Summary}
[[ summary | tex_escape ]]
[% endif %]

%--- EXPERIENCE ---
[% if experience %]
\section{Experience}
[% for exp in experience %]
\textbf{ [[- exp.role | tex_escape -]] } \hfill
[% if exp.is_current %]Present[% elif exp.end_date %][[ exp.end_date | tex_escape ]][% endif %]\\
\textit{ [[- exp.company | tex_escape -]] }
[% if exp.location %]
  [% if exp.location is mapping %]
    , [[ exp.location.get('city', '') | tex_escape ]][% if exp.location.get('state') %], [[ exp.location.get('state', '') | tex_escape ]][% endif %]
  [% else %]
    , [[ exp.location | tex_escape ]]
  [% endif %]
[% endif %]
\hfill [[ exp.start_date | default('') | tex_escape ]]

[% if exp.bullets %]
\begin{itemize}
[% for bullet in exp.bullets %]
    \item [[ bullet | tex_escape ]]
[% endfor %]
\end{itemize}
[% endif %]
[% if not loop.last %]\vspace{4pt}[% endif %]
[% endfor %]
[% endif %]

%--- SKILLS ---
[% if skills %]
\section{Skills}
[% for category, skill_list in skills.items() %]
[% if skill_list %]
\textbf{ [[- category | replace('_', ' ') | title | tex_escape -]] :} [[ skill_list | join(', ') | tex_escape ]]\\
[% endif %]
[% endfor %]
[% endif %]

%--- EDUCATION ---
[% if education %]
\section{Education}
[% for edu in education %]
\textbf{ [[- edu.institution | tex_escape -]] } \hfill [[ edu.graduation_year | default('') | tex_escape ]]\\
\textit{ [[- edu.degree | tex_escape -]] }[% if edu.field %], [[ edu.field | tex_escape ]][% endif %]

[% endfor %]
[% endif %]

%--- PROJECTS ---
[% if projects %]
\section{Projects}
[% for proj in projects %]
\textbf{ [[- proj.name | tex_escape -]] }
[% if proj.url %] --- \href{https://[[ proj.url | tex_escape ]]}{\small [[ proj.url | tex_escape ]]}[% endif %]
[% if proj.tech_stack %] (\textit{ [[- proj.tech_stack | join(', ') | tex_escape -]] })[% endif %]\\
[[ proj.description | tex_escape ]]
[% if not loop.last %]\vspace{4pt}[% endif %]
[% endfor %]
[% endif %]

\end{document}
"""


def render_latex(content: dict) -> str:
    """
    Render the LaTeX template from a generated_content dict.

    Args:
        content: The generated_content dict from GeneratedResume.generated_content

    Returns:
        LaTeX source string ready to be compiled by tectonic
    """
    env = Environment(
        loader=BaseLoader(),
        autoescape=False,
        variable_start_string='[[',
        variable_end_string=']]',
        block_start_string='[%',
        block_end_string='%]',
        comment_start_string='[#',
        comment_end_string='#]',
    )
    env.filters['tex_escape'] = tex_escape
    template = env.from_string(LATEX_TEMPLATE)

    # Ensure required top-level keys exist with safe defaults
    safe_content = {
        "personal": content.get("personal") or {},
        "summary": content.get("summary") or "",
        "experience": content.get("experience") or [],
        "skills": content.get("skills") or {},
        "education": content.get("education") or [],
        "projects": content.get("projects") or [],
    }

    # Ensure personal has a name (required for the header)
    if not safe_content["personal"].get("name"):
        safe_content["personal"]["name"] = "Resume"

    return template.render(**safe_content)
