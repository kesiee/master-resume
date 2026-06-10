'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import type { GenerationUIStatus } from '../../src/types/ui';

interface GenerationStatusProps {
  status: GenerationUIStatus;
  generationId: string | null;
  errorMessage: string | null;
  onReset: () => void;
  masterId: string;
}

const STEPS = [
  { label: 'Parsing Job Description',   phase: 'early' },
  { label: 'Generating Resume Bullets', phase: 'gen' },
  { label: 'Generating Cover Letter',   phase: 'gen' },
  { label: 'Generating Outreach Email', phase: 'gen' },
  { label: 'Building Resume',           phase: 'late' },
  { label: 'Done!',                     phase: 'done' },
] as const;

/** Map overall status + genSubStep (0-2) to the active step index (0-5). */
function activeStepIndex(status: GenerationUIStatus, genSubStep: number): number {
  if (status === 'parsing_jd') return 0;
  if (status === 'generating') return 1 + genSubStep; // 1, 2, or 3
  if (status === 'polling')    return 4;
  if (status === 'done')       return 5;
  return -1;
}

function getStepState(
  idx: number,
  status: GenerationUIStatus,
  genSubStep: number,
): 'done' | 'active' | 'pending' {
  const active = activeStepIndex(status, genSubStep);
  if (active < 0) return 'pending';
  if (idx < active) return 'done';
  if (idx === active) return status === 'done' ? 'done' : 'active';
  return 'pending';
}

function StepIcon({ state }: { state: 'done' | 'active' | 'pending' }) {
  if (state === 'done') {
    return (
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-green-500">
        <svg className="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      </div>
    );
  }
  if (state === 'active') {
    return (
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-blue-500 bg-blue-50">
        <svg className="h-4 w-4 animate-spin text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      </div>
    );
  }
  return (
    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-gray-300 bg-gray-50">
      <div className="h-2 w-2 rounded-full bg-gray-300" />
    </div>
  );
}

export default function GenerationStatus({
  status,
  generationId,
  errorMessage,
  onReset,
  masterId,
}: GenerationStatusProps) {
  const router = useRouter();
  const [genSubStep, setGenSubStep] = useState(0); // cycles 0→1→2 during 'generating'

  // Animate through sub-steps during generating phase
  useEffect(() => {
    if (status !== 'generating') return;
    if (genSubStep >= 2) return;
    const t = setTimeout(() => setGenSubStep((s) => s + 1), 2500);
    return () => clearTimeout(t);
  }, [status, genSubStep]);

  // Auto-redirect to view/edit page 1.5s after done
  useEffect(() => {
    if (status !== 'done' || !generationId) return;
    const t = setTimeout(() => {
      router.push(`/resume/${masterId}/view/${generationId}`);
    }, 1500);
    return () => clearTimeout(t);
  }, [status, generationId, masterId, router]);

  if (status === 'error') {
    return (
      <div className="max-w-lg mx-auto text-center">
        <div className="rounded-lg border border-red-200 bg-red-50 p-6">
          <h3 className="text-lg font-semibold text-red-800">Generation Failed</h3>
          <p className="mt-2 text-sm text-red-700">{errorMessage ?? 'An unknown error occurred.'}</p>
        </div>
        <div className="mt-6">
          <button
            onClick={onReset}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  if (status === 'quota_exceeded') {
    return (
      <div className="max-w-lg mx-auto text-center">
        <div className="rounded-lg border border-orange-200 bg-orange-50 p-6">
          <h3 className="text-lg font-semibold text-orange-800">Plan Limit Reached</h3>
          <p className="mt-2 text-sm text-orange-700">
            You&apos;ve reached your free plan limit. Upgrade to Pro for unlimited generations.
          </p>
        </div>
        <div className="mt-6">
          <Link href={`/resume/${masterId}`}>
            <button className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
              Back to Editor
            </button>
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto">
      <div className="space-y-4">
        {STEPS.map((step, i) => {
          const state = getStepState(i, status, genSubStep);
          return (
            <div key={step.label} className="flex items-center gap-4">
              <StepIcon state={state} />
              <span
                className={`text-sm font-medium ${
                  state === 'done'
                    ? 'text-green-700'
                    : state === 'active'
                      ? 'text-blue-700'
                      : 'text-gray-400'
                }`}
              >
                {step.label}
              </span>
            </div>
          );
        })}
      </div>

      {status === 'done' && (
        <div className="mt-8 text-center">
          <div className="rounded-lg border border-green-200 bg-green-50 p-6">
            <h3 className="text-xl font-bold text-green-800">Resume Ready</h3>
            <p className="mt-1 text-sm text-green-700">
              Opening editor…
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
