'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import type { SaveStatus } from '../../src/types/ui';

interface UseAutoSaveOptions {
  delay?: number;
}

interface UseAutoSaveReturn {
  status: SaveStatus;
  trigger: (saveFn: () => Promise<void>) => void;
  /** Cancel pending debounce and save immediately. Pass saveFn to override. */
  flush: (saveFn?: () => Promise<void>) => Promise<void>;
}

export function useAutoSave(options: UseAutoSaveOptions = {}): UseAutoSaveReturn {
  const { delay = 5000 } = options;
  const [status, setStatus] = useState<SaveStatus>('idle');
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const saveFnRef = useRef<(() => Promise<void>) | null>(null);

  const trigger = useCallback(
    (saveFn: () => Promise<void>) => {
      saveFnRef.current = saveFn;

      if (timerRef.current) {
        clearTimeout(timerRef.current);
      }

      // Don't setStatus here — that would re-render on every keystroke.
      // Only update status when the debounce actually fires.
      timerRef.current = setTimeout(async () => {
        if (!saveFnRef.current) return;
        setStatus('saving');
        try {
          await saveFnRef.current();
          setStatus('saved');
          setTimeout(() => setStatus('idle'), 2000);
        } catch {
          setStatus('error');
        }
      }, delay);
    },
    [delay]
  );

  const flush = useCallback(async (saveFn?: () => Promise<void>) => {
    if (timerRef.current) {
      clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    const fn = saveFn ?? saveFnRef.current;
    if (!fn) return;
    setStatus('saving');
    try {
      await fn();
      setStatus('saved');
      setTimeout(() => setStatus('idle'), 2000);
    } catch {
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, []);

  return { status, trigger, flush };
}
