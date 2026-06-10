'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import Button from '../ui/Button';
import { generationApi, type GeneratedResumeDetail } from '../../lib/api';

type Tab = 'resume' | 'cover_letter' | 'outreach' | 'jd';
type GeneratedContent = GeneratedResumeDetail['generated_content'];

interface Props {
  genId: string;
  masterId: string;
  title: string;
  generatedContent: GeneratedContent;
  jdText: string;
  jdAnalysis: Record<string, unknown>;
}

function fmtDate(raw: string | null | undefined): string {
  if (!raw) return '';
  const d = new Date(raw);
  if (isNaN(d.getTime())) return raw;
  return d.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
}

/** Normalise a name that may have been stored with a newline between first/last. */
function fmtName(raw: string | undefined): string {
  return (raw ?? '').replace(/\n/g, ' ').trim();
}

// ── A4 page constants ─────────────────────────────────────────
// Inner render width 600px, scaled to fit 420px sidebar panel.
// A4 ratio (297/210) gives 849px inner height → 594px outer.

const PAGE_INNER_W = 600;
const PAGE_SCALE = 420 / PAGE_INNER_W; // 0.7
const PAGE_INNER_H = Math.round(PAGE_INNER_W * (297 / 210)); // 849
const PAGE_OUTER_H = Math.round(PAGE_INNER_H * PAGE_SCALE);  // 594

const sectionLabel: React.CSSProperties = {
  fontSize: '8px',
  fontWeight: 700,
  textTransform: 'uppercase',
  letterSpacing: '0.1em',
  color: '#666',
  borderBottom: '1px solid #bbb',
  paddingBottom: '2px',
  marginBottom: '6px',
};

// ── Resume Preview (A4 page view) ─────────────────────────────

function ResumePreview({ content }: { content: GeneratedContent }) {
  const personal = content.personal ?? {};
  const name = fmtName((personal as Record<string, string>).full_name ?? personal.name);

  return (
    <div
      className="rounded-lg shadow-md overflow-hidden"
      style={{ width: '420px', height: `${PAGE_OUTER_H}px`, background: '#e5e7eb' }}
    >
      <div
        style={{
          width: `${PAGE_INNER_W}px`,
          minHeight: `${PAGE_INNER_H}px`,
          transform: `scale(${PAGE_SCALE})`,
          transformOrigin: 'top left',
          background: 'white',
          padding: '48px 52px',
          fontFamily: '"Times New Roman", Georgia, serif',
          fontSize: '11px',
          lineHeight: '1.55',
          color: '#111',
          boxSizing: 'border-box',
        }}
      >
        {/* Header */}
        {name && (
          <div style={{ marginBottom: '16px' }}>
            {/* Line 1: full name */}
            <p style={{ fontSize: '20px', fontWeight: 700, margin: '0 0 4px 0', letterSpacing: '-0.3px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{name}</p>
            {/* Line 2: phone · email · location */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0 10px', fontSize: '9.5px', color: '#444' }}>
              {personal.phone && <span>{personal.phone}</span>}
              {personal.email && <span>{personal.email}</span>}
              {personal.location && <span>{personal.location}</span>}
            </div>
            {/* Line 3: github */}
            {personal.github && (
              <div style={{ fontSize: '9.5px', color: '#444', marginTop: '2px' }}>{personal.github}</div>
            )}
            {/* Line 4: linkedin */}
            {personal.linkedin && (
              <div style={{ fontSize: '9.5px', color: '#444', marginTop: '2px' }}>{personal.linkedin}</div>
            )}
          </div>
        )}

        {/* Summary */}
        {content.summary && (
          <div style={{ marginBottom: '12px' }}>
            <p style={sectionLabel}>Summary</p>
            <p style={{ fontSize: '10.5px', color: '#333', margin: 0 }}>{content.summary}</p>
          </div>
        )}

        {/* Experience */}
        {(content.experience ?? []).length > 0 && (
          <div style={{ marginBottom: '12px' }}>
            <p style={sectionLabel}>Experience</p>
            {content.experience.map((exp, i) => (
              <div key={i} style={{ marginBottom: '9px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                  <span style={{ fontWeight: 700, fontSize: '11px' }}>{exp.role} — {exp.company}</span>
                  <span style={{ fontSize: '9.5px', color: '#777', flexShrink: 0, marginLeft: '6px' }}>
                    {fmtDate(exp.start_date)} – {exp.is_current ? 'Present' : fmtDate(exp.end_date)}
                  </span>
                </div>
                {exp.bullets.length > 0 && (
                  <ul style={{ margin: '3px 0 0 14px', padding: 0 }}>
                    {exp.bullets.map((b, j) => (
                      <li key={j} style={{ fontSize: '10.5px', color: '#333', marginBottom: '2px', listStyleType: 'disc' }}>{b}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Skills — category label + individual skill chips, no commas */}
        {content.skills && Object.keys(content.skills).length > 0 && (
          <div style={{ marginBottom: '12px' }}>
            <p style={sectionLabel}>Skills</p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              {Object.entries(content.skills).map(([cat, list]) =>
                (list as string[]).length > 0 ? (
                  <div key={cat} style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', gap: '3px 6px' }}>
                    <span style={{ fontSize: '8.5px', fontWeight: 700, color: '#888', textTransform: 'capitalize', letterSpacing: '0.03em', flexShrink: 0 }}>
                      {cat.replace(/_/g, ' ')}
                    </span>
                    {(list as string[]).map((skill, i) => (
                      <span key={i} style={{ fontSize: '9.5px', color: '#222' }}>{skill}</span>
                    ))}
                  </div>
                ) : null
              )}
            </div>
          </div>
        )}

        {/* Education */}
        {(content.education ?? []).length > 0 && (
          <div style={{ marginBottom: '12px' }}>
            <p style={sectionLabel}>Education</p>
            {content.education.map((edu, i) => (
              <div key={i} style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                <div>
                  <span style={{ fontWeight: 700, fontSize: '11px' }}>{edu.institution}</span>
                  <span style={{ fontSize: '10.5px', color: '#444' }}>{' · '}{edu.degree}{edu.field ? `, ${edu.field}` : ''}</span>
                </div>
                {edu.graduation_year && <span style={{ fontSize: '9.5px', color: '#777' }}>{edu.graduation_year}</span>}
              </div>
            ))}
          </div>
        )}

        {/* Projects */}
        {(content.projects ?? []).length > 0 && (
          <div>
            <p style={sectionLabel}>Projects</p>
            {content.projects.map((proj, i) => (
              <div key={i} style={{ marginBottom: '7px' }}>
                <span style={{ fontWeight: 700, fontSize: '11px' }}>{proj.name}</span>
                {proj.tech_stack?.length > 0 && (
                  <span style={{ fontSize: '9.5px', color: '#777' }}> · {proj.tech_stack.join(', ')}</span>
                )}
                <p style={{ fontSize: '10.5px', color: '#444', margin: '2px 0 0 0' }}>{proj.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// ── Resume Editor (left panel) ────────────────────────────────

function ResumeTab({
  content,
  setContent,
  genId,
}: {
  content: GeneratedContent;
  setContent: React.Dispatch<React.SetStateAction<GeneratedContent>>;
  genId: string;
}) {
  const [regeneratingSet, setRegeneratingSet] = useState<Set<number>>(new Set());

  function updateBullet(expIdx: number, bulletIdx: number, val: string) {
    setContent((prev) => ({
      ...prev,
      experience: prev.experience.map((e, i) =>
        i !== expIdx ? e : { ...e, bullets: e.bullets.map((b, j) => (j === bulletIdx ? val : b)) }
      ),
    }));
  }
  function deleteBullet(expIdx: number, bulletIdx: number) {
    setContent((prev) => ({
      ...prev,
      experience: prev.experience.map((e, i) =>
        i !== expIdx ? e : { ...e, bullets: e.bullets.filter((_, j) => j !== bulletIdx) }
      ),
    }));
  }
  function addBullet(expIdx: number) {
    setContent((prev) => ({
      ...prev,
      experience: prev.experience.map((e, i) =>
        i !== expIdx ? e : { ...e, bullets: [...e.bullets, ''] }
      ),
    }));
  }
  async function handleRegenerate(expIdx: number) {
    setRegeneratingSet((prev) => new Set(prev).add(expIdx));
    try {
      const result = await generationApi.regenerateBullets(genId, expIdx);
      setContent((prev) => ({
        ...prev,
        experience: prev.experience.map((e, i) =>
          i !== expIdx ? e : { ...e, bullets: result.bullets }
        ),
      }));
    } finally {
      setRegeneratingSet((prev) => { const s = new Set(prev); s.delete(expIdx); return s; });
    }
  }

  const personal = content.personal ?? {};

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[1fr_420px] gap-6 items-start">
      {/* Left: editor */}
      <div className="space-y-6 min-w-0">
        {/* Personal */}
        {Object.keys(personal).length > 0 && (
          <section>
            <h2 className="section-label">Contact</h2>
            <div className="rounded-lg border border-gray-200 bg-white p-4 text-sm text-gray-700">
              <p className="font-semibold text-gray-900 text-base">
                {personal.full_name ?? personal.name ?? ''}
              </p>
              <div className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-gray-500">
                {personal.email && <span>{personal.email}</span>}
                {personal.phone && <span>{personal.phone}</span>}
                {personal.location && <span>{personal.location}</span>}
                {personal.linkedin && <span>{personal.linkedin}</span>}
                {personal.github && <span>{personal.github}</span>}
              </div>
            </div>
          </section>
        )}

        {/* Summary */}
        <section>
          <h2 className="section-label">Summary</h2>
          <textarea
            value={content.summary ?? ''}
            onChange={(e) => setContent((prev) => ({ ...prev, summary: e.target.value }))}
            rows={4}
            className="w-full rounded-lg border border-gray-200 bg-white p-3 text-sm text-gray-800 focus:border-blue-400 focus:outline-none focus:ring-1 focus:ring-blue-400"
            placeholder="Professional summary…"
          />
        </section>

        {/* Experience */}
        {(content.experience ?? []).length > 0 && (
          <section>
            <h2 className="section-label">Experience</h2>
            <div className="space-y-4">
              {content.experience.map((exp, i) => {
                const isRegen = regeneratingSet.has(i);
                return (
                  <div key={i} className="rounded-lg border border-gray-200 bg-white p-4">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className="font-semibold text-gray-900">{exp.role}</p>
                        <p className="text-sm text-gray-600">{exp.company}</p>
                      </div>
                      <div className="flex shrink-0 items-center gap-3">
                        <p className="text-sm text-gray-400">
                          {fmtDate(exp.start_date)} – {exp.is_current ? 'Present' : fmtDate(exp.end_date)}
                        </p>
                        <button
                          onClick={() => handleRegenerate(i)}
                          disabled={isRegen}
                          className="flex items-center gap-1 rounded border border-gray-200 bg-gray-50 px-2 py-0.5 text-xs text-gray-500 hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
                          title="Re-generate bullets for this role from the JD"
                        >
                          {isRegen ? (
                            <svg className="h-3 w-3 animate-spin" fill="none" viewBox="0 0 24 24">
                              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                            </svg>
                          ) : (
                            <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                              <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                            </svg>
                          )}
                          {isRegen ? 'Regenerating…' : 'Regenerate'}
                        </button>
                      </div>
                    </div>
                    <ul className="mt-3 space-y-2">
                      {exp.bullets.map((bullet, j) => (
                        <li key={j} className="flex gap-2">
                          <span className="mt-2.5 h-1.5 w-1.5 shrink-0 rounded-full bg-gray-400" />
                          <textarea
                            value={bullet}
                            onChange={(e) => updateBullet(i, j, e.target.value)}
                            rows={2}
                            className="flex-1 rounded border border-transparent bg-gray-50 p-1.5 text-sm text-gray-700 focus:border-blue-400 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-400"
                          />
                          <button
                            onClick={() => deleteBullet(i, j)}
                            className="mt-1 shrink-0 text-gray-300 hover:text-red-400"
                            title="Remove bullet"
                          >
                            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                            </svg>
                          </button>
                        </li>
                      ))}
                    </ul>
                    <button
                      onClick={() => addBullet(i)}
                      className="mt-3 text-xs text-blue-600 hover:text-blue-800"
                    >
                      + Add bullet
                    </button>
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* Skills */}
        {content.skills && Object.keys(content.skills).length > 0 && (
          <section>
            <h2 className="section-label">Skills</h2>
            <div className="rounded-lg border border-gray-200 bg-white p-4 space-y-3">
              {Object.entries(content.skills).map(([category, skillList]) => (
                <div key={category} className="flex flex-wrap gap-x-4 gap-y-1">
                  <span className="w-36 shrink-0 text-xs font-medium text-gray-500 capitalize pt-1">
                    {category.replace(/_/g, ' ')}
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {(skillList as string[]).map((s) => (
                      <span key={s} className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Education */}
        {(content.education ?? []).length > 0 && (
          <section>
            <h2 className="section-label">Education</h2>
            <div className="space-y-2">
              {content.education.map((edu, i) => (
                <div key={i} className="rounded-lg border border-gray-200 bg-white p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="font-semibold text-gray-900">{edu.institution}</p>
                      <p className="text-sm text-gray-600">{edu.degree}{edu.field ? ` · ${edu.field}` : ''}</p>
                    </div>
                    {edu.graduation_year && <span className="text-sm text-gray-400">{edu.graduation_year}</span>}
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Projects */}
        {(content.projects ?? []).length > 0 && (
          <section>
            <h2 className="section-label">Projects</h2>
            <div className="space-y-3">
              {content.projects.map((proj, i) => (
                <div key={i} className="rounded-lg border border-gray-200 bg-white p-4">
                  <div className="flex items-start justify-between gap-2">
                    <p className="font-semibold text-gray-900">{proj.name}</p>
                    {proj.url && (
                      <a href={proj.url.startsWith('http') ? proj.url : `https://${proj.url}`}
                        target="_blank" rel="noopener noreferrer"
                        className="shrink-0 text-xs text-blue-600 hover:underline"
                      >
                        Link
                      </a>
                    )}
                  </div>
                  <p className="mt-1 text-sm text-gray-600">{proj.description}</p>
                  {proj.tech_stack?.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {proj.tech_stack.map((t) => (
                        <span key={t} className="rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600">{t}</span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        )}
      </div>

      {/* Right: live preview */}
      <div className="lg:sticky lg:top-24 hidden lg:block">
        <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-400">Live Preview</p>
        <ResumePreview content={content} />
      </div>
    </div>
  );
}

// ── Cover Letter Tab ──────────────────────────────────────────

const PARA_LABELS = [
  { label: 'Salutation & Opening', hint: 'Dear Hiring Manager, + hook + role + why this company' },
  { label: 'Experience & Achievements', hint: 'Relevant background + 1-2 specific accomplishments' },
  { label: 'Skills & Fit', hint: 'How your specific skills match their stated requirements' },
  { label: 'Closing', hint: 'Enthusiasm + clear call to action' },
];

function parseParagraphs(text: string): string[] {
  const parts = (text ?? '').split(/\n\n+/).map((p) => p.trim()).filter(Boolean);
  const result = [...parts];
  while (result.length < 4) result.push('');
  return result;
}

function CoverLetterPreview({ text, personal }: { text: string; personal: GeneratedContent['personal'] }) {
  const p = personal ?? {};
  const name = fmtName((p as Record<string, string>).full_name ?? p.name);
  const hasContact = !!(p.phone || p.location || p.email);
  const hasSocial = !!(p.linkedin || p.github);
  const hasHeader = !!(name || hasContact || hasSocial);
  const isEmpty = !text?.trim() && !hasHeader;

  return (
    <div
      className="rounded-lg shadow-md overflow-hidden"
      style={{ width: '420px', height: `${PAGE_OUTER_H}px`, background: '#e5e7eb' }}
    >
      <div
        style={{
          width: `${PAGE_INNER_W}px`,
          minHeight: `${PAGE_INNER_H}px`,
          transform: `scale(${PAGE_SCALE})`,
          transformOrigin: 'top left',
          background: 'white',
          padding: '48px 52px',
          fontFamily: 'Georgia, "Times New Roman", serif',
          fontSize: '12px',
          lineHeight: '1.7',
          color: '#111',
          boxSizing: 'border-box',
        }}
      >
        {/* Personal header: all on the left */}
        {hasHeader && (
          <div style={{ marginBottom: '20px', paddingBottom: '14px', borderBottom: '1px solid #ddd' }}>
            {name && (
              <p style={{ fontSize: '20px', fontWeight: 700, margin: '0 0 6px 0', letterSpacing: '-0.2px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {name}
              </p>
            )}
            {/* Line 2: phone · email · location */}
            {hasContact && (
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0 8px', fontSize: '9.5px', color: '#555', marginTop: '4px' }}>
                {p.phone && <span>{p.phone}</span>}
                {p.email && <span>{p.email}</span>}
                {p.location && <span>{p.location}</span>}
              </div>
            )}
            {/* Line 3: github */}
            {p.github && (
              <div style={{ fontSize: '9.5px', color: '#555', marginTop: '2px' }}>{p.github}</div>
            )}
            {/* Line 4: linkedin */}
            {p.linkedin && (
              <div style={{ fontSize: '9.5px', color: '#555', marginTop: '2px' }}>{p.linkedin}</div>
            )}
          </div>
        )}

        {isEmpty ? (
          <p style={{ color: '#aaa', fontSize: '11px', fontStyle: 'italic' }}>No content yet.</p>
        ) : (
          <div style={{ whiteSpace: 'pre-wrap', fontSize: '12px', color: '#222', lineHeight: '1.75' }}>
            {text}
          </div>
        )}
      </div>
    </div>
  );
}

function CoverLetterTab({
  value,
  onChange,
  personal,
}: {
  value: string;
  onChange: (v: string) => void;
  personal: GeneratedContent['personal'];
}) {
  const [paras, setParas] = useState<string[]>(() => parseParagraphs(value));
  const [copied, setCopied] = useState(false);

  // Sync paras → parent value
  useEffect(() => {
    onChange(paras.filter(Boolean).join('\n\n'));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [paras]);

  function setPara(i: number, val: string) {
    setParas((prev) => prev.map((p, j) => (j === i ? val : p)));
  }

  const fullText = paras.filter(Boolean).join('\n\n');
  const isEmpty = !fullText.trim();

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[1fr_420px] gap-6 items-start">
      {/* Left: template sections */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <p className="text-xs text-gray-500">Edit each section independently</p>
          <button
            onClick={() => {
              navigator.clipboard.writeText(fullText).then(() => {
                setCopied(true);
                setTimeout(() => setCopied(false), 1500);
              });
            }}
            disabled={isEmpty}
            className="flex items-center gap-1.5 rounded-md border border-gray-200 bg-white px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 disabled:opacity-40"
          >
            {copied ? '✓ Copied' : 'Copy All'}
          </button>
        </div>

        {isEmpty && (
          <div className="rounded-lg border border-dashed border-gray-200 bg-gray-50 p-6 text-center text-sm text-gray-400">
            Not generated yet.
            <br />
            <span className="text-xs">Re-run generation to get this content.</span>
          </div>
        )}

        {PARA_LABELS.map(({ label, hint }, i) => (
          <div key={i} className="rounded-lg border border-gray-200 bg-white p-4">
            <div className="mb-2">
              <p className="text-xs font-semibold uppercase tracking-wider text-gray-700">
                {i + 1}. {label}
              </p>
              <p className="text-xs text-gray-400 mt-0.5">{hint}</p>
            </div>
            <textarea
              value={paras[i] ?? ''}
              onChange={(e) => setPara(i, e.target.value)}
              rows={4}
              className="w-full rounded border border-gray-200 bg-gray-50 p-2.5 text-sm text-gray-800 focus:border-blue-400 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-400"
              placeholder={hint}
            />
          </div>
        ))}
      </div>

      {/* Right: rendered preview */}
      <div className="lg:sticky lg:top-24 hidden lg:block">
        <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-400">Preview</p>
        <CoverLetterPreview text={fullText} personal={personal} />
      </div>
    </div>
  );
}

// ── Outreach Email Tab ────────────────────────────────────────

function OutreachTab({
  value,
  onChange,
}: {
  value: string;
  onChange: (v: string) => void;
}) {
  const [copied, setCopied] = useState(false);
  const isEmpty = !value?.trim();

  // Split subject line from body
  const lines = (value ?? '').split('\n');
  const subjectLine = lines[0]?.startsWith('Subject:') ? lines[0] : '';
  const body = subjectLine ? lines.slice(2).join('\n') : value;

  return (
    <div className="max-w-2xl space-y-4">
      <div className="flex justify-end">
        <button
          onClick={() => {
            navigator.clipboard.writeText(value).then(() => {
              setCopied(true);
              setTimeout(() => setCopied(false), 1500);
            });
          }}
          disabled={isEmpty}
          className="flex items-center gap-1.5 rounded-md border border-gray-200 bg-white px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50 disabled:opacity-40"
        >
          {copied ? '✓ Copied' : 'Copy'}
        </button>
      </div>

      {isEmpty ? (
        <div className="rounded-lg border border-dashed border-gray-200 bg-gray-50 p-8 text-center text-sm text-gray-400">
          Not generated yet.
          <br />
          <span className="text-xs">Re-run generation to get this content.</span>
        </div>
      ) : (
        <div className="rounded-lg border border-gray-200 bg-white overflow-hidden">
          {subjectLine && (
            <div className="border-b border-gray-200 bg-gray-50 px-4 py-2.5">
              <span className="text-xs font-medium text-gray-500">Subject: </span>
              <span className="text-sm font-medium text-gray-900">
                {subjectLine.replace('Subject:', '').trim()}
              </span>
            </div>
          )}
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            rows={14}
            className="w-full p-4 text-sm text-gray-800 leading-relaxed focus:outline-none resize-none"
          />
        </div>
      )}
    </div>
  );
}

// ── JD Tab ────────────────────────────────────────────────────

function skillMatches(skill: string, candidateSkills: string[]): boolean {
  const sl = skill.toLowerCase().trim();
  return candidateSkills.some((cs) => {
    const cl = cs.toLowerCase().trim();
    return cl === sl || cl.includes(sl) || sl.includes(cl);
  });
}

function computeMatch(required: string[], preferred: string[], candidateSkills: string[]) {
  const matchedReq = required.filter((s) => skillMatches(s, candidateSkills));
  const missingReq = required.filter((s) => !skillMatches(s, candidateSkills));
  const matchedPref = preferred.filter((s) => skillMatches(s, candidateSkills));
  const missingPref = preferred.filter((s) => !skillMatches(s, candidateSkills));
  const reqScore = required.length > 0 ? (matchedReq.length / required.length) * 75 : 75;
  const prefScore = preferred.length > 0 ? (matchedPref.length / preferred.length) * 25 : 25;
  const score = Math.round(reqScore + prefScore);
  return { matchedReq, missingReq, matchedPref, missingPref, score };
}

function ScoreRing({ score }: { score: number }) {
  const color = score >= 70 ? 'text-green-600' : score >= 45 ? 'text-yellow-500' : 'text-red-500';
  const bg = score >= 70 ? 'bg-green-50 border-green-200' : score >= 45 ? 'bg-yellow-50 border-yellow-200' : 'bg-red-50 border-red-200';
  const label = score >= 70 ? 'Strong Match' : score >= 45 ? 'Partial Match' : 'Weak Match';
  return (
    <div className={`flex items-center gap-4 rounded-xl border p-5 ${bg}`}>
      <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-full border-4 border-current bg-white">
        <span className={`text-xl font-bold ${color}`}>{score}%</span>
      </div>
      <div>
        <p className={`text-lg font-bold ${color}`}>{label}</p>
        <p className="text-sm text-gray-500">Required skills (75%) + preferred (25%)</p>
      </div>
    </div>
  );
}

function SkillChip({ skill, matched }: { skill: string; matched: boolean }) {
  return matched ? (
    <span className="inline-flex items-center gap-1 rounded-full bg-green-50 border border-green-200 px-2.5 py-0.5 text-xs font-medium text-green-700">
      <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
      </svg>
      {skill}
    </span>
  ) : (
    <span className="inline-flex items-center gap-1 rounded-full bg-red-50 border border-red-200 px-2.5 py-0.5 text-xs font-medium text-red-600">
      <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
      </svg>
      {skill}
    </span>
  );
}

function PrefChip({ skill, matched }: { skill: string; matched: boolean }) {
  return matched ? (
    <span className="inline-flex items-center gap-1 rounded-full bg-green-50 border border-green-200 px-2.5 py-0.5 text-xs text-green-700">
      <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
      </svg>
      {skill}
    </span>
  ) : (
    <span className="rounded-full bg-gray-100 px-2.5 py-0.5 text-xs text-gray-500">{skill}</span>
  );
}

function JdTab({ jdText, jdAnalysis, candidateSkills }: {
  jdText: string;
  jdAnalysis: Record<string, unknown>;
  candidateSkills: string[];
}) {
  const [showRaw, setShowRaw] = useState(false);
  const required = (jdAnalysis.required_skills as string[]) ?? [];
  const preferred = (jdAnalysis.preferred_skills as string[]) ?? [];
  const responsibilities = (jdAnalysis.key_responsibilities as string[]) ?? [];
  const titleStr = jdAnalysis.title != null ? String(jdAnalysis.title) : '';
  const seniorityStr = jdAnalysis.seniority != null ? String(jdAnalysis.seniority) : '';
  const companyStr = jdAnalysis.company != null ? String(jdAnalysis.company) : '';
  const domainStr = jdAnalysis.domain != null ? String(jdAnalysis.domain) : '';
  const { matchedReq, missingReq, matchedPref, missingPref, score } = computeMatch(required, preferred, candidateSkills);
  const sortedReq = [...matchedReq, ...missingReq];
  const sortedPref = [...matchedPref, ...missingPref];

  return (
    <div className="space-y-5">
      {(required.length > 0 || preferred.length > 0) && <ScoreRing score={score} />}
      <div className="rounded-lg border border-gray-200 bg-white p-5 space-y-4">
        {(titleStr || seniorityStr || companyStr || domainStr) && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            {titleStr && <div><p className="text-xs font-medium text-gray-400">Title</p><p className="mt-0.5 text-sm font-semibold text-gray-900">{titleStr}</p></div>}
            {seniorityStr && <div><p className="text-xs font-medium text-gray-400">Seniority</p><p className="mt-0.5 text-sm text-gray-700 capitalize">{seniorityStr}</p></div>}
            {companyStr && <div><p className="text-xs font-medium text-gray-400">Company</p><p className="mt-0.5 text-sm text-gray-700">{companyStr}</p></div>}
            {domainStr && <div><p className="text-xs font-medium text-gray-400">Domain</p><p className="mt-0.5 text-sm text-gray-700 capitalize">{domainStr}</p></div>}
          </div>
        )}
        {sortedReq.length > 0 && (
          <div>
            <div className="mb-2 flex items-center gap-2">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Required Skills</p>
              <span className="text-xs text-gray-400">{matchedReq.length}/{required.length} matched</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {sortedReq.map((s) => <SkillChip key={s} skill={s} matched={matchedReq.includes(s)} />)}
            </div>
          </div>
        )}
        {sortedPref.length > 0 && (
          <div>
            <div className="mb-2 flex items-center gap-2">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Preferred Skills</p>
              <span className="text-xs text-gray-400">{matchedPref.length}/{preferred.length} matched</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {sortedPref.map((s) => <PrefChip key={s} skill={s} matched={matchedPref.includes(s)} />)}
            </div>
          </div>
        )}
        {responsibilities.length > 0 && (
          <div>
            <p className="mb-2 text-xs font-medium text-gray-500 uppercase tracking-wider">Key Responsibilities</p>
            <ul className="space-y-1.5">
              {responsibilities.map((r, i) => (
                <li key={i} className="flex gap-2 text-sm text-gray-700">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-gray-400" />
                  {r}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
      <div>
        <button
          onClick={() => setShowRaw((v) => !v)}
          className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700"
        >
          <svg className={`h-4 w-4 transition-transform ${showRaw ? 'rotate-90' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
          </svg>
          {showRaw ? 'Hide' : 'Show'} original job description
        </button>
        {showRaw && (
          <pre className="mt-3 max-h-96 overflow-auto rounded-lg border border-gray-200 bg-gray-50 p-4 text-xs text-gray-600 whitespace-pre-wrap">
            {jdText}
          </pre>
        )}
      </div>
    </div>
  );
}

// ── Main Component ────────────────────────────────────────────

export default function GeneratedResumeView({ genId, masterId, title, generatedContent, jdText, jdAnalysis }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>('resume');
  const [content, setContent] = useState<GeneratedContent>(generatedContent);
  const [saving, setSaving] = useState(false);
  const [saveState, setSaveState] = useState<'idle' | 'saved' | 'error'>('idle');
  const [downloading, setDownloading] = useState(false);
  const [downloadingCL, setDownloadingCL] = useState(false);

  async function handleSave() {
    setSaving(true);
    setSaveState('idle');
    try {
      await generationApi.updateContent(genId, content as Record<string, unknown>);
      setSaveState('saved');
      setTimeout(() => setSaveState('idle'), 2000);
    } catch {
      setSaveState('error');
    } finally {
      setSaving(false);
    }
  }

  async function handleDownload() {
    setDownloading(true);
    try {
      await generationApi.downloadPdf(genId, `${title || 'resume'}.pdf`);
    } finally {
      setDownloading(false);
    }
  }

  async function handleDownloadCoverLetter() {
    setDownloadingCL(true);
    try {
      await generationApi.downloadCoverLetterPdf(genId, `${title || 'cover_letter'}_cover_letter.pdf`);
    } finally {
      setDownloadingCL(false);
    }
  }

  const TABS: { id: Tab; label: string }[] = [
    { id: 'resume', label: 'Resume' },
    { id: 'cover_letter', label: 'Cover Letter' },
    { id: 'outreach', label: 'Outreach Email' },
    { id: 'jd', label: 'Job Description' },
  ];

  // Wide layout for split-panel tabs, narrow for jd/outreach
  const wideTab = activeTab === 'resume' || activeTab === 'cover_letter';

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sticky top bar */}
      <div className="sticky top-0 z-10 border-b border-gray-200 bg-white">
        <div className={`mx-auto flex items-center justify-between px-4 py-3 ${wideTab ? 'max-w-7xl' : 'max-w-4xl'}`}>
          <div className="min-w-0">
            <Link href={`/resume/${masterId}`} className="text-sm text-gray-500 hover:text-gray-700">
              ← Editor
            </Link>
            <h1 className="truncate text-base font-semibold text-gray-900">{title}</h1>
          </div>

          <div className="flex shrink-0 items-center gap-3">
            {saveState === 'saved' && <span className="text-sm text-green-600">Saved</span>}
            {saveState === 'error' && <span className="text-sm text-red-500">Save failed</span>}
            {activeTab !== 'jd' && (
              <Button variant="secondary" size="sm" onClick={handleSave} loading={saving}>
                Save
              </Button>
            )}
            {activeTab === 'resume' && (
              <button
                onClick={() => generationApi.openHtmlPreview(genId)}
                className="rounded-md border border-gray-200 bg-white px-3 py-1.5 text-xs text-gray-500 hover:bg-gray-50"
                title="Open raw HTML in browser to compare with PDF"
              >
                Preview HTML
              </button>
            )}
            {activeTab === 'cover_letter' ? (
              <Button size="sm" onClick={handleDownloadCoverLetter} loading={downloadingCL}>
                Download PDF
              </Button>
            ) : (
              <Button size="sm" onClick={handleDownload} loading={downloading}>
                Download PDF
              </Button>
            )}
          </div>
        </div>

        {/* Tab nav */}
        <div className={`mx-auto px-4 ${wideTab ? 'max-w-7xl' : 'max-w-4xl'}`}>
          <nav className="flex">
            {TABS.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`border-b-2 px-4 py-2.5 text-sm font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Tab content */}
      <div className={`mx-auto px-4 py-8 ${wideTab ? 'max-w-7xl' : 'max-w-4xl'}`}>
        {activeTab === 'resume' && (
          <ResumeTab content={content} setContent={setContent} genId={genId} />
        )}
        {activeTab === 'cover_letter' && (
          <CoverLetterTab
            value={content.cover_letter ?? ''}
            onChange={(v) => setContent((prev) => ({ ...prev, cover_letter: v }))}
            personal={content.personal}
          />
        )}
        {activeTab === 'outreach' && (
          <OutreachTab
            value={content.outreach_email ?? ''}
            onChange={(v) => setContent((prev) => ({ ...prev, outreach_email: v }))}
          />
        )}
        {activeTab === 'jd' && (
          <JdTab jdText={jdText} jdAnalysis={jdAnalysis} candidateSkills={content.all_candidate_skills ?? []} />
        )}
      </div>
    </div>
  );
}
