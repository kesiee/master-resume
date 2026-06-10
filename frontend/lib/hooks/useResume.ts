'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { resumesApi, sectionsApi, experiencesApi, educationApi } from '../api';
import type { ResumeCreate, ResumeUpdate, SectionCreate, SectionUpdate, ExperienceCreate, ExperienceUpdate, EducationCreate, EducationUpdate } from '../../src/types/api';

// ── Resume CRUD ───────────────────────────────────────────────

export function useResumes() {
  return useQuery({
    queryKey: ['resumes'],
    queryFn: resumesApi.list,
  });
}

export function useResume(id: string) {
  return useQuery({
    queryKey: ['resume', id],
    queryFn: () => resumesApi.get(id),
    enabled: !!id,
  });
}

export function useCreateResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ResumeCreate) => resumesApi.create(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['resumes'] }),
  });
}

export function useUpdateResume(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ResumeUpdate) => resumesApi.update(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['resumes'] });
      qc.invalidateQueries({ queryKey: ['resume', id] });
    },
  });
}

export function useDeleteResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => resumesApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['resumes'] }),
  });
}

// ── Sections ──────────────────────────────────────────────────

export function useSections(resumeId: string) {
  return useQuery({
    queryKey: ['sections', resumeId],
    queryFn: () => sectionsApi.list(resumeId),
    enabled: !!resumeId,
  });
}

export function useUpsertSection(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: SectionCreate) => sectionsApi.upsert(resumeId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['sections', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

export function useUpdateSection(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ sectionType, data }: { sectionType: string; data: SectionUpdate }) =>
      sectionsApi.update(resumeId, sectionType, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['sections', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

// ── Experiences ───────────────────────────────────────────────

export function useExperiences(resumeId: string) {
  return useQuery({
    queryKey: ['experiences', resumeId],
    queryFn: () => experiencesApi.list(resumeId),
    enabled: !!resumeId,
  });
}

export function useCreateExperience(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ExperienceCreate) => experiencesApi.create(resumeId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['experiences', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

export function useUpdateExperience(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ExperienceUpdate }) =>
      experiencesApi.update(resumeId, id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['experiences', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

export function useDeleteExperience(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => experiencesApi.delete(resumeId, id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['experiences', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

// ── Education ─────────────────────────────────────────────────

export function useEducations(resumeId: string) {
  return useQuery({
    queryKey: ['education', resumeId],
    queryFn: () => educationApi.list(resumeId),
    enabled: !!resumeId,
  });
}

export function useCreateEducation(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: EducationCreate) => educationApi.create(resumeId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['education', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

export function useUpdateEducation(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: EducationUpdate }) =>
      educationApi.update(resumeId, id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['education', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}

export function useDeleteEducation(resumeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => educationApi.delete(resumeId, id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['education', resumeId] });
      qc.invalidateQueries({ queryKey: ['resume', resumeId] });
    },
  });
}
