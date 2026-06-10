import { Suspense } from 'react';
import LoginForm from '../../components/auth/LoginForm';

export const metadata = {
  title: 'Sign In - Master Resume',
};

export default function LoginPage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-blue-50 to-white px-4">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold text-gray-900">Master Resume</h1>
        <p className="mt-2 text-gray-600">
          Build once. Tailor for every job.
        </p>
      </div>
      <Suspense fallback={<div className="w-full max-w-sm rounded-xl bg-white p-8 shadow-lg" />}>
        <LoginForm />
      </Suspense>
    </main>
  );
}
