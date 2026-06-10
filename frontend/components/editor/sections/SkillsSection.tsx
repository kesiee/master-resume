'use client';

import { useState, useEffect, useCallback } from 'react';
import type { ResumeSection, Skill, SkillCategory, SkillProficiency, SkillsContent } from '../../../src/types/api';
import { useUpsertSection, useUpdateSection } from '../../../lib/hooks/useResume';
import { useAutoSave } from '../../../lib/hooks/useAutoSave';
import { resumesApi, experiencesApi, sectionsApi } from '../../../lib/api';
import Input from '../../ui/Input';
import Button from '../../ui/Button';
import { SaveButton } from '../AutoSaveIndicator';

interface SkillsSectionProps {
  resumeId: string;
  section: ResumeSection | undefined;
}

interface SuggestedSkill {
  name: string;
  category: string;
}

const CATEGORIES: { value: SkillCategory; label: string }[] = [
  { value: 'programming_languages', label: 'Programming Languages' },
  { value: 'frameworks', label: 'Frameworks' },
  { value: 'databases', label: 'Databases' },
  { value: 'tools', label: 'Tools' },
  { value: 'cloud', label: 'Cloud' },
  { value: 'ml', label: 'ML / AI' },
  { value: 'soft_skills', label: 'Soft Skills' },
];

const PROFICIENCIES: { value: SkillProficiency; label: string }[] = [
  { value: 'familiar', label: 'Familiar' },
  { value: 'working', label: 'Working' },
  { value: 'advanced', label: 'Advanced' },
  { value: 'expert', label: 'Expert' },
];

const emptySkill = (): Omit<Skill, 'name'> & { name: string } => ({
  name: '',
  category: 'programming_languages',
  proficiency: 'working',
  context: '',
  years: undefined,
});

export default function SkillsSection({ resumeId, section }: SkillsSectionProps) {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [draft, setDraft] = useState<ReturnType<typeof emptySkill>>(emptySkill());
  const [editIndex, setEditIndex] = useState<number | null>(null);

  const upsert = useUpsertSection(resumeId);
  const update = useUpdateSection(resumeId);
  const { status, trigger, flush } = useAutoSave();

  // Extract skills from experiences + projects
  const [extracting, setExtracting] = useState(false);
  const [suggestions, setSuggestions] = useState<SuggestedSkill[]>([]);
  const [dismissed, setDismissed] = useState<Set<string>>(new Set());
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [extractError, setExtractError] = useState<string | null>(null);

  const handleExtract = async () => {
    setExtracting(true);
    setShowSuggestions(false);
    setSuggestions([]);
    setExtractError(null);
    try {
      // Collect text from all experiences (supports both flat and multi-period formats)
      const experiences = await experiencesApi.list(resumeId);
      const expParts: string[] = [];
      const PERIOD_FIELDS = ['context', 'day_to_day', 'technical', 'projects', 'skills_used', 'impact'] as const;
      for (const exp of experiences) {
        const c = (exp.content ?? {}) as Record<string, unknown>;
        const periods = c.periods as Array<Record<string, unknown>> | undefined;
        if (periods && Array.isArray(periods) && periods.length > 0) {
          // Multi-period format
          for (const period of periods) {
            for (const field of PERIOD_FIELDS) {
              const val = period[field];
              if (typeof val === 'string' && val.trim()) expParts.push(val);
            }
          }
        } else {
          // Legacy flat format
          for (const val of Object.values(c)) {
            if (typeof val === 'string' && val.trim()) expParts.push(val);
          }
        }
      }

      // Collect text from projects section
      const projParts: string[] = [];
      try {
        const projSection = await sectionsApi.get(resumeId, 'projects');
        const projContent = projSection.content;
        const traverse = (obj: unknown) => {
          if (typeof obj === 'string' && obj.trim()) projParts.push(obj);
          else if (Array.isArray(obj)) obj.forEach(traverse);
          else if (obj && typeof obj === 'object') Object.values(obj as Record<string, unknown>).forEach(traverse);
        };
        traverse(projContent);
      } catch { /* projects section may not exist */ }

      const combined = [...expParts, ...projParts].join('\n').slice(0, 4500);
      if (combined.trim().length < 20) {
        setExtractError('Add some experience content first — fill in the technical, day-to-day, or skills fields.');
        return;
      }

      const { skills: extracted } = await resumesApi.suggestSkills(resumeId, combined);

      // Filter out skills already in the list
      const existing = new Set(skills.map((s) => s.name.toLowerCase()));
      const fresh = extracted.filter((s) => !existing.has(s.name.toLowerCase()));

      setSuggestions(fresh);
      setDismissed(new Set());
      setShowSuggestions(true);
    } catch {
      setExtractError('Extraction failed — please try again.');
    } finally {
      setExtracting(false);
    }
  };

  const toggleDismiss = (name: string) => {
    setDismissed((prev) => {
      const next = new Set(prev);
      if (next.has(name)) next.delete(name); else next.add(name);
      return next;
    });
  };

  const handleAddSuggested = () => {
    const toAdd = suggestions.filter((s) => !dismissed.has(s.name));
    if (toAdd.length === 0) { setShowSuggestions(false); return; }
    const existingNames = new Set(skills.map((s) => s.name.toLowerCase()));
    const newSkills: Skill[] = toAdd
      .filter((s) => !existingNames.has(s.name.toLowerCase()))
      .map((s) => ({
        name: s.name,
        category: s.category as SkillCategory,
        proficiency: 'working' as const,
        context: '',
      }));
    if (newSkills.length === 0) { setShowSuggestions(false); return; }
    const next = [...skills, ...newSkills];
    setSkills(next);
    trigger(() => persist(next));
    setShowSuggestions(false);
    setSuggestions([]);
  };

  useEffect(() => {
    if (section?.content) {
      const c = section.content as unknown as SkillsContent;
      setSkills(c.skills ?? []);
    }
  }, [section]);

  const persist = useCallback(
    async (nextSkills: Skill[]) => {
      const content: Record<string, unknown> = { skills: nextSkills };
      if (section) {
        await update.mutateAsync({ sectionType: 'skills', data: { content } });
      } else {
        await upsert.mutateAsync({ section_type: 'skills', content });
      }
    },
    [section, update, upsert],
  );

  const handleAdd = () => {
    if (!draft.name.trim()) return;
    const skill: Skill = {
      name: draft.name.trim(),
      category: draft.category,
      proficiency: draft.proficiency,
      context: draft.context,
      years: draft.years,
    };
    let next: Skill[];
    if (editIndex !== null) {
      next = skills.map((s, i) => (i === editIndex ? skill : s));
      setEditIndex(null);
    } else {
      next = [...skills, skill];
    }
    setSkills(next);
    setDraft(emptySkill());
    setShowForm(false);
    trigger(() => persist(next));
  };

  const handleDelete = (index: number) => {
    const next = skills.filter((_, i) => i !== index);
    setSkills(next);
    trigger(() => persist(next));
  };

  const handleEdit = (index: number) => {
    setDraft({ ...skills[index] });
    setEditIndex(index);
    setShowForm(true);
  };

  const handleCancel = () => {
    setDraft(emptySkill());
    setEditIndex(null);
    setShowForm(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Skills</h2>
        <div className="flex items-center gap-3">
          <SaveButton status={status} onSave={() => flush(() => persist(skills))} />
          <Button size="sm" variant="secondary" onClick={handleExtract} loading={extracting}>
            ✨ Extract from Experiences
          </Button>
        </div>
      </div>

      {/* Error message */}
      {extractError && (
        <p className="text-sm text-red-600">{extractError}</p>
      )}

      {/* Suggestions panel */}
      {showSuggestions && (
        <div className="border border-blue-200 bg-blue-50 rounded-lg p-3 space-y-2">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-blue-800">
              {suggestions.length > 0
                ? 'Skills found in your experiences & projects — click to deselect'
                : 'No new skills found (all detected skills are already in your list)'}
            </p>
            <button
              onClick={() => setShowSuggestions(false)}
              className="text-blue-400 hover:text-blue-600"
              aria-label="Dismiss"
            >
              <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
            </button>
          </div>
          {suggestions.length > 0 && (
            <>
              <div className="flex flex-wrap gap-1.5">
                {suggestions.map((skill) => {
                  const isDismissed = dismissed.has(skill.name);
                  return (
                    <button
                      key={skill.name}
                      onClick={() => toggleDismiss(skill.name)}
                      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors ${
                        isDismissed
                          ? 'bg-gray-100 text-gray-400 line-through'
                          : 'bg-blue-100 text-blue-700 hover:bg-blue-200'
                      }`}
                    >
                      {skill.name}
                      <span className="ml-0.5">{isDismissed ? '+' : '×'}</span>
                    </button>
                  );
                })}
              </div>
              <div className="flex items-center gap-3">
                <Button
                  size="sm"
                  onClick={handleAddSuggested}
                  disabled={suggestions.every((s) => dismissed.has(s.name))}
                >
                  Add Selected
                </Button>
                <button
                  onClick={() => setShowSuggestions(false)}
                  className="text-sm text-gray-500 hover:text-gray-700"
                >
                  Dismiss
                </button>
              </div>
            </>
          )}
        </div>
      )}

      {skills.length === 0 && !showForm && (
        <p className="text-sm text-gray-500">No skills added yet. Click below to add your first skill.</p>
      )}

      {skills.length > 0 && (
        <ul className="divide-y divide-gray-200 border border-gray-200 rounded-lg">
          {skills.map((skill, i) => (
            <li key={i} className="flex items-center justify-between px-4 py-3">
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-gray-900">{skill.name}</span>
                  <span className="rounded-full bg-blue-50 px-2 py-0.5 text-xs text-blue-700">
                    {CATEGORIES.find((c) => c.value === skill.category)?.label ?? skill.category}
                  </span>
                  <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600">
                    {PROFICIENCIES.find((p) => p.value === skill.proficiency)?.label ?? skill.proficiency}
                  </span>
                  {skill.years !== undefined && skill.years > 0 && (
                    <span className="text-xs text-gray-500">{skill.years}y</span>
                  )}
                </div>
                {skill.context && (
                  <p className="mt-0.5 text-sm text-gray-500 truncate">{skill.context}</p>
                )}
              </div>
              <div className="flex items-center gap-1 ml-4 shrink-0">
                <button onClick={() => handleEdit(i)} className="p-1 text-gray-400 hover:text-blue-600">
                  <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M13.586 3.586a2 2 0 112.828 2.828l-.793.793-2.828-2.828.793-.793zM11.379 5.793L3 14.172V17h2.828l8.38-8.379-2.83-2.828z" />
                  </svg>
                </button>
                <button onClick={() => handleDelete(i)} className="p-1 text-gray-400 hover:text-red-600">
                  <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      {showForm && (
        <div className="border border-gray-200 rounded-lg p-4 space-y-4 bg-gray-50">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              label="Skill Name"
              placeholder="e.g. TypeScript"
              value={draft.name}
              onChange={(e) => setDraft({ ...draft, name: e.target.value })}
            />
            <div>
              <label className="label-base">Category</label>
              <select
                className="input-base"
                value={draft.category}
                onChange={(e) => setDraft({ ...draft, category: e.target.value as SkillCategory })}
              >
                {CATEGORIES.map((c) => (
                  <option key={c.value} value={c.value}>{c.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label-base">Proficiency</label>
              <select
                className="input-base"
                value={draft.proficiency}
                onChange={(e) => setDraft({ ...draft, proficiency: e.target.value as SkillProficiency })}
              >
                {PROFICIENCIES.map((p) => (
                  <option key={p.value} value={p.value}>{p.label}</option>
                ))}
              </select>
            </div>
            <Input
              label="Years of Experience"
              type="number"
              min={0}
              placeholder="e.g. 3"
              value={draft.years ?? ''}
              onChange={(e) => setDraft({ ...draft, years: e.target.value ? Number(e.target.value) : undefined })}
            />
          </div>
          <div>
            <label className="label-base">Context</label>
            <textarea
              className="input-base"
              rows={2}
              placeholder="How did you use this skill? In what context?"
              value={draft.context}
              onChange={(e) => setDraft({ ...draft, context: e.target.value })}
            />
          </div>
          <div className="flex gap-2">
            <Button size="sm" onClick={handleAdd} disabled={!draft.name.trim()}>
              {editIndex !== null ? 'Update Skill' : 'Add Skill'}
            </Button>
            <Button size="sm" variant="secondary" onClick={handleCancel}>
              Cancel
            </Button>
          </div>
        </div>
      )}

      {!showForm && (
        <Button size="sm" variant="secondary" onClick={() => setShowForm(true)}>
          + Add Skill
        </Button>
      )}
    </div>
  );
}
