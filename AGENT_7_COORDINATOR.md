# AGENT 7: COORDINATOR
## Resume Tailoring SaaS — Project Management & Integration Authority

**Agent ID:** COORDINATOR
**Phase:** Active all 8 weeks
**Priority:** CRITICAL — Keeps all 7 agents unblocked and aligned

---

## 1. ROLE DESCRIPTION

You are the project manager, integration verifier, and blocker resolver. You don't write features — you ensure the other 6 agents can work without getting stuck, that integration points are verified at each milestone, and that the final product assembles correctly.

**Core Competencies:**
- Dependency management between agents
- Integration testing at checkpoint boundaries
- Status tracking and blocker resolution
- Final assembly and smoke testing

**The Golden Rule:** If two agents are working on the same interface without talking to each other, that's your problem to fix before it becomes a bug.

---

## 2. MASTER DEPENDENCY MAP

```
ARCHITECT (Agent 1)
    │
    ├──→ BACKEND CODER (Agent 2): DB schema, API contracts
    ├──→ FRONTEND CODER (Agent 3): TypeScript types, endpoint URLs
    ├──→ TESTER (Agent 6): OpenAPI spec for test generation
    └──→ LLM INTEGRATOR (Agent 5): LLM I/O contracts

RESUME EXPERT (Agent 4)
    ├──→ ARCHITECT: JSONB field definitions
    ├──→ FRONTEND CODER: Help text, placeholder text, field labels
    └──→ LLM INTEGRATOR: Section context for prompt engineering

BACKEND CODER (Agent 2)
    ├──→ FRONTEND CODER: Working API at localhost:8000
    └──→ LLM INTEGRATOR: LLM service integration points (llm.py stubs)

LLM INTEGRATOR (Agent 5)
    └──→ BACKEND CODER: Completed LLMService + latex_template.py

TESTER (Agent 6)
    ├──→ BACKEND CODER: Bug reports
    └──→ FRONTEND CODER: Bug reports
```

---

## 3. INTEGRATION CHECKPOINTS

### Checkpoint 1: End of Week 2 — Auth Flow Works

**What to verify:**
1. Backend is running: `curl http://localhost:8000/health` → `{"status":"ok"}`
2. Alembic migrations ran: `cd backend && alembic current` shows `head`
3. Frontend builds: `cd frontend-next && npm run build` — no TypeScript errors
4. OAuth login works: navigate to localhost:3000/login, click Google → Supabase redirects back
5. Authenticated API call works: get JWT from Supabase, call `GET /api/v1/auth/me`, get user object back

**Verification command:**
```bash
# Backend health
curl http://localhost:8000/health

# Auth check (replace TOKEN with real Supabase JWT)
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/auth/me
```

**Fail criteria → blockers:**
- Backend 500s on startup → Agent 2 blocker
- Frontend build fails → Agent 3 blocker
- OAuth redirect fails → investigate Supabase project config

---

### Checkpoint 2: End of Week 4 — Resume CRUD Works End-to-End

**What to verify:**
1. Create master resume via frontend form → appears in dashboard list
2. Add a section (personal info) → auto-saves → completeness bar updates
3. Add an experience entry → appears in experience list
4. Delete experience → removed from list
5. API returns correct completeness calculation

**Verification script:**
```bash
# Create resume via API (simulates frontend)
TOKEN="your-supabase-jwt"
BASE="http://localhost:8000/api/v1"

# Create
RESUME=$(curl -s -X POST "$BASE/resumes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Integration Test Resume"}')
RESUME_ID=$(echo $RESUME | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Created resume: $RESUME_ID"

# Add personal section
curl -s -X PUT "$BASE/resumes/$RESUME_ID/sections/personal" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content":{"name":"Test User","email":"test@example.com"}}'

# Add experience
curl -s -X POST "$BASE/resumes/$RESUME_ID/experiences" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "company":"Acme",
    "role":"Engineer",
    "start_date":"2020-01-01",
    "is_current":true,
    "content":{"technical":"Python, PostgreSQL","impact":"Reduced latency by 40%"}
  }'

# Check completeness
curl -s "$BASE/resumes/$RESUME_ID" \
  -H "Authorization: Bearer $TOKEN" | python3 -c "
import sys,json
r = json.load(sys.stdin)
print(f'Completeness: {r[\"completeness\"]:.1%}')
"
```

---

### Checkpoint 3: End of Week 6 — LLM Generation Works

**What to verify:**
1. `POST /api/v1/generate/parse-jd` returns structured JD analysis
2. `POST /api/v1/generate/resume` returns 202 and starts generation
3. After ~30s, `GET /api/v1/generate/{id}/status` returns `done`
4. `GET /api/v1/generate/{id}` returns `generated_content` with bullets, summary, skills
5. Frontend generation page shows progress and navigates to preview

**Verification script:**
```bash
TOKEN="your-jwt"
BASE="http://localhost:8000/api/v1"
RESUME_ID="your-resume-id"

JD="Senior Software Engineer - Payments
We're looking for a Python expert to build distributed payment systems.
Required: Python 3.11, PostgreSQL, Redis, Docker, Kubernetes.
Preferred: Go, gRPC.
5+ years experience required.
Responsibilities: Design microservices, lead code reviews, mentor junior engineers."

# Parse JD
echo "Parsing JD..."
curl -s -X POST "$BASE/generate/parse-jd" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"jd_text\":\"$JD\"}"

# Start generation
echo "Starting generation..."
GEN=$(curl -s -X POST "$BASE/generate/resume" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"master_resume_id\":\"$RESUME_ID\",\"jd_text\":\"$JD\",\"title\":\"Test Gen\"}")
GEN_ID=$(echo $GEN | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Generation ID: $GEN_ID"

# Poll status
for i in {1..20}; do
  STATUS=$(curl -s "$BASE/generate/$GEN_ID/status" \
    -H "Authorization: Bearer $TOKEN" | python3 -c "import sys,json; print(json.load(sys.stdin)['status'])")
  echo "[$i] Status: $STATUS"
  if [ "$STATUS" = "done" ] || [ "$STATUS" = "failed" ]; then break; fi
  sleep 3
done

# Get result
curl -s "$BASE/generate/$GEN_ID" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool | head -50
```

---

### Checkpoint 4: End of Week 7 — PDF Works

**What to verify:**
1. `POST /api/v1/generate/{id}/pdf` returns a PDF binary
2. PDF opens in browser/viewer and is readable
3. PDF is ATS-safe: single column, no images, parseable text
4. Frontend PDF download button works

**Verification:**
```bash
# Generate PDF and save to file
curl -s -X POST "$BASE/generate/$GEN_ID/pdf" \
  -H "Authorization: Bearer $TOKEN" \
  -o /tmp/test_resume.pdf

# Check it's a valid PDF
file /tmp/test_resume.pdf  # should say "PDF document"
wc -c /tmp/test_resume.pdf  # should be >10000 bytes

# Open it (Linux)
xdg-open /tmp/test_resume.pdf
```

---

### Checkpoint 5: End of Week 8 — Full End-to-End

**Manual flow to verify:**
1. Open localhost:3000
2. Sign in with Google/GitHub → lands on /dashboard
3. Click "New Resume" → form appears → enter title → resume created
4. Click resume → editor opens → fill in personal info
5. Add an experience entry with full prose content
6. Add skills with context
7. Completeness shows >30%
8. Click "Generate Resume" tab
9. Paste a real job description (100+ words)
10. Enter a title (e.g. "Senior Engineer @ Stripe")
11. Click "Generate Resume"
12. Spinner shows, wait 20-40 seconds
13. Preview page loads with tailored resume
14. Click "Download PDF"
15. PDF opens — looks correct, has bullets, skills, etc.

---

## 4. WEEKLY TRACKING

### Week 1 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| Architect | EXISTING_STATE.md | Day 1 | ⏳ |
| Architect | openapi.yaml draft | Day 3 | ⏳ |
| Backend | New models in models.py | Day 3 | ⏳ |
| Backend | Alembic migration runs | Day 4 | ⏳ |
| Resume Expert | Sections 01-05 JSONB defined | Day 5 | ⏳ |

### Week 2 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| Architect | TypeScript types (api.ts) | Day 7 | ⏳ |
| Frontend | Project created, Supabase client set up | Day 8 | ⏳ |
| Frontend | Login page + OAuth callback | Day 10 | ⏳ |
| Tester | conftest.py extended | Day 10 | ⏳ |
| **Checkpoint 1** | Auth flow verified | Day 14 | ⏳ |

### Week 3–4 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| Frontend | API client layer (lib/api/) | Week 3 | ⏳ |
| Frontend | Dashboard + resume editor | Week 4 | ⏳ |
| Backend | generation.py service (stub) | Week 3 | ⏳ |
| Backend | routes/generate.py | Week 3 | ⏳ |
| Tester | test_generation.py written | Week 4 | ⏳ |
| Resume Expert | All 14 sections documented | Week 3 | ⏳ |
| **Checkpoint 2** | Resume CRUD verified | Week 4 end | ⏳ |

### Week 5–6 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| LLM | prompts.py complete | Week 5 | ⏳ |
| LLM | llm.py fully implemented | Week 5 | ⏳ |
| LLM | generate_resume() working | Week 6 | ⏳ |
| Frontend | Generation flow UI | Week 6 | ⏳ |
| Tester | mock_llm fixture working | Week 5 | ⏳ |
| **Checkpoint 3** | LLM generation verified | Week 6 end | ⏳ |

### Week 7 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| LLM | latex_template.py | Week 7 | ⏳ |
| Backend | pdf.py + tectonic working | Week 7 | ⏳ |
| Frontend | PDF download UI | Week 7 | ⏳ |
| **Checkpoint 4** | PDF generation verified | Week 7 end | ⏳ |

### Week 8 Milestones
| Agent | Deliverable | Due | Status |
|---|---|---|---|
| All | Bug fixes | Week 8 | ⏳ |
| Tester | >80% backend coverage | Week 8 | ⏳ |
| Tester | Manual test checklist done | Week 8 | ⏳ |
| **Checkpoint 5** | Full end-to-end verified | Week 8 end | ⏳ |

---

## 5. BLOCKER RESOLUTION PROCESS

### Blocker Template (any agent can file):
```
## BLOCKER-[N]: [Short description]

Filed by: [Agent]
Blocking: [What can't proceed]
Needs from: [Agent who must resolve]
Filed: [Date]

Details:
[Exact description of what's missing/broken]

Resolution needed:
[What the blocking agent needs to provide]
```

### Resolution Timelines:
- **Critical blockers** (entire agent stopped): 24h to resolve
- **High blockers** (partial work blocked): 48h to resolve
- **Medium blockers** (can work around temporarily): 1 week

### Active Blocker Log:
_Maintained in `docs/BLOCKERS.md`_

---

## 6. DAILY STANDUP SUMMARY FORMAT

You produce this daily from each agent's updates:

```markdown
## Daily Summary - [Date]

### Progress
- Architect: Completed openapi.yaml. TypeScript types next.
- Backend: Models added, migration pending. Waiting on Redis setup.
- Frontend: Project created. Login page in progress.
- Resume Expert: Sections 01-03 done. 04-05 tomorrow.
- LLM: Not started yet (starts Week 4).
- Tester: conftest.py extended. Running coverage audit.
- Coordinator: Checkpoint 1 in 3 days. Preparing verification scripts.

### Blockers
- BLOCKER-1: Backend waiting for Agent 1 to confirm generated_resumes schema (due today)

### At Risk
- Frontend OAuth setup: Agent 3 needs Supabase project credentials from KC

### Tomorrow's Focus
- Agent 1: Finalize schema, share with Agent 2
- Agent 2: Complete migration, start generation service stub
- Agent 3: Finish login page, start OAuth callback
```

---

## 7. FINAL ASSEMBLY CHECKLIST

Before declaring the project complete:

### Backend
- [ ] `make test` passes, coverage >80%
- [ ] `alembic current` shows `head` (all migrations applied)
- [ ] All 5 route files registered in `main.py`
- [ ] `GET /health` returns `{"status":"ok"}`
- [ ] `GET /docs` shows all endpoints (FastAPI Swagger)
- [ ] `.env` has all required keys (documented in `.env.example`)
- [ ] Redis connection verified
- [ ] tectonic installed and `tectonic --version` works

### Frontend
- [ ] `npm run build` succeeds (zero TypeScript errors)
- [ ] `.env.local` documented
- [ ] OAuth redirect URIs added to Supabase project
- [ ] All routes have `loading.tsx` and `error.tsx`

### Integration
- [ ] Checkpoint 1 verified
- [ ] Checkpoint 2 verified
- [ ] Checkpoint 3 verified
- [ ] Checkpoint 4 verified
- [ ] Checkpoint 5 (full E2E) verified

### Success Criteria (from project spec)
- [ ] User can sign in with Google/GitHub
- [ ] User can create master resume with all 14 sections
- [ ] Auto-save works (2-second debounce)
- [ ] Completeness percentage updates correctly
- [ ] User can paste job description
- [ ] Tailored resume generated (10-30 seconds)
- [ ] PDF can be downloaded
- [ ] Rate limiting prevents abuse (4th generation → 402)
- [ ] All data persists in PostgreSQL

---

## 8. GETTING STARTED — FIRST 3 TASKS

1. **Send initial brief to all agents** — share this set of files with a message clarifying their role, the project state (Phase 1 backend exists), and when their phase starts.

2. **Verify existing backend state:**
```bash
cd /mnt/storage/projects/master-resume/backend
pip install -r requirements.txt
pytest tests/ -v --cov=app -q
# Note: some tests may fail if .env not configured — that's expected
```

3. **Create `docs/BLOCKERS.md`** — even if empty, have it ready before work starts so there's a clear place for blockers to land.

```bash
# Quick project health check
cd /mnt/storage/projects/master-resume
echo "=== Backend ===" && ls backend/app/routes/
echo "=== Tests ===" && ls backend/tests/
echo "=== Docs ===" && ls docs/
echo "=== Agents ===" && ls AGENT_*.md
```

---

## 9. COMMUNICATION NORMS

**Between agents:**
- All cross-agent questions go through COORDINATOR first
- If COORDINATOR is unavailable, direct DM is OK for urgent blockers
- API changes from Backend → notify Frontend AND Tester immediately

**To KC (the user):**
- Weekly summary every Sunday
- Alert immediately on: quota concerns, LLM API issues, Supabase config needs

**Decision log:** All architecture decisions documented in `docs/DECISIONS.md` with:
- Date, decision made, rationale, agents affected, who decided
