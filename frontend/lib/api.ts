import { supabase } from './supabase';
import type {
  MasterResume,
  ResumeCreate,
  ResumeUpdate,
  ResumeSection,
  SectionCreate,
  SectionUpdate,
  Experience,
  ExperienceCreate,
  ExperienceUpdate,
  Education,
  EducationCreate,
  EducationUpdate,
  GenerateResumeRequest,
  GenerateResumeResponse,
  GenerationStatusResponse,
  QuotaStatus,
  User,
} from '../src/types/api';

const BASE = process.env.NEXT_PUBLIC_API_BASE_URL!;

export class APIError extends Error {
  constructor(
    public readonly status: number,
    public readonly detail: string
  ) {
    super(detail);
    this.name = 'APIError';
  }
}

async function getToken(): Promise<string | null> {
  const { data } = await supabase.auth.getSession();
  return data.session?.access_token ?? null;
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = await getToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const res = await fetch(`${BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // ignore parse error
    }
    throw new APIError(res.status, detail);
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

// ── Auth ──────────────────────────────────────────────────────

export const authApi = {
  me: () => request<User>('/auth/me'),
};

// ── Resumes ───────────────────────────────────────────────────

export const resumesApi = {
  list: () => request<MasterResume[]>('/resumes'),
  get: (id: string) => request<MasterResume>(`/resumes/${id}`),
  create: (data: ResumeCreate) =>
    request<MasterResume>('/resumes', { method: 'POST', body: JSON.stringify(data) }),
  update: (id: string, data: ResumeUpdate) =>
    request<MasterResume>(`/resumes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: string) =>
    request<void>(`/resumes/${id}`, { method: 'DELETE' }),
  suggestSkills: (resumeId: string, text: string) =>
    request<{ skills: Array<{ name: string; category: string }> }>(`/resumes/${resumeId}/suggest-skills`, {
      method: 'POST',
      body: JSON.stringify({ text }),
    }),
};

// ── Sections ──────────────────────────────────────────────────

export const sectionsApi = {
  list: (resumeId: string) =>
    request<ResumeSection[]>(`/resumes/${resumeId}/sections`),
  get: (resumeId: string, sectionType: string) =>
    request<ResumeSection>(`/resumes/${resumeId}/sections/${sectionType}`),
  upsert: (resumeId: string, data: SectionCreate) =>
    request<ResumeSection>(`/resumes/${resumeId}/sections`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  update: (resumeId: string, sectionType: string, data: SectionUpdate) =>
    request<ResumeSection>(`/resumes/${resumeId}/sections/${sectionType}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  delete: (resumeId: string, sectionType: string) =>
    request<void>(`/resumes/${resumeId}/sections/${sectionType}`, { method: 'DELETE' }),
};

// ── Experiences ───────────────────────────────────────────────

export const experiencesApi = {
  list: (resumeId: string) =>
    request<Experience[]>(`/resumes/${resumeId}/experiences`),
  get: (resumeId: string, expId: string) =>
    request<Experience>(`/resumes/${resumeId}/experiences/${expId}`),
  create: (resumeId: string, data: ExperienceCreate) =>
    request<Experience>(`/resumes/${resumeId}/experiences`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  update: (resumeId: string, expId: string, data: ExperienceUpdate) =>
    request<Experience>(`/resumes/${resumeId}/experiences/${expId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  delete: (resumeId: string, expId: string) =>
    request<void>(`/resumes/${resumeId}/experiences/${expId}`, { method: 'DELETE' }),
};

// ── Education ─────────────────────────────────────────────────

export const educationApi = {
  list: (resumeId: string) =>
    request<Education[]>(`/resumes/${resumeId}/education`),
  get: (resumeId: string, eduId: string) =>
    request<Education>(`/resumes/${resumeId}/education/${eduId}`),
  create: (resumeId: string, data: EducationCreate) =>
    request<Education>(`/resumes/${resumeId}/education`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  update: (resumeId: string, eduId: string, data: EducationUpdate) =>
    request<Education>(`/resumes/${resumeId}/education/${eduId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  delete: (resumeId: string, eduId: string) =>
    request<void>(`/resumes/${resumeId}/education/${eduId}`, { method: 'DELETE' }),
};

// ── Generation ────────────────────────────────────────────────

// Full generated resume shape (generated_content from backend)
export interface GeneratedResumeDetail {
  id: string;
  status: string;
  title: string | null;
  jd_text: string;
  jd_analysis: Record<string, unknown>;
  generated_content: {
    personal: Record<string, string>;
    summary: string;
    experience: Array<{
      company: string;
      role: string;
      start_date: string;
      end_date: string | null;
      is_current: boolean;
      location: Record<string, string> | null;
      bullets: string[];
    }>;
    skills: Record<string, string[]>;
    education: Array<{
      institution: string;
      degree: string;
      field: string;
      graduation_year: string | null;
    }>;
    projects: Array<{
      name: string;
      description: string;
      tech_stack: string[];
      url?: string;
    }>;
    cover_letter: string;
    outreach_email: string;
    all_candidate_skills: string[];
  };
  created_at: string;
}

export const generationApi = {
  generate: (data: GenerateResumeRequest) =>
    request<GenerateResumeResponse>('/generate/resume', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  status: (genId: string) =>
    request<GenerationStatusResponse>(`/generate/${genId}/status`),
  quota: () => request<QuotaStatus>('/generate/quota'),
  getGeneration: (genId: string) =>
    request<GeneratedResumeDetail>(`/generate/${genId}`),
  updateContent: (genId: string, generated_content: Record<string, unknown>) =>
    request<{ id: string; status: string }>(`/generate/${genId}/content`, {
      method: 'PUT',
      body: JSON.stringify({ generated_content }),
    }),

  regenerateBullets: (genId: string, expIndex: number) =>
    request<{ bullets: string[] }>(
      `/generate/${genId}/regenerate-bullets/${expIndex}`,
      { method: 'POST' }
    ),

  downloadPdf: async (genId: string, filename = 'resume.pdf'): Promise<void> => {
    const token = await getToken();
    const headers: Record<string, string> = {};
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const res = await fetch(`${BASE}/generate/${genId}/pdf`, {
      method: 'POST',
      headers,
    });

    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try { const b = await res.json(); detail = b.detail ?? detail; } catch { /* ignore */ }
      throw new APIError(res.status, detail);
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  },

  downloadCoverLetterPdf: async (genId: string, filename = 'cover_letter.pdf'): Promise<void> => {
    const token = await getToken();
    const headers: Record<string, string> = {};
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const res = await fetch(`${BASE}/generate/${genId}/cover-letter-pdf`, {
      method: 'POST',
      headers,
    });

    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try { const b = await res.json(); detail = b.detail ?? detail; } catch { /* ignore */ }
      throw new APIError(res.status, detail);
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  },

  openHtmlPreview: async (genId: string): Promise<void> => {
    const token = await getToken();
    const headers: Record<string, string> = {};
    if (token) headers['Authorization'] = `Bearer ${token}`;
    const res = await fetch(`${BASE}/generate/${genId}/html-preview`, { headers });
    if (!res.ok) return;
    const html = await res.text();
    const blob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    window.open(url, '_blank');
  },
};
