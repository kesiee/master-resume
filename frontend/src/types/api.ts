// API Types — auto-generated from OpenAPI spec
// Source of truth: docs/openapi.yaml
// Do not edit manually — update openapi.yaml and regenerate

// ── Auth ──────────────────────────────────────────────────────

export interface User {
  id: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
}

// ── Master Resume ─────────────────────────────────────────────

export interface MasterResume {
  id: string;
  user_id: string;
  title?: string;
  completeness: number; // 0.0 - 1.0
  version: number;
  created_at: string; // ISO 8601
  updated_at: string; // ISO 8601
}

export interface ResumeCreate {
  title?: string;
}

export interface ResumeUpdate {
  title?: string;
}

// ── Sections ──────────────────────────────────────────────────

export type SectionType =
  | 'personal'
  | 'skills'
  | 'projects'
  | 'publications'
  | 'certifications'
  | 'leadership'
  | 'volunteer'
  | 'coursework'
  | 'honors'
  | 'affiliations'
  | 'languages'
  | 'interests';

export interface ResumeSection {
  id: string;
  resume_id: string;
  section_type: SectionType;
  content: Record<string, unknown>; // JSONB — see docs/sections/ for field definitions
  word_count: number;
  created_at: string;
  updated_at: string;
}

export interface SectionCreate {
  section_type: SectionType;
  content: Record<string, unknown>;
}

export interface SectionUpdate {
  content: Record<string, unknown>;
}

// ── Personal Section Content ──────────────────────────────────

export interface PersonalContent {
  name: string;
  email: string;
  phone?: string;
  location?: string;
  linkedin?: string;
  github?: string;
  portfolio?: string;
  website?: string;
}

// ── Skills Section Content ────────────────────────────────────

export type SkillProficiency = 'familiar' | 'working' | 'advanced' | 'expert';
export type SkillCategory =
  | 'programming_languages'
  | 'frameworks'
  | 'databases'
  | 'tools'
  | 'cloud'
  | 'ml'
  | 'soft_skills';

export interface Skill {
  name: string;
  category: SkillCategory;
  proficiency: SkillProficiency;
  years?: number;
  context: string;
}

export interface SkillsContent {
  skills: Skill[];
}

// ── Experience ────────────────────────────────────────────────

export type EmploymentType =
  | 'full-time'
  | 'part-time'
  | 'contract'
  | 'freelance'
  | 'internship';

export interface LocationData {
  city: string;
  state?: string;
  country?: string;
  remote?: boolean;
}

export interface ExperiencePeriod {
  id: string;
  role: string;
  start_date: string;
  end_date: string;
  is_current: boolean;
  context: string;
  day_to_day: string;
  technical: string;
  projects: string;
  skills_used: string;
  impact: string;
}

export interface ExperienceContent {
  periods?: ExperiencePeriod[];
  // legacy single-period fields (used when periods is absent)
  context?: string;
  day_to_day?: string;
  technical?: string;
  projects?: string;
  skills_used?: string;
  impact?: string;
}

export interface Experience {
  id: string;
  resume_id: string;
  company: string;
  role: string;
  employment_type: EmploymentType;
  location: LocationData;
  start_date: string; // YYYY-MM-DD
  end_date?: string;  // YYYY-MM-DD or null
  is_current: boolean;
  content: ExperienceContent;
  word_count: number;
  sort_order: number;
  created_at: string;
  updated_at: string;
}

export interface ExperienceCreate {
  company: string;
  role: string;
  employment_type: EmploymentType;
  location: LocationData;
  start_date: string;
  end_date?: string;
  is_current?: boolean;
  content?: ExperienceContent;
  sort_order?: number;
}

export interface ExperienceUpdate {
  company?: string;
  role?: string;
  employment_type?: EmploymentType;
  location?: LocationData;
  start_date?: string;
  end_date?: string;
  is_current?: boolean;
  content?: ExperienceContent;
  sort_order?: number;
}

// ── Education ─────────────────────────────────────────────────

export interface EducationContent {
  context?: string;
  thesis_or_capstone?: string;
  relevant_coursework?: string;
  achievements?: string;
  why_it_mattered?: string;
}

export interface Education {
  id: string;
  resume_id: string;
  institution: string;
  degree: string;
  field_of_study: string;
  start_date: string;
  end_date?: string;
  gpa?: number;
  content: EducationContent;
  sort_order: number;
  created_at: string;
  updated_at: string;
}

export interface EducationCreate {
  institution: string;
  degree: string;
  field_of_study: string;
  start_date: string;
  end_date?: string;
  gpa?: number;
  content?: EducationContent;
  sort_order?: number;
}

export interface EducationUpdate {
  institution?: string;
  degree?: string;
  field_of_study?: string;
  start_date?: string;
  end_date?: string;
  gpa?: number;
  content?: EducationContent;
  sort_order?: number;
}

// ── Generation ────────────────────────────────────────────────

export type GenerationStatus = 'pending' | 'generating' | 'done' | 'failed';

export interface JDAnalysis {
  title: string;
  seniority: 'junior' | 'mid' | 'senior' | 'staff' | 'principal' | 'director';
  company?: string;
  company_type?: string;
  domain?: string;
  required_skills: string[];
  preferred_skills: string[];
  key_responsibilities: string[];
  years_experience_required?: number;
  education_requirement?: string;
}

export interface GeneratedExperience {
  company: string;
  role: string;
  start_date?: string;
  end_date?: string;
  is_current: boolean;
  location?: string;
  bullets: string[];
}

export interface GeneratedSkills {
  programming_languages?: string[];
  frameworks?: string[];
  databases?: string[];
  tools?: string[];
  cloud?: string[];
  ml?: string[];
  other?: string[];
}

export interface GeneratedProject {
  name: string;
  description: string;
  tech_stack: string[];
  url?: string;
}

export interface GeneratedEducation {
  institution: string;
  degree: string;
  field?: string;
  graduation_year?: string;
}

export interface GeneratedContent {
  personal: PersonalContent;
  summary: string;
  experience: GeneratedExperience[];
  skills: GeneratedSkills;
  education: GeneratedEducation[];
  projects: GeneratedProject[];
}

export interface GeneratedResume {
  id: string;
  user_id: string;
  master_resume_id: string;
  title?: string;
  jd_text: string;
  jd_analysis: JDAnalysis;
  generated_content: GeneratedContent;
  latex_source?: string;
  pdf_path?: string;
  status: GenerationStatus;
  error_message?: string;
  created_at: string;
  updated_at: string;
}

export interface GenerateResumeRequest {
  master_resume_id: string;
  jd_text: string;
  title?: string;
}

export interface GenerateResumeResponse {
  id: string;
  status: GenerationStatus;
}

export interface GenerationStatusResponse {
  id: string;
  status: GenerationStatus;
  error?: string;
}

// ── Quota ─────────────────────────────────────────────────────

export interface QuotaStatus {
  plan: 'free' | 'pro';
  generations_this_month: number;
  monthly_limit: number;
  generations_remaining: number;
  resets_at?: string;
}

// ── Errors ────────────────────────────────────────────────────

export interface APIError {
  detail: string;
  status_code: number;
}
