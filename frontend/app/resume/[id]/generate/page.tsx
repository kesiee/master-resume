'use client';

import Link from 'next/link';
import { useResume } from '../../../../lib/hooks/useResume';
import { useGeneration } from '../../../../lib/hooks/useGeneration';
import GenerateForm from '../../../../components/generation/GenerateForm';
import GenerationStatus from '../../../../components/generation/GenerationStatus';

interface PageProps {
  params: { id: string };
}

export default function GeneratePage({ params }: PageProps) {
  const { id } = params;
  const { data: resume, isLoading: resumeLoading } = useResume(id);
  const { status, generationId, errorMessage, startGeneration, reset } = useGeneration();

  if (resumeLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <svg className="h-8 w-8 animate-spin text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      </div>
    );
  }

  const title = resume?.title ?? 'Untitled Resume';

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-3xl px-4 py-8">
        <div className="mb-8">
          <Link
            href={`/resume/${id}`}
            className="inline-flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900"
          >
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
            </svg>
            Resume Editor
          </Link>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">
            {title} &mdash; Generate
          </h1>
        </div>

        {status === 'idle' ? (
          <GenerateForm
            masterId={id}
            onSubmit={(jdText) => startGeneration(id, jdText)}
            isLoading={false}
          />
        ) : (
          <GenerationStatus
            status={status}
            generationId={generationId}
            errorMessage={errorMessage}
            onReset={reset}
            masterId={id}
          />
        )}
      </div>
    </div>
  );
}
