'use client';

import type { ResumeSection, Experience, Education, MasterResume } from '../../src/types/api';
import WordCountBadge from '../ui/WordCountBadge';

const SECTION_ORDER = [
  'personal',
  'experience',
  'education',
  'skills',
  'projects',
  'publications',
  'certifications',
  'leadership',
  'volunteer',
  'languages',
  'interests',
  'coursework',
  'honors',
] as const;

const SECTION_LABELS: Record<string, string> = {
  personal: 'Personal Info',
  experience: 'Experience',
  education: 'Education',
  skills: 'Skills',
  projects: 'Projects',
  publications: 'Publications',
  certifications: 'Certifications',
  leadership: 'Leadership',
  volunteer: 'Volunteer',
  languages: 'Languages',
  interests: 'Interests',
  coursework: 'Coursework',
  honors: 'Honors',
};

const TARGET_WORDS: Record<string, number> = {
  personal: 30,
  experience: 200,
  education: 100,
  skills: 100,
  projects: 200,
  publications: 100,
  certifications: 50,
  leadership: 80,
  volunteer: 50,
  languages: 30,
  interests: 30,
  coursework: 50,
  honors: 50,
};

interface SectionNavProps {
  activeSection: string | null;
  onSelect: (section: string) => void;
  sections: ResumeSection[];
  experiences: Experience[];
  educations: Education[];
  resume: MasterResume;
}

function getWordCount(
  sectionType: string,
  sections: ResumeSection[],
  experiences: Experience[],
  educations: Education[],
): number {
  if (sectionType === 'experience') {
    return experiences.reduce((sum, exp) => sum + (exp.word_count || 0), 0);
  }
  if (sectionType === 'education') {
    return educations.reduce((sum, edu) => sum + (edu.sort_order !== undefined ? countEducationWords(edu) : 0), 0);
  }
  const section = sections.find((s) => s.section_type === sectionType);
  return section?.word_count ?? 0;
}

function countEducationWords(edu: Education): number {
  const content = edu.content || {};
  return Object.values(content)
    .filter((v): v is string => typeof v === 'string')
    .join(' ')
    .split(/\s+/)
    .filter(Boolean).length;
}

export default function SectionNav({
  activeSection,
  onSelect,
  sections,
  experiences,
  educations,
}: SectionNavProps) {
  return (
    <nav className="w-[250px] shrink-0 border-r border-gray-200 bg-gray-50 overflow-y-auto">
      <ul className="py-2">
        {SECTION_ORDER.map((type) => {
          const wordCount = getWordCount(type, sections, experiences, educations);
          const target = TARGET_WORDS[type];
          const isComplete = wordCount >= target * 0.8;
          const isActive = activeSection === type;

          return (
            <li key={type}>
              <button
                onClick={() => onSelect(type)}
                className={`w-full flex items-center justify-between px-4 py-2.5 text-left text-sm transition-colors ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 border-r-2 border-blue-600'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                <span className="flex items-center gap-2">
                  {isComplete && (
                    <svg className="h-4 w-4 text-green-500 shrink-0" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                  )}
                  <span>{SECTION_LABELS[type]}</span>
                </span>
                <WordCountBadge count={wordCount} target={target} />
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
