'use client';

import ResumeEditor from '../../../components/editor/ResumeEditor';

interface PageProps {
  params: { id: string };
}

export default function ResumeEditorPage({ params }: PageProps) {
  const { id } = params;

  return (
    <div className="h-screen overflow-hidden">
      <ResumeEditor resumeId={id} />
    </div>
  );
}
