'use client';

import type { SaveStatus } from '../../src/types/ui';

interface AutoSaveIndicatorProps {
  status: SaveStatus;
}

interface SaveButtonProps {
  status: SaveStatus;
  onSave: () => void;
}

export function SaveButton({ status, onSave }: SaveButtonProps) {
  return (
    <div className="flex items-center gap-2">
      <AutoSaveIndicator status={status} />
      <button
        onClick={onSave}
        disabled={status === 'saving'}
        className="rounded-md border border-gray-300 bg-white px-3 py-1 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Save
      </button>
    </div>
  );
}

export default function AutoSaveIndicator({ status }: AutoSaveIndicatorProps) {
  if (status === 'idle') {
    return <span />;
  }

  return (
    <span className="inline-flex items-center gap-1.5 text-sm transition-opacity duration-300">
      {status === 'saving' && (
        <>
          <svg className="h-4 w-4 animate-spin text-gray-400" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          <span className="text-gray-500">Saving...</span>
        </>
      )}
      {status === 'saved' && (
        <>
          <svg className="h-4 w-4 text-green-500" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
          </svg>
          <span className="text-green-600">Saved</span>
        </>
      )}
      {status === 'error' && (
        <>
          <svg className="h-4 w-4 text-red-500" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
          <span className="text-red-600">Save failed</span>
        </>
      )}
    </span>
  );
}
