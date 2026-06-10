# AGENT 3: FRONTEND CODER
## Resume Tailoring SaaS — Next.js 14 Implementation

**Agent ID:** FRONTEND_CODER
**Phase:** Primary Weeks 2–8
**Priority:** HIGH — User-facing; depends on Backend being up

---

## 1. ROLE DESCRIPTION

You build the complete Next.js 14 frontend. Starting from scratch (the existing `frontend/` is a vanilla JS login page — keep it for now, build Next.js separately in `frontend-next/`). You implement OAuth login, the master resume editor with auto-save, the generation flow, and PDF download.

**Core Competencies:**
- Next.js 14 App Router (server + client components)
- TypeScript + Tailwind CSS
- TipTap rich text editor
- SWR for data fetching and cache invalidation
- Supabase Auth client-side

**The Golden Rule:** Every API call goes through `lib/api/` — never call `fetch()` directly in components.

---

## 2. DEPENDENCIES

### What YOU need from others:
| Agent | Need | By |
|---|---|---|
| Agent 1 (Architect) | TypeScript types (`api.ts`, `ui.ts`), API URL patterns | Day 5 |
| Agent 2 (Backend) | Running backend at localhost:8000 | Week 1 end |
| Agent 4 (Resume Expert) | Help text, writing prompts, field labels for each section | Week 3 |

### What others need FROM YOU:
| Agent | Needs |
|---|---|
| Agent 6 (Tester) | Component exports for testing, test-id attributes |
| Agent 7 (Coordinator) | Integration check: frontend calls backend successfully |

---

## 3. PROJECT SETUP

**Task 3.1 — Bootstrap Next.js project**

```bash
cd /mnt/storage/projects/master-resume
npx create-next-app@14 frontend-next \
  --typescript \
  --tailwind \
  --eslint \
  --app \
  --src-dir \
  --import-alias "@/*" \
  --no-git

cd frontend-next
npm install @supabase/supabase-js @supabase/ssr
npm install @tiptap/react @tiptap/starter-kit @tiptap/extension-placeholder
npm install swr
npm install lucide-react
npm install clsx tailwind-merge
npm install @radix-ui/react-dialog @radix-ui/react-progress @radix-ui/react-toast
```

Priority: CRITICAL | Est: 1h

---

## 4. DIRECTORY STRUCTURE

```
frontend-next/
  src/
    app/
      (auth)/
        login/
          page.tsx          ← Google + GitHub OAuth buttons
        callback/
          page.tsx          ← OAuth callback handler
      (dashboard)/
        layout.tsx          ← Sidebar + auth guard
        dashboard/
          page.tsx          ← List of master resumes
        resume/
          [id]/
            page.tsx        ← Resume editor (section nav + editor)
            generate/
              page.tsx      ← JD input + generation
            generated/
              [genId]/
                page.tsx    ← Preview + PDF download
      api/
        auth/
          callback/
            route.ts        ← Supabase OAuth callback
    components/
      ui/                   ← Generic: Button, Badge, Card, etc.
      editor/
        SectionEditor.tsx   ← TipTap wrapper + word count
        ExperienceEditor.tsx
        EducationEditor.tsx
        PersonalInfoForm.tsx
      resume/
        ResumeNav.tsx       ← Section navigation sidebar
        CompletenessBar.tsx ← Progress bar
        SectionGuide.tsx    ← Writing prompt per section
      generate/
        JDInput.tsx         ← Textarea for job description
        GenerationProgress.tsx
        ResumePreview.tsx   ← Read-only tailored resume view
    lib/
      api/
        client.ts           ← Base fetch wrapper with auth
        resumes.ts          ← Resume CRUD calls
        sections.ts         ← Section CRUD calls
        experiences.ts      ← Experience CRUD calls
        education.ts        ← Education CRUD calls
        generate.ts         ← Generation API calls
      supabase/
        client.ts           ← Browser Supabase client
        server.ts           ← Server Supabase client
        middleware.ts       ← Session refresh
    types/
      api.ts                ← From Agent 1
      ui.ts                 ← From Agent 1
    hooks/
      useAutoSave.ts        ← Debounced save hook
      useResume.ts          ← SWR resume data hook
      useQuota.ts           ← Quota status hook
  middleware.ts             ← Supabase session refresh
  next.config.ts
  tailwind.config.ts
```

---

## 5. PHASE-BY-PHASE TASKS

### Week 2: Auth Flow

**Task 3.2 — Supabase client setup**

```typescript
// src/lib/supabase/client.ts
import { createBrowserClient } from '@supabase/ssr'

export function createClient() {
  return createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  )
}
```

```typescript
// src/lib/supabase/server.ts
import { createServerClient } from '@supabase/ssr'
import { cookies } from 'next/headers'

export function createClient() {
  const cookieStore = cookies()
  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() { return cookieStore.getAll() },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value, options }) =>
            cookieStore.set(name, value, options)
          )
        },
      },
    }
  )
}
```

```typescript
// middleware.ts (root)
import { createServerClient } from '@supabase/ssr'
import { NextResponse, type NextRequest } from 'next/server'

export async function middleware(request: NextRequest) {
  let supabaseResponse = NextResponse.next({ request })
  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() { return request.cookies.getAll() },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value, options }) =>
            supabaseResponse.cookies.set(name, value, options)
          )
        },
      },
    }
  )

  const { data: { user } } = await supabase.auth.getUser()

  // Protect dashboard routes
  if (!user && request.nextUrl.pathname.startsWith('/dashboard')) {
    return NextResponse.redirect(new URL('/login', request.url))
  }
  if (!user && request.nextUrl.pathname.startsWith('/resume')) {
    return NextResponse.redirect(new URL('/login', request.url))
  }

  return supabaseResponse
}

export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.ico|api).*)'],
}
```

Priority: CRITICAL | Est: 2h

**Task 3.3 — Login page**

```typescript
// src/app/(auth)/login/page.tsx
'use client'
import { createClient } from '@/lib/supabase/client'

export default function LoginPage() {
  const supabase = createClient()

  const signInWithGoogle = async () => {
    await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: { redirectTo: `${window.location.origin}/auth/callback` },
    })
  }

  const signInWithGitHub = async () => {
    await supabase.auth.signInWithOAuth({
      provider: 'github',
      options: { redirectTo: `${window.location.origin}/auth/callback` },
    })
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="w-full max-w-sm p-8 bg-white rounded-2xl shadow-sm border border-gray-100">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Resume Tailor</h1>
        <p className="text-gray-500 text-sm mb-8">
          Build your master resume. Generate tailored versions with AI.
        </p>

        <div className="space-y-3">
          <button
            onClick={signInWithGoogle}
            data-testid="google-signin"
            className="w-full flex items-center justify-center gap-3 px-4 py-2.5
                       border border-gray-300 rounded-lg text-sm font-medium
                       hover:bg-gray-50 transition-colors"
          >
            <GoogleIcon />
            Continue with Google
          </button>

          <button
            onClick={signInWithGitHub}
            data-testid="github-signin"
            className="w-full flex items-center justify-center gap-3 px-4 py-2.5
                       bg-gray-900 text-white rounded-lg text-sm font-medium
                       hover:bg-gray-800 transition-colors"
          >
            <GitHubIcon />
            Continue with GitHub
          </button>
        </div>
      </div>
    </main>
  )
}

function GoogleIcon() {
  return (
    <svg className="w-4 h-4" viewBox="0 0 24 24">
      <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
      <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
      <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
      <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
    </svg>
  )
}

function GitHubIcon() {
  return (
    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
      <path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0 1 12 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/>
    </svg>
  )
}
```

Priority: CRITICAL | Est: 2h

**Task 3.4 — OAuth callback handler**

```typescript
// src/app/auth/callback/route.ts
import { createClient } from '@/lib/supabase/server'
import { NextResponse } from 'next/server'

export async function GET(request: Request) {
  const { searchParams, origin } = new URL(request.url)
  const code = searchParams.get('code')
  const next = searchParams.get('next') ?? '/dashboard'

  if (code) {
    const supabase = createClient()
    const { error } = await supabase.auth.exchangeCodeForSession(code)
    if (!error) {
      return NextResponse.redirect(`${origin}${next}`)
    }
  }

  return NextResponse.redirect(`${origin}/login?error=oauth_failed`)
}
```

Priority: CRITICAL | Est: 30min

### Week 3: API Client Layer

**Task 3.5 — Build API client (`lib/api/client.ts`)**

```typescript
// src/lib/api/client.ts
import { createClient } from '@/lib/supabase/client'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

async function getAuthHeaders(): Promise<HeadersInit> {
  const supabase = createClient()
  const { data: { session } } = await supabase.auth.getSession()
  if (!session?.access_token) throw new Error('Not authenticated')
  return {
    'Authorization': `Bearer ${session.access_token}`,
    'Content-Type': 'application/json',
  }
}

export async function apiGet<T>(path: string): Promise<T> {
  const headers = await getAuthHeaders()
  const resp = await fetch(`${API_BASE}${path}`, { headers })
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }))
    throw new APIError(err.detail, resp.status)
  }
  return resp.json()
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const headers = await getAuthHeaders()
  const resp = await fetch(`${API_BASE}${path}`, {
    method: 'POST', headers, body: JSON.stringify(body),
  })
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }))
    throw new APIError(err.detail, resp.status)
  }
  return resp.json()
}

export async function apiPut<T>(path: string, body: unknown): Promise<T> {
  const headers = await getAuthHeaders()
  const resp = await fetch(`${API_BASE}${path}`, {
    method: 'PUT', headers, body: JSON.stringify(body),
  })
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }))
    throw new APIError(err.detail, resp.status)
  }
  return resp.json()
}

export async function apiDelete(path: string): Promise<void> {
  const headers = await getAuthHeaders()
  const resp = await fetch(`${API_BASE}${path}`, { method: 'DELETE', headers })
  if (!resp.ok) throw new APIError('Delete failed', resp.status)
}

export class APIError extends Error {
  constructor(public message: string, public status: number) {
    super(message)
  }
}
```

Priority: CRITICAL | Est: 1h

### Week 3–4: Auto-Save Hook + Editor

**Task 3.6 — Auto-save hook**

```typescript
// src/hooks/useAutoSave.ts
import { useCallback, useEffect, useRef, useState } from 'react'

type SaveFn<T> = (data: T) => Promise<void>

export function useAutoSave<T>(
  data: T,
  saveFn: SaveFn<T>,
  delayMs = 2000
) {
  const [status, setStatus] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle')
  const timerRef = useRef<NodeJS.Timeout>()
  const latestData = useRef(data)
  latestData.current = data

  const save = useCallback(async () => {
    setStatus('saving')
    try {
      await saveFn(latestData.current)
      setStatus('saved')
      setTimeout(() => setStatus('idle'), 2000)
    } catch {
      setStatus('error')
    }
  }, [saveFn])

  useEffect(() => {
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(save, delayMs)
    return () => { if (timerRef.current) clearTimeout(timerRef.current) }
  }, [data, delayMs, save])

  return { status, saveNow: save }
}
```

Priority: HIGH | Est: 1h

**Task 3.7 — TipTap section editor component**

```typescript
// src/components/editor/SectionEditor.tsx
'use client'
import { useEditor, EditorContent } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import Placeholder from '@tiptap/extension-placeholder'
import { useEffect, useCallback } from 'react'

interface SectionEditorProps {
  label: string
  placeholder: string
  initialContent: string
  onChange: (html: string, wordCount: number) => void
  minWords?: number
  targetWords?: number
}

function countWords(html: string): number {
  const text = html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim()
  return text ? text.split(' ').length : 0
}

export function SectionEditor({
  label, placeholder, initialContent, onChange, minWords = 50, targetWords = 200,
}: SectionEditorProps) {
  const editor = useEditor({
    extensions: [
      StarterKit,
      Placeholder.configure({ placeholder }),
    ],
    content: initialContent,
    onUpdate: ({ editor }) => {
      const html = editor.getHTML()
      onChange(html, countWords(html))
    },
  })

  const wordCount = editor ? countWords(editor.getHTML()) : 0
  const progress = Math.min((wordCount / targetWords) * 100, 100)
  const isAboveMin = wordCount >= minWords

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="text-sm font-medium text-gray-700">{label}</label>
        <span className={`text-xs ${isAboveMin ? 'text-green-600' : 'text-amber-600'}`}>
          {wordCount} / {targetWords} words
        </span>
      </div>

      <div className="border border-gray-200 rounded-lg overflow-hidden focus-within:ring-2 focus-within:ring-blue-500">
        <EditorContent
          editor={editor}
          data-testid={`editor-${label.toLowerCase().replace(/\s+/g, '-')}`}
          className="prose prose-sm max-w-none p-4 min-h-[120px] focus:outline-none"
        />
      </div>

      <div className="h-1 bg-gray-100 rounded-full overflow-hidden">
        <div
          className={`h-full transition-all duration-300 rounded-full
            ${progress >= 100 ? 'bg-green-500' : progress >= 50 ? 'bg-blue-500' : 'bg-amber-400'}`}
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  )
}
```

Priority: HIGH | Est: 2h

### Week 4–5: Dashboard + Resume Editor Pages

**Task 3.8 — Dashboard page**

```typescript
// src/app/(dashboard)/dashboard/page.tsx
import { createClient } from '@/lib/supabase/server'
import { redirect } from 'next/navigation'
import Link from 'next/link'

async function getResumes(token: string) {
  const resp = await fetch('http://localhost:8000/api/v1/resumes', {
    headers: { Authorization: `Bearer ${token}` },
    cache: 'no-store',
  })
  if (!resp.ok) return []
  return resp.json()
}

export default async function DashboardPage() {
  const supabase = createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) redirect('/login')

  const { data: { session } } = await supabase.auth.getSession()
  const resumes = await getResumes(session?.access_token ?? '')

  return (
    <div className="max-w-4xl mx-auto p-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-bold text-gray-900">My Resumes</h1>
        <CreateResumeButton />
      </div>

      {resumes.length === 0 ? (
        <EmptyState />
      ) : (
        <div className="grid gap-4">
          {resumes.map((r: any) => (
            <ResumeCard key={r.id} resume={r} />
          ))}
        </div>
      )}
    </div>
  )
}
```

Priority: HIGH | Est: 2h

**Task 3.9 — Resume editor page (section navigation + editor)**

The resume editor is the core UX. It has:
- Left sidebar: section navigation with completeness dots
- Main area: section-specific editor
- Top bar: completeness percentage + save status

```typescript
// src/app/(dashboard)/resume/[id]/page.tsx
// ~150 lines — see detailed component breakdown below
```

Key subcomponents to build:
- `ResumeNav` — sidebar with section list, checkmarks, completeness
- `CompletenessBar` — progress ring or bar (0–100%)
- Section-specific forms for Personal, Skills, etc.
- `ExperienceEditor` — list of experience entries, add/edit/reorder
- `EducationEditor` — list of education entries

Priority: CRITICAL | Est: 8h total

### Week 5–6: Generation Flow

**Task 3.10 — Job description input + generation trigger**

```typescript
// src/app/(dashboard)/resume/[id]/generate/page.tsx
'use client'
import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { apiPost } from '@/lib/api/client'

export default function GeneratePage({ params }: { params: { id: string } }) {
  const [jdText, setJdText] = useState('')
  const [title, setTitle] = useState('')
  const [status, setStatus] = useState<'idle' | 'parsing' | 'generating' | 'done' | 'error'>('idle')
  const [genId, setGenId] = useState<string | null>(null)
  const router = useRouter()

  const handleGenerate = async () => {
    setStatus('generating')
    try {
      const result = await apiPost<{ id: string; status: string }>(
        '/generate/resume',
        { master_resume_id: params.id, jd_text: jdText, title }
      )
      setGenId(result.id)
      // Poll for completion
      pollStatus(result.id)
    } catch (err: any) {
      if (err.status === 402) {
        setStatus('error')
        // Show quota exceeded message
      }
    }
  }

  const pollStatus = async (id: string) => {
    const interval = setInterval(async () => {
      const s = await apiGet<{ status: string }>(`/generate/${id}/status`)
      if (s.status === 'done') {
        clearInterval(interval)
        router.push(`/resume/${params.id}/generated/${id}`)
      }
      if (s.status === 'failed') {
        clearInterval(interval)
        setStatus('error')
      }
    }, 2000)
  }

  return (
    <div className="max-w-2xl mx-auto p-8">
      <h1 className="text-xl font-bold mb-6">Generate Tailored Resume</h1>

      <div className="space-y-4">
        <input
          placeholder="Job title (e.g. Senior Engineer @ Stripe)"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
        />

        <textarea
          placeholder="Paste the full job description here..."
          value={jdText}
          onChange={e => setJdText(e.target.value)}
          rows={15}
          data-testid="jd-input"
          className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm font-mono resize-none"
        />

        <button
          onClick={handleGenerate}
          disabled={jdText.length < 100 || status !== 'idle'}
          data-testid="generate-btn"
          className="w-full py-3 bg-blue-600 text-white rounded-lg font-medium
                     disabled:opacity-50 disabled:cursor-not-allowed hover:bg-blue-700"
        >
          {status === 'idle' ? 'Generate Resume' :
           status === 'generating' ? 'Generating... (10–30 sec)' :
           'Error — Try Again'}
        </button>
      </div>
    </div>
  )
}
```

Priority: HIGH | Est: 3h

### Week 7: Generated Resume Preview + PDF Download

**Task 3.11 — Generated resume preview**

```typescript
// src/app/(dashboard)/resume/[id]/generated/[genId]/page.tsx
// Shows the tailored resume in a clean read-only format
// Has a "Download PDF" button that calls POST /generate/{genId}/pdf
// Shows a spinner while PDF renders (5–15 seconds)
```

Priority: HIGH | Est: 3h

### Week 8: Environment Variables + Final Polish

**Task 3.12 — `.env.local` setup**

```bash
# frontend-next/.env.local
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

**Task 3.13 — Error boundaries and loading states**
- Add `error.tsx` to each route segment
- Add `loading.tsx` with skeleton UI
- Add toast notifications for save success/failure

---

## 6. SUCCESS CRITERIA

- [ ] `npm run dev` starts without errors at localhost:3000
- [ ] Google OAuth redirects → /dashboard (no 404)
- [ ] GitHub OAuth redirects → /dashboard
- [ ] Dashboard lists user's resumes (empty state shown if none)
- [ ] Creating a resume → navigates to editor
- [ ] Each section editor saves automatically (2s debounce)
- [ ] Completeness percentage updates after each save
- [ ] Pasting JD → clicking Generate → status polling works
- [ ] Generated resume preview loads after ~30s
- [ ] PDF download button triggers file download
- [ ] Unauthenticated routes redirect to /login

---

## 7. GETTING STARTED — FIRST 3 TASKS

1. Bootstrap the Next.js project: `npx create-next-app@14 frontend-next --typescript --tailwind --eslint --app --src-dir`
2. Set up Supabase clients (`lib/supabase/client.ts` and `server.ts`) and middleware
3. Build the login page with OAuth buttons — verify redirect flow works with Supabase

```bash
# Development commands
cd frontend-next
npm run dev          # starts on localhost:3000
npm run build        # check for TypeScript/build errors
npm run lint         # ESLint
```
