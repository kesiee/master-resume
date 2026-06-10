'use client';

import { useState, useCallback, useEffect, useRef } from 'react';
import type { Education, EducationCreate, EducationContent } from '../../../src/types/api';
import {
  useEducations,
  useCreateEducation,
  useUpdateEducation,
  useDeleteEducation,
} from '../../../lib/hooks/useResume';
import { useAutoSave } from '../../../lib/hooks/useAutoSave';
import Input from '../../ui/Input';
import Textarea from '../../ui/Textarea';
import Button from '../../ui/Button';
import { SaveButton } from '../AutoSaveIndicator';
import WordCountBadge from '../../ui/WordCountBadge';

interface EducationSectionProps {
  resumeId: string;
}

const CONTENT_FIELDS: {
  key: keyof EducationContent;
  label: string;
  placeholder: string;
  helpText: string;
  targetWords: number;
}[] = [
  {
    key: 'context',
    label: 'Context',
    placeholder: 'What was this program about? What drew you to it?',
    helpText: 'Describe the program, department, and why you chose it.',
    targetWords: 40,
  },
  {
    key: 'thesis_or_capstone',
    label: 'Thesis / Capstone',
    placeholder: 'Title and brief description of your thesis or capstone project.',
    helpText: 'If applicable, describe the research or project you completed.',
    targetWords: 30,
  },
  {
    key: 'relevant_coursework',
    label: 'Relevant Coursework',
    placeholder: 'List courses relevant to your target roles.',
    helpText: 'Focus on advanced or specialized courses, not general requirements.',
    targetWords: 30,
  },
  {
    key: 'achievements',
    label: 'Achievements',
    placeholder: 'Dean\'s list, awards, scholarships, TA positions, etc.',
    helpText: 'Academic honors, scholarships, teaching roles, or notable projects.',
    targetWords: 30,
  },
  {
    key: 'why_it_mattered',
    label: 'Why It Mattered',
    placeholder: 'How did this education shape your career direction?',
    helpText: 'Connect your education to your career goals and skills.',
    targetWords: 30,
  },
];

function countWords(text: string): number {
  return text.split(/\s+/).filter(Boolean).length;
}

function countEducationWords(content: EducationContent): number {
  return Object.values(content)
    .filter((v): v is string => typeof v === 'string')
    .reduce((sum, v) => sum + countWords(v), 0);
}

const emptyForm = () => ({
  institution: '',
  degree: '',
  field_of_study: '',
  start_date: '',
  end_date: '',
  gpa: '',
});

// ── Per-card detail panel with its own auto-save ───────────────

interface EducationCardDetailProps {
  resumeId: string;
  edu: Education;
  onDelete: () => void;
}

function EducationCardDetail({ resumeId, edu, onDelete }: EducationCardDetailProps) {
  const updateEdu = useUpdateEducation(resumeId);
  const { status, trigger, flush } = useAutoSave();

  // Accumulate all field changes per card so Save captures everything
  const contentRef = useRef<EducationContent>(edu.content || {});
  const gpaRef = useRef<number | undefined>(edu.gpa);
  const [displayContent, setDisplayContent] = useState<EducationContent>(edu.content || {});
  const [displayGpa, setDisplayGpa] = useState<string>(edu.gpa != null ? String(edu.gpa) : '');

  // Sync from server on first mount for this edu id (not on every refetch)
  useEffect(() => {
    contentRef.current = edu.content || {};
    gpaRef.current = edu.gpa;
    setDisplayContent(edu.content || {});
    setDisplayGpa(edu.gpa != null ? String(edu.gpa) : '');
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [edu.id]);

  const handleContentChange = (field: keyof EducationContent, value: string) => {
    const next: EducationContent = { ...contentRef.current, [field]: value };
    contentRef.current = next;
    setDisplayContent(next);
    trigger(() =>
      updateEdu.mutateAsync({ id: edu.id, data: { content: next } }).then(() => {}),
    );
  };

  const handleGpaChange = (value: string) => {
    setDisplayGpa(value);
    gpaRef.current = value ? Number(value) : undefined;
    trigger(() =>
      updateEdu.mutateAsync({ id: edu.id, data: { gpa: gpaRef.current } }).then(() => {}),
    );
  };

  const saveAll = useCallback(async () => {
    await updateEdu.mutateAsync({
      id: edu.id,
      data: { content: contentRef.current, gpa: gpaRef.current },
    });
  }, [edu.id, updateEdu]);

  return (
    <div className="border-t border-gray-200 px-4 py-4 space-y-4">
      <Input
        label="GPA"
        type="number"
        min={0}
        max={4}
        step={0.01}
        placeholder="3.85"
        value={displayGpa}
        onChange={(e) => handleGpaChange(e.target.value)}
      />
      {CONTENT_FIELDS.map((field) => {
        const value = (displayContent[field.key] as string) ?? '';
        return (
          <Textarea
            key={field.key}
            label={field.label}
            placeholder={field.placeholder}
            hint={field.helpText}
            rows={3}
            value={value}
            onChange={(e) => handleContentChange(field.key, e.target.value)}
            wordCount={countWords(value)}
            targetWords={field.targetWords}
          />
        );
      })}
      <div className="flex items-center justify-between pt-2">
        <Button size="sm" variant="danger" onClick={onDelete}>
          Delete Education
        </Button>
        <SaveButton status={status} onSave={() => flush(saveAll)} />
      </div>
    </div>
  );
}

// ── Main section ───────────────────────────────────────────────

export default function EducationSection({ resumeId }: EducationSectionProps) {
  const { data: educations = [], isLoading } = useEducations(resumeId);
  const createEdu = useCreateEducation(resumeId);
  const deleteEdu = useDeleteEducation(resumeId);

  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [showAddForm, setShowAddForm] = useState(false);
  const [draft, setDraft] = useState(emptyForm());

  const sorted = [...educations].sort((a, b) => a.sort_order - b.sort_order);

  const handleCreate = async () => {
    if (!draft.institution.trim() || !draft.degree.trim() || !draft.field_of_study.trim() || !draft.start_date) return;
    const payload: EducationCreate = {
      institution: draft.institution.trim(),
      degree: draft.degree.trim(),
      field_of_study: draft.field_of_study.trim(),
      start_date: draft.start_date,
      end_date: draft.end_date || undefined,
      gpa: draft.gpa ? Number(draft.gpa) : undefined,
      sort_order: educations.length,
    };
    await createEdu.mutateAsync(payload);
    setDraft(emptyForm());
    setShowAddForm(false);
  };

  const handleDelete = async (id: string) => {
    if (expandedId === id) setExpandedId(null);
    await deleteEdu.mutateAsync(id);
  };

  if (isLoading) {
    return <div className="text-sm text-gray-500">Loading education...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Education</h2>
      </div>

      {sorted.length === 0 && !showAddForm && (
        <p className="text-sm text-gray-500">No education entries added yet.</p>
      )}

      <div className="space-y-4">
        {sorted.map((edu) => {
          const isExpanded = expandedId === edu.id;
          const wc = countEducationWords(edu.content || {});

          return (
            <div key={edu.id} className="border border-gray-200 rounded-lg overflow-hidden">
              <button
                onClick={() => setExpandedId(isExpanded ? null : edu.id)}
                className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-gray-50"
              >
                <div>
                  <p className="font-medium text-gray-900">{edu.degree} in {edu.field_of_study}</p>
                  <p className="text-sm text-gray-500">
                    {edu.institution}
                    {' \u00B7 '}
                    {edu.start_date}
                    {' \u2013 '}
                    {edu.end_date ?? 'Present'}
                    {edu.gpa != null && ` \u00B7 GPA: ${edu.gpa}`}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <WordCountBadge count={wc} target={100} />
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
                <EducationCardDetail
                  resumeId={resumeId}
                  edu={edu}
                  onDelete={() => handleDelete(edu.id)}
                />
              )}
            </div>
          );
        })}
      </div>

      {showAddForm && (
        <div className="border border-gray-200 rounded-lg p-4 space-y-4 bg-gray-50">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              label="Institution"
              placeholder="Stanford University"
              value={draft.institution}
              onChange={(e) => setDraft({ ...draft, institution: e.target.value })}
            />
            <Input
              label="Degree"
              placeholder="Bachelor of Science"
              value={draft.degree}
              onChange={(e) => setDraft({ ...draft, degree: e.target.value })}
            />
            <Input
              label="Field of Study"
              placeholder="Computer Science"
              value={draft.field_of_study}
              onChange={(e) => setDraft({ ...draft, field_of_study: e.target.value })}
            />
            <Input
              label="GPA"
              type="number"
              min={0}
              max={4}
              step={0.01}
              placeholder="3.85"
              value={draft.gpa}
              onChange={(e) => setDraft({ ...draft, gpa: e.target.value })}
            />
            <Input
              label="Start Date"
              type="date"
              value={draft.start_date}
              onChange={(e) => setDraft({ ...draft, start_date: e.target.value })}
            />
            <Input
              label="End Date"
              type="date"
              value={draft.end_date}
              onChange={(e) => setDraft({ ...draft, end_date: e.target.value })}
            />
          </div>
          <div className="flex gap-2">
            <Button
              size="sm"
              onClick={handleCreate}
              loading={createEdu.isPending}
              disabled={!draft.institution.trim() || !draft.degree.trim() || !draft.field_of_study.trim() || !draft.start_date}
            >
              Add Education
            </Button>
            <Button size="sm" variant="secondary" onClick={() => { setShowAddForm(false); setDraft(emptyForm()); }}>
              Cancel
            </Button>
          </div>
        </div>
      )}

      {!showAddForm && (
        <Button size="sm" variant="secondary" onClick={() => setShowAddForm(true)}>
          + Add Education
        </Button>
      )}
    </div>
  );
}
