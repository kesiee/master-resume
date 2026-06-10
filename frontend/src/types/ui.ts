// UI State Types — internal frontend state shapes
// These are NOT API types — they represent component/store state

import type { SectionType, GenerationStatus } from './api';

// ── Auto-save ─────────────────────────────────────────────────

export type SaveStatus = 'idle' | 'saving' | 'saved' | 'error';

export interface AutoSaveState {
  status: SaveStatus;
  lastSavedAt?: Date;
  errorMessage?: string;
}

// ── Resume Editor ─────────────────────────────────────────────

export interface SectionNavItem {
  type: SectionType | 'experience' | 'education';
  label: string;
  isComplete: boolean;
  wordCount: number;
  targetWordCount: number;
}

export interface ResumeEditorState {
  activeSection: SectionType | 'experience' | 'education' | null;
  completeness: number; // 0.0 - 1.0
  saveStatus: SaveStatus;
  isLoading: boolean;
}

// ── Generation ────────────────────────────────────────────────

export type GenerationUIStatus =
  | 'idle'
  | 'parsing_jd'
  | 'generating'
  | 'polling'
  | 'done'
  | 'error'
  | 'quota_exceeded';

export interface GenerationState {
  status: GenerationUIStatus;
  generationId?: string;
  errorMessage?: string;
  progressPct?: number;
}

// ── Dashboard ─────────────────────────────────────────────────

export interface DashboardState {
  isCreatingResume: boolean;
  deletingResumeId?: string;
}

// ── Toast Notifications ───────────────────────────────────────

export type ToastType = 'success' | 'error' | 'info' | 'warning';

export interface Toast {
  id: string;
  type: ToastType;
  message: string;
  duration?: number; // ms, default 3000
}

// ── Modal ─────────────────────────────────────────────────────

export interface ModalState {
  isOpen: boolean;
  title?: string;
  onConfirm?: () => void;
  onCancel?: () => void;
}

// ── Section Editor Props ──────────────────────────────────────

export interface SectionEditorConfig {
  label: string;
  fieldKey: string;
  placeholder: string;
  targetWords: number;
  minWords: number;
  helpText: string;
}

// Section editor configs keyed by section type
export const SECTION_EDITOR_CONFIGS: Record<string, SectionEditorConfig> = {
  context: {
    label: 'Context',
    fieldKey: 'context',
    placeholder: 'What does your team/company actually build? What is your role in the product?',
    targetWords: 80,
    minWords: 30,
    helpText: 'Describe the team, product, and your place in it. This helps the LLM generate relevant bullets.',
  },
  day_to_day: {
    label: 'Day-to-Day',
    fieldKey: 'day_to_day',
    placeholder: 'What does a typical week look like? What decisions do you own?',
    targetWords: 100,
    minWords: 40,
    helpText: 'Weekly responsibilities, meetings, decisions you own, and who you collaborate with.',
  },
  technical: {
    label: 'Technical Work',
    fieldKey: 'technical',
    placeholder: 'What systems, languages, and architecture patterns do you work with?',
    targetWords: 120,
    minWords: 50,
    helpText: 'Technical depth: languages, systems, scale (requests/sec, data size), architecture patterns.',
  },
  projects: {
    label: 'Notable Projects',
    fieldKey: 'projects',
    placeholder: 'Describe 2-3 projects you\'re proud of. What was the problem, what did you build, what was hard?',
    targetWords: 200,
    minWords: 80,
    helpText: 'The most important field. Describe projects with: problem, solution, technical approach, challenges, outcome.',
  },
  skills_used: {
    label: 'Skills Used',
    fieldKey: 'skills_used',
    placeholder: 'Which tools/languages did you use in this role, and HOW?',
    targetWords: 80,
    minWords: 30,
    helpText: 'Not just a list — explain how each technology was used in context.',
  },
  impact: {
    label: 'Impact',
    fieldKey: 'impact',
    placeholder: 'What changed because of your work? Include specific numbers.',
    targetWords: 80,
    minWords: 30,
    helpText: 'Quantified outcomes: latency, revenue, reliability, cost savings. Numbers make bullets strong.',
  },
};
