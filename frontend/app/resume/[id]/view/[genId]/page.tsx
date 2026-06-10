'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { generationApi, type GeneratedResumeDetail } from '../../../../../lib/api';
import GeneratedResumeView from '../../../../../components/generated/GeneratedResumeView';

interface PageProps {
  params: { id: string; genId: string };
}

export default function ViewGeneratedResumePage({ params }: PageProps) {
  const { id: masterId, genId } = params;
  const [generation, setGeneration] = useState<GeneratedResumeDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    generationApi.getGeneration(genId)
      .then(setGeneration)
      .catch((err) => setError(err.message ?? 'Failed to load'))
      .finally(() => setLoading(false));
  }, [genId]);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <svg className="h-8 w-8 animate-spin text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      </div>
    );
  }

  if (error || !generation) {
    return (
      <div className="flex h-screen flex-col items-center justify-center gap-4">
        <p className="text-red-600">{error ?? 'Generation not found'}</p>
        <Link href={`/resume/${masterId}`} className="text-sm text-blue-600 hover:underline">
          Back to Editor
        </Link>
      </div>
    );
  }

  return (
    <GeneratedResumeView
      genId={genId}
      masterId={masterId}
      title={generation.title ?? 'Generated Resume'}
      generatedContent={generation.generated_content}
      jdText={generation.jd_text}
      jdAnalysis={generation.jd_analysis}
    />
  );
}
