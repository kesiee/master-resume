'use client';

import { useState, useCallback } from 'react';
import Link from 'next/link';
import type { SectionType } from '../../src/types/api';
import type { SectionEditorConfig } from '../../src/types/ui';
import { useResume, useSections, useExperiences, useEducations, useUpdateResume } from '../../lib/hooks/useResume';
import { useAutoSave } from '../../lib/hooks/useAutoSave';
import CompletenessBar from './CompletenessBar';
import AutoSaveIndicator from './AutoSaveIndicator';
import SectionNav from './SectionNav';
import PersonalSection from './sections/PersonalSection';
import ExperienceSection from './sections/ExperienceSection';
import EducationSection from './sections/EducationSection';
import SkillsSection from './sections/SkillsSection';
import SimpleSection from './sections/SimpleSection';

interface ResumeEditorProps {
  resumeId: string;
}

const SIMPLE_SECTION_CONFIGS: Record<string, SectionEditorConfig> = {
  projects: {
    label: 'Projects',
    fieldKey: 'text',
    placeholder: 'Describe your notable projects. Include what you built, the tech stack, challenges, and outcomes.',
    targetWords: 200,
    minWords: 50,
    helpText: 'Personal or professional projects that showcase your skills.',
  },
  publications: {
    label: 'Publications',
    fieldKey: 'text',
    placeholder: 'List your publications, papers, or articles. Include title, venue, year, and brief description.',
    targetWords: 100,
    minWords: 20,
    helpText: 'Academic papers, blog posts, or industry publications.',
  },
  certifications: {
    label: 'Certifications',
    fieldKey: 'text',
    placeholder: 'List your certifications with issuing organization and date obtained.',
    targetWords: 50,
    minWords: 10,
    helpText: 'Professional certifications and licenses.',
  },
  leadership: {
    label: 'Leadership',
    fieldKey: 'text',
    placeholder: 'Describe leadership roles, mentoring, or team management experiences.',
    targetWords: 80,
    minWords: 20,
    helpText: 'Leadership positions, mentoring, or community organizing.',
  },
  volunteer: {
    label: 'Volunteer',
    fieldKey: 'text',
    placeholder: 'Describe volunteer work and community contributions.',
    targetWords: 50,
    minWords: 10,
    helpText: 'Volunteer experiences and community involvement.',
  },
  languages: {
    label: 'Languages',
    fieldKey: 'text',
    placeholder: 'List languages and your proficiency level (native, fluent, conversational, basic).',
    targetWords: 30,
    minWords: 5,
    helpText: 'Spoken and written languages.',
  },
  interests: {
    label: 'Interests',
    fieldKey: 'text',
    placeholder: 'Hobbies, interests, or activities outside of work.',
    targetWords: 30,
    minWords: 5,
    helpText: 'Personal interests that show personality.',
  },
  coursework: {
    label: 'Coursework',
    fieldKey: 'text',
    placeholder: 'Notable courses, MOOCs, or training programs completed.',
    targetWords: 50,
    minWords: 10,
    helpText: 'Relevant coursework or continuing education.',
  },
  honors: {
    label: 'Honors & Awards',
    fieldKey: 'text',
    placeholder: 'Awards, honors, scholarships, or recognitions received.',
    targetWords: 50,
    minWords: 10,
    helpText: 'Academic or professional honors and awards.',
  },
};

export default function ResumeEditor({ resumeId }: ResumeEditorProps) {
  const { data: resume, isLoading: resumeLoading } = useResume(resumeId);
  const { data: sections = [] } = useSections(resumeId);
  const { data: experiences = [] } = useExperiences(resumeId);
  const { data: educations = [] } = useEducations(resumeId);
  const updateResume = useUpdateResume(resumeId);
  const { status: titleSaveStatus, trigger: triggerTitleSave } = useAutoSave();

  const [activeSection, setActiveSection] = useState<string>('personal');
  const [editingTitle, setEditingTitle] = useState(false);
  const [titleValue, setTitleValue] = useState('');

  const handleTitleClick = useCallback(() => {
    setTitleValue(resume?.title ?? '');
    setEditingTitle(true);
  }, [resume?.title]);

  const handleTitleBlur = useCallback(() => {
    setEditingTitle(false);
    const trimmed = titleValue.trim();
    if (trimmed && trimmed !== resume?.title) {
      triggerTitleSave(() => updateResume.mutateAsync({ title: trimmed }).then(() => {}));
    }
  }, [titleValue, resume?.title, triggerTitleSave, updateResume]);

  if (resumeLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <p className="text-gray-500">Loading resume...</p>
      </div>
    );
  }

  if (!resume) {
    return (
      <div className="flex flex-col items-center justify-center h-screen gap-4">
        <p className="text-gray-500">Resume not found.</p>
        <Link href="/dashboard" className="text-blue-600 hover:underline">
          Back to Dashboard
        </Link>
      </div>
    );
  }

  const renderActiveSection = () => {
    switch (activeSection) {
      case 'personal':
        return (
          <PersonalSection
            resumeId={resumeId}
            section={sections.find((s) => s.section_type === 'personal')}
          />
        );
      case 'experience':
        return <ExperienceSection resumeId={resumeId} />;
      case 'education':
        return <EducationSection resumeId={resumeId} />;
      case 'skills':
        return (
          <SkillsSection
            resumeId={resumeId}
            section={sections.find((s) => s.section_type === 'skills')}
          />
        );
      default: {
        const config = SIMPLE_SECTION_CONFIGS[activeSection];
        if (!config) return null;
        return (
          <SimpleSection
            resumeId={resumeId}
            sectionType={activeSection as SectionType}
            section={sections.find((s) => s.section_type === activeSection)}
            config={config}
          />
        );
      }
    }
  };

  return (
    <div className="flex flex-col h-screen">
      {/* Top bar */}
      <header className="flex items-center gap-4 border-b border-gray-200 bg-white px-4 py-3 shrink-0">
        <Link
          href="/dashboard"
          className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
        >
          <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M9.707 16.707a1 1 0 01-1.414 0l-6-6a1 1 0 010-1.414l6-6a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l4.293 4.293a1 1 0 010 1.414z" clipRule="evenodd" />
          </svg>
          Dashboard
        </Link>

        <div className="flex-1 min-w-0">
          {editingTitle ? (
            <input
              autoFocus
              className="text-lg font-semibold text-gray-900 bg-transparent border-b-2 border-blue-500 outline-none px-1 w-full max-w-md"
              value={titleValue}
              onChange={(e) => setTitleValue(e.target.value)}
              onBlur={handleTitleBlur}
              onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur(); }}
            />
          ) : (
            <button
              onClick={handleTitleClick}
              className="text-lg font-semibold text-gray-900 hover:text-blue-600 truncate block"
            >
              {resume.title || 'Untitled Resume'}
            </button>
          )}
        </div>

        <div className="w-48 shrink-0">
          <CompletenessBar completeness={resume.completeness} />
        </div>

        <AutoSaveIndicator status={titleSaveStatus} />

        <Link
          href={`/resume/${resumeId}/generate`}
          className="btn-primary text-sm px-4 py-2 shrink-0"
        >
          Generate Resume
        </Link>
      </header>

      {/* Body */}
      <div className="flex flex-1 overflow-hidden">
        <SectionNav
          activeSection={activeSection}
          onSelect={setActiveSection}
          sections={sections}
          experiences={experiences}
          educations={educations}
          resume={resume}
        />

        <main className="flex-1 overflow-y-auto p-6">
          {renderActiveSection()}
        </main>
      </div>
    </div>
  );
}
