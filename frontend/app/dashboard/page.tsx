'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '../../lib/hooks/useAuth';
import { useResumes, useCreateResume, useDeleteResume } from '../../lib/hooks/useResume';
import ResumeCard from '../../components/dashboard/ResumeCard';
import CreateResumeModal from '../../components/dashboard/CreateResumeModal';
import Button from '../../components/ui/Button';

export default function DashboardPage() {
  const router = useRouter();
  const { user, signOut } = useAuthStore();
  const { data: resumes, isLoading, isError, refetch } = useResumes();
  const createResume = useCreateResume();
  const deleteResume = useDeleteResume();
  const [modalOpen, setModalOpen] = useState(false);

  const handleSignOut = async () => {
    await signOut();
    router.push('/login');
  };

  const handleCreate = async (title: string) => {
    const created = await createResume.mutateAsync({ title: title || undefined });
    router.push(`/resume/${created.id}`);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Nav */}
      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <span className="text-lg font-bold text-gray-900">Master Resume</span>
          <div className="flex items-center gap-4">
            <span className="hidden text-sm text-gray-500 sm:inline">{user?.email}</span>
            <Button variant="ghost" size="sm" onClick={handleSignOut}>
              Sign Out
            </Button>
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        {/* Header row */}
        <div className="mb-6 flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900">My Resumes</h1>
          <Button onClick={() => setModalOpen(true)}>New Resume</Button>
        </div>

        {/* Loading */}
        {isLoading && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-44 animate-pulse rounded-xl bg-gray-200" />
            ))}
          </div>
        )}

        {/* Error */}
        {isError && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-8 text-center">
            <p className="mb-4 text-sm text-red-600">Failed to load resumes.</p>
            <Button variant="secondary" size="sm" onClick={() => refetch()}>
              Retry
            </Button>
          </div>
        )}

        {/* Empty */}
        {!isLoading && !isError && resumes && resumes.length === 0 && (
          <div className="rounded-xl border-2 border-dashed border-gray-300 p-12 text-center">
            <p className="mb-4 text-gray-500">No resumes yet. Create your first one!</p>
            <Button onClick={() => setModalOpen(true)}>Create Resume</Button>
          </div>
        )}

        {/* Grid */}
        {!isLoading && !isError && resumes && resumes.length > 0 && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {resumes.map((resume) => (
              <ResumeCard
                key={resume.id}
                resume={resume}
                onEdit={() => router.push(`/resume/${resume.id}`)}
                onDelete={() => deleteResume.mutate(resume.id)}
              />
            ))}
          </div>
        )}
      </main>

      <CreateResumeModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreate={handleCreate}
      />
    </div>
  );
}
