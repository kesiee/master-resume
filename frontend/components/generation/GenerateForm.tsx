'use client';

import { useState } from 'react';
import Button from '../ui/Button';

interface GenerateFormProps {
  masterId: string;
  onSubmit: (jdText: string) => void;
  isLoading: boolean;
}

const MIN_CHARS = 50;

export default function GenerateForm({ masterId, onSubmit, isLoading }: GenerateFormProps) {
  const [jdText, setJdText] = useState('');
  const charCount = jdText.length;
  const isValid = charCount >= MIN_CHARS;

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (isValid && !isLoading) {
      onSubmit(jdText);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-900">Generate Tailored Resume</h2>
      <p className="mt-2 text-gray-600">
        Paste a job description and we&apos;ll tailor your master resume to it.
      </p>

      <div className="mt-6">
        <textarea
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          placeholder="Paste the full job description here..."
          rows={12}
          className="input-base w-full"
          disabled={isLoading}
        />
        <p className={`mt-1 text-sm ${isValid ? 'text-green-600' : 'text-gray-500'}`}>
          {charCount} characters (min {MIN_CHARS})
        </p>
      </div>

      <div className="mt-6">
        <Button
          type="submit"
          disabled={!isValid || isLoading}
          loading={isLoading}
          size="lg"
          className="w-full"
        >
          Generate Resume
        </Button>
      </div>
    </form>
  );
}
