'use client';

import { useState, useEffect, useCallback } from 'react';
import type { ResumeSection, SectionType } from '../../../src/types/api';
import type { SectionEditorConfig } from '../../../src/types/ui';
import { useUpsertSection, useUpdateSection } from '../../../lib/hooks/useResume';
import { useAutoSave } from '../../../lib/hooks/useAutoSave';
import Textarea from '../../ui/Textarea';
import { SaveButton } from '../AutoSaveIndicator';

interface SimpleSectionProps {
  resumeId: string;
  sectionType: SectionType;
  section: ResumeSection | undefined;
  config: SectionEditorConfig;
}

function countWords(text: string): number {
  return text.split(/\s+/).filter(Boolean).length;
}

export default function SimpleSection({ resumeId, sectionType, section, config }: SimpleSectionProps) {
  const [text, setText] = useState('');

  const upsert = useUpsertSection(resumeId);
  const update = useUpdateSection(resumeId);
  const { status, trigger, flush } = useAutoSave();

  useEffect(() => {
    if (section?.content) {
      const c = section.content as Record<string, unknown>;
      setText(typeof c.text === 'string' ? c.text : '');
    }
  }, [section]);

  const save = useCallback(
    async (value: string) => {
      const content: Record<string, unknown> = { text: value };
      if (section) {
        await update.mutateAsync({ sectionType, data: { content } });
      } else {
        await upsert.mutateAsync({ section_type: sectionType, content });
      }
    },
    [section, sectionType, update, upsert],
  );

  const handleChange = (value: string) => {
    setText(value);
    trigger(() => save(value));
  };

  const wordCount = countWords(text);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">{config.label}</h2>
          {config.helpText && (
            <p className="mt-1 text-sm text-gray-500">{config.helpText}</p>
          )}
        </div>
        <SaveButton status={status} onSave={() => flush(() => save(text))} />
      </div>

      <Textarea
        placeholder={config.placeholder}
        rows={8}
        value={text}
        onChange={(e) => handleChange(e.target.value)}
        wordCount={wordCount}
        targetWords={config.targetWords}
      />
    </div>
  );
}
