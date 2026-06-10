'use client';

import { useState, useRef, useCallback } from 'react';
import { generationApi } from '../api';
import type { GenerationUIStatus } from '../../src/types/ui';

interface UseGenerationReturn {
  status: GenerationUIStatus;
  generationId: string | null;
  errorMessage: string | null;
  startGeneration: (masterId: string, jdText: string) => Promise<void>;
  reset: () => void;
}

export function useGeneration(): UseGenerationReturn {
  const [status, setStatus] = useState<GenerationUIStatus>('idle');
  const [generationId, setGenerationId] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const startGeneration = useCallback(
    async (masterId: string, jdText: string) => {
      setStatus('parsing_jd');
      setErrorMessage(null);
      setGenerationId(null);
      stopPolling();

      try {
        const { id } = await generationApi.generate({
          master_resume_id: masterId,
          jd_text: jdText,
        });

        setGenerationId(id);
        setStatus('polling');

        // Poll every 2 seconds
        pollRef.current = setInterval(async () => {
          try {
            const { status: genStatus, error } = await generationApi.status(id);

            if (genStatus === 'done') {
              stopPolling();
              setStatus('done');
            } else if (genStatus === 'failed') {
              stopPolling();
              setStatus('error');
              setErrorMessage(error ?? 'Generation failed');
            }
            // otherwise keep polling (pending/generating)
          } catch (err) {
            stopPolling();
            setStatus('error');
            setErrorMessage(err instanceof Error ? err.message : 'Polling error');
          }
        }, 2000);
      } catch (err: unknown) {
        const detail = err instanceof Error ? err.message : 'Unknown error';
        if (detail.toLowerCase().includes('quota') || detail.toLowerCase().includes('limit')) {
          setStatus('quota_exceeded');
        } else {
          setStatus('error');
          setErrorMessage(detail);
        }
      }
    },
    [stopPolling]
  );

  const reset = useCallback(() => {
    stopPolling();
    setStatus('idle');
    setGenerationId(null);
    setErrorMessage(null);
  }, [stopPolling]);

  return { status, generationId, errorMessage, startGeneration, reset };
}
