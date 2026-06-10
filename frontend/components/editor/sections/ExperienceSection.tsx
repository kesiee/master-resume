'use client';

import { useState, useCallback, useRef } from 'react';
import type {
  Experience,
  ExperienceContent,
  ExperiencePeriod,
  ExperienceUpdate,
  EmploymentType,
} from '../../../src/types/api';
import { SECTION_EDITOR_CONFIGS } from '../../../src/types/ui';
import {
  useExperiences,
  useCreateExperience,
  useUpdateExperience,
  useDeleteExperience,
} from '../../../lib/hooks/useResume';
import { useAutoSave } from '../../../lib/hooks/useAutoSave';
import Input from '../../ui/Input';
import Textarea from '../../ui/Textarea';
import Button from '../../ui/Button';
import AutoSaveIndicator from '../AutoSaveIndicator';
import WordCountBadge from '../../ui/WordCountBadge';

interface ExperienceSectionProps {
  resumeId: string;
}

const EMPLOYMENT_TYPES: { value: EmploymentType; label: string }[] = [
  { value: 'full-time', label: 'Full-Time' },
  { value: 'part-time', label: 'Part-Time' },
  { value: 'contract', label: 'Contract' },
  { value: 'freelance', label: 'Freelance' },
  { value: 'internship', label: 'Internship' },
];

const CONTENT_FIELDS = ['context', 'day_to_day', 'technical', 'projects', 'skills_used', 'impact'] as const;
type ContentField = typeof CONTENT_FIELDS[number];

function countWords(text: string): number {
  return text.split(/\s+/).filter(Boolean).length;
}

function countPeriodWords(p: ExperiencePeriod): number {
  return CONTENT_FIELDS.reduce((sum, f) => sum + countWords(p[f] || ''), 0);
}

function newPeriod(role = '', start_date = ''): ExperiencePeriod {
  return {
    id: crypto.randomUUID(),
    role,
    start_date,
    end_date: '',
    is_current: false,
    context: '',
    day_to_day: '',
    technical: '',
    projects: '',
    skills_used: '',
    impact: '',
  };
}

function migrateToPeriods(exp: Experience): ExperiencePeriod[] {
  const c = exp.content as Record<string, unknown> | null;
  const existing = c?.periods as ExperiencePeriod[] | undefined;
  if (existing && existing.length > 0) return existing;
  return [{
    id: crypto.randomUUID(),
    role: exp.role,
    start_date: exp.start_date ?? '',
    end_date: exp.end_date ?? '',
    is_current: exp.is_current,
    context: (c?.context as string) ?? '',
    day_to_day: (c?.day_to_day as string) ?? '',
    technical: (c?.technical as string) ?? '',
    projects: (c?.projects as string) ?? '',
    skills_used: (c?.skills_used as string) ?? '',
    impact: (c?.impact as string) ?? '',
  }];
}

// Company-level meta (no role/dates — those live in periods)
interface MetaDraft {
  company: string;
  employment_type: EmploymentType;
  city: string;
  remote: boolean;
}

function expToMeta(exp: Experience): MetaDraft {
  return {
    company: exp.company,
    employment_type: exp.employment_type,
    city: (exp.location as { city?: string })?.city ?? '',
    remote: (exp.location as { remote?: boolean })?.remote ?? false,
  };
}

// ── PeriodCard ────────────────────────────────────────────────────

function PeriodCard({
  period,
  canDelete,
  onChange,
  onDelete,
}: {
  period: ExperiencePeriod;
  canDelete: boolean;
  onChange: (updated: ExperiencePeriod) => void;
  onDelete: () => void;
}) {
  const [expanded, setExpanded] = useState(true);
  const wc = countPeriodWords(period);

  const set = (field: keyof ExperiencePeriod, value: string | boolean) =>
    onChange({ ...period, [field]: value });

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setExpanded((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2.5 text-left hover:bg-gray-50 bg-white"
      >
        <div className="flex items-center gap-2 min-w-0">
          <span className="font-medium text-sm text-gray-900 truncate">
            {period.role || <span className="text-gray-400 italic">Untitled role</span>}
          </span>
          <span className="text-xs text-gray-400 shrink-0">
            {period.start_date} – {period.is_current ? 'Present' : period.end_date || ''}
          </span>
        </div>
        <div className="flex items-center gap-2 shrink-0 ml-2">
          <WordCountBadge count={wc} target={200} />
          <svg
            className={`h-4 w-4 text-gray-400 transition-transform ${expanded ? 'rotate-180' : ''}`}
            viewBox="0 0 20 20"
            fill="currentColor"
          >
            <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
        </div>
      </button>

      {expanded && (
        <div className="border-t border-gray-200 px-3 py-3 space-y-4">
          {/* Role + dates */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="sm:col-span-2">
              <Input
                label="Role / Title"
                placeholder="Senior Data Scientist"
                value={period.role}
                onChange={(e) => set('role', e.target.value)}
              />
            </div>
            <Input
              label="Start Date"
              type="date"
              value={period.start_date}
              onChange={(e) => set('start_date', e.target.value)}
            />
            <Input
              label="End Date"
              type="date"
              value={period.end_date}
              disabled={period.is_current}
              onChange={(e) => set('end_date', e.target.value)}
            />
            <div className="sm:col-span-2">
              <label className="flex items-center gap-2 text-sm text-gray-700">
                <input
                  type="checkbox"
                  className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  checked={period.is_current}
                  onChange={(e) => set('is_current', e.target.checked)}
                />
                Currently working in this role
              </label>
            </div>
          </div>

          {/* Content fields */}
          <div className="space-y-3">
            {CONTENT_FIELDS.map((field) => {
              const cfg = SECTION_EDITOR_CONFIGS[field];
              if (!cfg) return null;
              const value = (period[field as ContentField] as string) || '';
              return (
                <Textarea
                  key={field}
                  label={cfg.label}
                  placeholder={cfg.placeholder}
                  hint={cfg.helpText}
                  rows={3}
                  value={value}
                  onChange={(e) => set(field as keyof ExperiencePeriod, e.target.value)}
                  wordCount={countWords(value)}
                  targetWords={cfg.targetWords}
                />
              );
            })}
          </div>

          {canDelete && (
            <button
              type="button"
              onClick={onDelete}
              className="text-xs text-red-500 hover:text-red-700"
            >
              Remove this role
            </button>
          )}
        </div>
      )}
    </div>
  );
}

// ── ExperienceCard ────────────────────────────────────────────────

function ExperienceCard({ exp, resumeId }: { exp: Experience; resumeId: string }) {
  const updateExp = useUpdateExperience(resumeId);
  const deleteExp = useDeleteExperience(resumeId);
  const { status, trigger } = useAutoSave();

  const [isExpanded, setIsExpanded] = useState(false);
  const [meta, setMeta] = useState<MetaDraft>(() => expToMeta(exp));
  const [metaSaving, setMetaSaving] = useState(false);

  const initialPeriods = migrateToPeriods(exp);
  const periodsRef = useRef<ExperiencePeriod[]>(initialPeriods);
  const [periodsState, setPeriodsState] = useState<ExperiencePeriod[]>(initialPeriods);

  const totalWc = periodsState.reduce((sum, p) => sum + countPeriodWords(p), 0);

  // Compute overall date range for header
  const starts = periodsState.map((p) => p.start_date).filter(Boolean).sort();
  const minStart = starts[0] ?? '';
  const hasPresent = periodsState.some((p) => p.is_current);
  const ends = periodsState.map((p) => p.end_date).filter(Boolean).sort();
  const maxEnd = hasPresent ? 'Present' : (ends[ends.length - 1] ?? '');

  const savePeriods = useCallback(
    (next: ExperiencePeriod[]) => {
      trigger(() =>
        updateExp.mutateAsync({ id: exp.id, data: { content: { periods: next } } }).then(() => {})
      );
    },
    [trigger, updateExp, exp.id]
  );

  const handlePeriodChange = useCallback(
    (updated: ExperiencePeriod) => {
      const next = periodsRef.current.map((p) => (p.id === updated.id ? updated : p));
      periodsRef.current = next;
      setPeriodsState(next);
      savePeriods(next);
    },
    [savePeriods]
  );

  const handleAddPeriod = () => {
    const next = [...periodsRef.current, newPeriod()];
    periodsRef.current = next;
    setPeriodsState(next);
    savePeriods(next);
  };

  const handleDeletePeriod = useCallback(
    (id: string) => {
      const next = periodsRef.current.filter((p) => p.id !== id);
      periodsRef.current = next;
      setPeriodsState(next);
      savePeriods(next);
    },
    [savePeriods]
  );

  const handleMetaSave = async () => {
    setMetaSaving(true);
    try {
      // Sync top-level role/dates from most recent period for backend compat
      const latest = periodsRef.current[0];
      const update: ExperienceUpdate = {
        company: meta.company.trim(),
        role: latest?.role || exp.role,
        employment_type: meta.employment_type,
        start_date: latest?.start_date || exp.start_date,
        end_date: latest?.is_current ? undefined : (latest?.end_date || undefined),
        is_current: latest?.is_current ?? exp.is_current,
        location: { city: meta.city, remote: meta.remote },
      };
      await updateExp.mutateAsync({ id: exp.id, data: update });
    } finally {
      setMetaSaving(false);
    }
  };

  const uniqueRoles = [...new Set(periodsState.map((p) => p.role).filter(Boolean))];

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setIsExpanded((v) => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-gray-50"
      >
        <div>
          <p className="font-medium text-gray-900">{meta.company || exp.company}</p>
          <p className="text-sm text-gray-500">
            {uniqueRoles.length > 0 ? uniqueRoles.join(' · ') : exp.role}
            {` · ${meta.employment_type}`}
            {(minStart || maxEnd) && ` · ${minStart} – ${maxEnd}`}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <WordCountBadge count={totalWc} target={200} />
          <svg
            className={`h-5 w-5 text-gray-400 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
            viewBox="0 0 20 20"
            fill="currentColor"
          >
            <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
        </div>
      </button>

      {isExpanded && (
        <div className="border-t border-gray-200 px-4 py-4 space-y-6">

          {/* Company details */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-3">Company</h4>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Input
                label="Company"
                value={meta.company}
                onChange={(e) => setMeta((m) => ({ ...m, company: e.target.value }))}
              />
              <div>
                <label className="label-base">Employment Type</label>
                <select
                  className="input-base"
                  value={meta.employment_type}
                  onChange={(e) => setMeta((m) => ({ ...m, employment_type: e.target.value as EmploymentType }))}
                >
                  {EMPLOYMENT_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>{t.label}</option>
                  ))}
                </select>
              </div>
              <Input
                label="City / Location"
                placeholder="Columbus, GA"
                value={meta.city}
                onChange={(e) => setMeta((m) => ({ ...m, city: e.target.value }))}
              />
              <div className="flex items-end pb-2">
                <label className="flex items-center gap-2 text-sm text-gray-700">
                  <input
                    type="checkbox"
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                    checked={meta.remote}
                    onChange={(e) => setMeta((m) => ({ ...m, remote: e.target.checked }))}
                  />
                  Remote
                </label>
              </div>
            </div>
            <div className="mt-3">
              <Button size="sm" onClick={handleMetaSave} loading={metaSaving}>
                Save Details
              </Button>
            </div>
          </div>

          {/* Roles / Periods */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <h4 className="text-xs font-semibold uppercase tracking-wide text-gray-500">
                Roles & Periods
              </h4>
              <AutoSaveIndicator status={status} />
            </div>
            <div className="space-y-3">
              {periodsState.map((period) => (
                <PeriodCard
                  key={period.id}
                  period={period}
                  canDelete={periodsState.length > 1}
                  onChange={handlePeriodChange}
                  onDelete={() => handleDeletePeriod(period.id)}
                />
              ))}
            </div>
            <div className="mt-3">
              <Button size="sm" variant="secondary" onClick={handleAddPeriod}>
                + Add Role / Period
              </Button>
            </div>
          </div>

          <div className="pt-2 border-t border-gray-100">
            <Button size="sm" variant="danger" onClick={() => deleteExp.mutateAsync(exp.id)}>
              Delete Experience
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

// ── ExperienceSection ─────────────────────────────────────────────

const emptyDraft = () => ({
  company: '',
  role: '',
  employment_type: 'full-time' as EmploymentType,
  start_date: '',
  city: '',
  remote: false,
});

export default function ExperienceSection({ resumeId }: ExperienceSectionProps) {
  const { data: experiences = [], isLoading } = useExperiences(resumeId);
  const create = useCreateExperience(resumeId);

  const [showAddForm, setShowAddForm] = useState(false);
  const [draft, setDraft] = useState(emptyDraft);

  const sorted = [...experiences].sort((a, b) => {
    const da = a.start_date ? new Date(a.start_date).getTime() : 0;
    const db = b.start_date ? new Date(b.start_date).getTime() : 0;
    return db - da;
  });

  const handleCreate = async () => {
    if (!draft.company.trim() || !draft.start_date) return;
    const initialPeriod = newPeriod(draft.role.trim(), draft.start_date);
    await create.mutateAsync({
      company: draft.company.trim(),
      role: draft.role.trim(),
      employment_type: draft.employment_type,
      start_date: draft.start_date,
      is_current: false,
      location: { city: draft.city, remote: draft.remote },
      content: { periods: [initialPeriod] } as ExperienceContent,
      sort_order: experiences.length,
    });
    setDraft(emptyDraft());
    setShowAddForm(false);
  };

  if (isLoading) return <div className="text-sm text-gray-500">Loading experiences...</div>;

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-gray-900">Experience</h2>

      {sorted.length === 0 && !showAddForm && (
        <p className="text-sm text-gray-500">No experiences added yet.</p>
      )}

      <div className="space-y-4">
        {sorted.map((exp) => (
          <ExperienceCard key={exp.id} exp={exp} resumeId={resumeId} />
        ))}
      </div>

      {showAddForm && (
        <div className="border border-gray-200 rounded-lg p-4 space-y-4 bg-gray-50">
          <h4 className="text-sm font-semibold text-gray-700">New Experience</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              label="Company"
              placeholder="Columbus State University"
              value={draft.company}
              onChange={(e) => setDraft((d) => ({ ...d, company: e.target.value }))}
            />
            <Input
              label="First Role / Title"
              placeholder="Data Scientist"
              value={draft.role}
              onChange={(e) => setDraft((d) => ({ ...d, role: e.target.value }))}
            />
            <div>
              <label className="label-base">Employment Type</label>
              <select
                className="input-base"
                value={draft.employment_type}
                onChange={(e) => setDraft((d) => ({ ...d, employment_type: e.target.value as EmploymentType }))}
              >
                {EMPLOYMENT_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>
            <Input
              label="City / Location"
              placeholder="Columbus, GA"
              value={draft.city}
              onChange={(e) => setDraft((d) => ({ ...d, city: e.target.value }))}
            />
            <Input
              label="Start Date"
              type="date"
              value={draft.start_date}
              onChange={(e) => setDraft((d) => ({ ...d, start_date: e.target.value }))}
            />
          </div>
          <div className="flex gap-2">
            <Button
              size="sm"
              onClick={handleCreate}
              loading={create.isPending}
              disabled={!draft.company.trim() || !draft.start_date}
            >
              Add Experience
            </Button>
            <Button size="sm" variant="secondary" onClick={() => { setShowAddForm(false); setDraft(emptyDraft()); }}>
              Cancel
            </Button>
          </div>
        </div>
      )}

      {!showAddForm && (
        <Button size="sm" variant="secondary" onClick={() => setShowAddForm(true)}>
          + Add Experience
        </Button>
      )}
    </div>
  );
}
