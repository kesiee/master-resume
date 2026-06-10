'use client';

import { useEffect } from 'react';
import { create } from 'zustand';
import type { Toast as ToastT, ToastType } from '../../src/types/ui';

// ── Store ────────────────────────────────────────────────────

interface ToastStore {
  toasts: ToastT[];
  addToast: (toast: Omit<ToastT, 'id'>) => void;
  removeToast: (id: string) => void;
}

export const useToastStore = create<ToastStore>((set) => ({
  toasts: [],
  addToast: (toast) =>
    set((state) => ({
      toasts: [
        ...state.toasts,
        { ...toast, id: `toast-${Date.now()}-${Math.random().toString(36).slice(2, 8)}` },
      ],
    })),
  removeToast: (id) =>
    set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) })),
}));

/** Convenience helper — call from anywhere: toast('Saved!', 'success') */
export function toast(message: string, type: ToastType = 'info', duration?: number) {
  useToastStore.getState().addToast({ message, type, duration });
}

// ── Icons ────────────────────────────────────────────────────

const icons: Record<ToastType, string> = {
  success: 'M5 13l4 4L19 7',
  error: 'M6 18L18 6M6 6l12 12',
  info: 'M13 16h-1v-4h-1m1-4h.01',
  warning: 'M12 9v2m0 4h.01',
};

const colorClasses: Record<ToastType, string> = {
  success: 'bg-green-50 text-green-800 border-green-200',
  error: 'bg-red-50 text-red-800 border-red-200',
  info: 'bg-blue-50 text-blue-800 border-blue-200',
  warning: 'bg-yellow-50 text-yellow-800 border-yellow-200',
};

const iconColors: Record<ToastType, string> = {
  success: 'text-green-500',
  error: 'text-red-500',
  info: 'text-blue-500',
  warning: 'text-yellow-500',
};

// ── Single Toast Item ────────────────────────────────────────

function ToastItem({ toast: t }: { toast: ToastT }) {
  const removeToast = useToastStore((s) => s.removeToast);

  useEffect(() => {
    const timer = setTimeout(() => removeToast(t.id), t.duration ?? 3000);
    return () => clearTimeout(timer);
  }, [t.id, t.duration, removeToast]);

  return (
    <div
      className={`flex items-center gap-3 rounded-lg border px-4 py-3 shadow-lg animate-slide-in ${colorClasses[t.type]}`}
    >
      <svg
        className={`h-5 w-5 shrink-0 ${iconColors[t.type]}`}
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        strokeWidth={2}
      >
        <path strokeLinecap="round" strokeLinejoin="round" d={icons[t.type]} />
      </svg>
      <p className="text-sm font-medium flex-1">{t.message}</p>
      <button
        onClick={() => removeToast(t.id)}
        className="shrink-0 rounded p-1 hover:bg-black/5 transition-colors"
      >
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
  );
}

// ── Toast Container ──────────────────────────────────────────

export default function ToastContainer() {
  const toasts = useToastStore((s) => s.toasts);

  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 w-80">
      {toasts.map((t) => (
        <ToastItem key={t.id} toast={t} />
      ))}
    </div>
  );
}
