'use client';

import { type TextareaHTMLAttributes, forwardRef, useId } from 'react';

interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  hint?: string;
  wordCount?: number;
  targetWords?: number;
}

const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  (
    {
      label,
      error,
      hint,
      wordCount,
      targetWords,
      rows = 6,
      id: externalId,
      className = '',
      ...props
    },
    ref,
  ) => {
    const generatedId = useId();
    const id = externalId ?? generatedId;
    const errorId = error ? `${id}-error` : undefined;
    const hintId = hint && !error ? `${id}-hint` : undefined;
    const describedBy = [errorId, hintId].filter(Boolean).join(' ') || undefined;

    const showWordCount = wordCount !== undefined && targetWords !== undefined;
    const atTarget = showWordCount && wordCount! >= targetWords!;

    return (
      <div>
        {label && (
          <label htmlFor={id} className="label-base">
            {label}
          </label>
        )}
        <textarea
          ref={ref}
          id={id}
          rows={rows}
          aria-describedby={describedBy}
          aria-invalid={error ? true : undefined}
          className={`input-base ${error ? 'border-red-500 focus:ring-red-500' : ''} ${className}`.trim()}
          {...props}
        />
        <div className="mt-1 flex items-center justify-between">
          <div>
            {error && (
              <p id={errorId} className="text-sm text-red-600">
                {error}
              </p>
            )}
            {hint && !error && (
              <p id={hintId} className="text-sm text-gray-500">
                {hint}
              </p>
            )}
          </div>
          {showWordCount && (
            <p className={`text-sm ${atTarget ? 'text-green-600' : 'text-gray-500'}`}>
              {wordCount} / {targetWords} words
            </p>
          )}
        </div>
      </div>
    );
  },
);

Textarea.displayName = 'Textarea';

export default Textarea;
