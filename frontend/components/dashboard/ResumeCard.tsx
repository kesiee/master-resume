'use client';

import type { MasterResume } from '../../src/types/api';
import Button from '../ui/Button';

interface ResumeCardProps {
  resume: MasterResume;
  onEdit: () => void;
  onDelete: () => void;
}

export default function ResumeCard({ resume, onEdit, onDelete }: ResumeCardProps) {
  const pct = Math.round(resume.completeness * 100);
  const created = new Date(resume.created_at).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md">
      <h3 className="mb-3 truncate text-base font-semibold text-gray-900">
        {resume.title || 'Untitled Resume'}
      </h3>

      {/* Progress bar */}
      <div className="mb-1">
        <div className="h-2 w-full overflow-hidden rounded-full bg-gray-100">
          <div
            className="h-full rounded-full bg-blue-600 transition-all"
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>
      <p className="mb-4 text-xs text-gray-500">Completeness: {pct}%</p>

      <p className="mb-4 text-xs text-gray-400">Created {created}</p>

      <div className="flex items-center gap-2">
        <Button size="sm" onClick={onEdit}>
          Edit
        </Button>
        <button
          onClick={onDelete}
          className="rounded-md p-1.5 text-gray-400 transition-colors hover:bg-red-50 hover:text-red-600"
          aria-label="Delete resume"
        >
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
            />
          </svg>
        </button>
      </div>
    </div>
  );
}
