# Multi-Agent Workflow Architecture

## Agent Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              @orchestrator (Primary)                            │
│                      Coordinates all agents, manages workflow                   │
└─────────────────────────────────────────────────────────────────────────────────┘
        │
        ├──────────────────────────────────────────────────────────────────────────┐
        │                                                                          │
        ▼                                                                          ▼
┌───────────────────────────────────┐                              ┌───────────────────────────────────┐
│   PHASE 1: Planning & Research   │                              │  PHASE 3: Quality Assurance      │
├───────────────────────────────────┤                              ├───────────────────────────────────┤
│                                   │                              │                                   │
│  @codebase-researcher             │      PHASE 2:                │  @api-tester                      │
│  ├─→ Analyzes codebase            │      Implementation          │  ├─→ Tests APIs & integration    │
│  ├─→ Finds patterns               │                              │  ├─→ Validates contracts          │
│  ├─→ Maps dependencies            │  @backend                    │  └─→ Provides feedback            │
│  └─→ Reports to @planner          │  ├─→ Implements API          │       ↓                           │
│       ↓                           │  ├─→ Creates endpoints       │  @architect                       │
│  @planner                         │  └─→ Reports to @orchestrator│  ├─→ Final architecture review   │
│  ├─→ Creates plans                │       ↓                      │  └─→ Approves final design        │
│  ├─→ Defines acceptance criteria  │  @frontend                   │       ↓                           │
│  └─→ Gets @architect approval     │  ├─→ Builds UI components    │  @docs-writer                     │
│       ↓                           │  ├─→ Integrates APIs         │  ├─→ Documents APIs              │
│  @architect                       │  └─→ Reports to @orchestrator│  ├─→ Writes guides                │
│  ├─→ Reviews design               │                              │  └─→ Updates READMEs              │
│  └─→ Approves architecture        │                              │       ↓                           │
│                                   │                              │  ✅ Complete                      │
└───────────────────────────────────┘                              └───────────────────────────────────┘
```

## Communication Flows

### 1. Research → Planning Flow
```
@codebase-researcher ──provides context──→ @planner
     │                                        │
     │                                        ↓
     └───────────────────────────────────→ @architect
     (context for design review)            (reviews & approves plan)
```

### 2. Planning → Implementation Flow
```
@planner ──implementation plan──→ @backend/@frontend
                                            │
                                            ↓
                                    @codebase-researcher
                                    (provides pattern guidance)
```

### 3. Implementation → Testing Flow
```
@backend ──implements──→ @api-tester ──feedback──→ @backend
                              │
                              ↓
                        @frontend ──integrates──→ @api-tester ──E2E test──→ @backend/@frontend
```

### 4. Quality → Completion Flow
```
@api-tester ──validates──→ @architect ──final review──→ @docs-writer ──documents──→ @orchestrator
                                                                                      (approves)
```

## Agent Responsibilities Matrix

| Agent | Read Code | Write Code | Run Tests | Run Bash | Web Research | Delegate |
|-------|:---------:|:----------:|:---------:|:--------:|:------------:|:--------:|
| @orchestrator | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| @codebase-researcher | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ |
| @planner | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ |
| @architect | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |
| @backend | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| @frontend | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| @api-tester | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| @docs-writer | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |

## Workflow Patterns Deep Dive

### Pattern 1: Complete Feature Implementation (11 Steps)

```
Step 1:  @orchestrator receives feature request
         └─→ Creates workflow state file

Step 2:  @codebase-researcher analyzes codebase
         ├─→ Maps existing patterns
         ├─→ Finds similar implementations
         └─→ Reports findings to @planner

Step 3:  @planner creates implementation plan
         ├─→ Breaks down into tasks
         ├─→ Defines acceptance criteria
         └─→ Submits to @architect for review

Step 4:  @architect reviews design
         ├─→ Validates approach
         ├─→ Suggests improvements
         └─→ Approves or requests changes

Step 5:  @backend implements API
         ├─→ Follows existing patterns
         ├─→ Uses research context
         └─→ Reports to @orchestrator

Step 6:  @api-tester tests API
         ├─→ Validates contracts
         ├─→ Tests edge cases
         └─→ Reports bugs to @backend

Step 7:  @frontend implements UI
         ├─→ Consumes API
         ├─→ Uses research patterns
         └─→ Reports to @orchestrator

Step 8:  @api-tester tests integration
         ├─→ E2E testing
         ├─→ Full workflow validation
         └─→ Reports to @backend/@frontend

Step 9:  @architect final review
         ├─→ Architecture compliance
         ├─→ Code quality check
         └─→ Final approval

Step 10: @docs-writer updates documentation
         ├─→ API documentation
         ├──> README updates
         └─→ Architecture decisions

Step 11: @orchestrator approves completion
         └─→ All quality gates passed
```

### Pattern 2: Quick Feature (5 Steps)

For simple, well-understood changes:

```
Step 1: @orchestrator receives request
Step 2: @codebase-researcher finds similar implementation (skip if obvious)
Step 3: @backend or @frontend implements
Step 4: @api-tester validates
Step 5: @orchestrator approves
```

### Pattern 3: Bug Fix (6 Steps)

```
Step 1: @orchestrator receives bug report
Step 2: @codebase-researcher finds related code
Step 3: @api-tester reproduces issue
Step 4: @backend/@frontend fixes (with context)
Step 5: @api-tester verifies fix
Step 6: @orchestrator approves
```

## Quality Gates by Phase

### Phase 1: Planning & Research ✅
- [ ] Codebase analysis complete (@codebase-researcher)
- [ ] Implementation plan created with acceptance criteria (@planner)
- [ ] Architecture review passed (@architect)
- [ ] No major blockers identified

### Phase 2: Implementation ✅
- [ ] Backend code implemented following patterns (@backend)
- [ ] Unit tests passing (@backend)
- [ ] API contract validated (@api-tester)
- [ ] Frontend UI implemented (@frontend)
- [ ] Component tests passing (@frontend)
- [ ] No linting errors (all agents)

### Phase 3: Quality Assurance ✅
- [ ] Integration tests passing (@api-tester)
- [ ] E2E tests passing (@api-tester)
- [ ] Performance acceptable (@api-tester)
- [ ] Architecture compliance verified (@architect)
- [ ] Documentation complete (@docs-writer)
- [ ] Code review completed (@architect)

## State Management

### File: `.opencode/state/workflow.md`

```markdown
# Active Workflows

## Feature: User Authentication
**Status**: Phase 2 - Implementation
**Started**: 2026-02-12
**ETA**: 2026-02-14

### Phase 1: Planning & Research ✅
- [x] @codebase-researcher - Found auth patterns in src/auth/
- [x] @planner - Created 3-phase implementation plan
- [x] @architect - Approved JWT with refresh tokens

### Phase 2: Implementation 🔄
- [x] @backend - /auth/login endpoint complete
- [x] @api-tester - Login endpoint tests pass
- [ ] @backend - /auth/refresh endpoint (in progress)
- [ ] @api-tester - Waiting for refresh tests
- [ ] @frontend - Login component (waiting for API)

### Phase 3: Quality Assurance ⏳
- [ ] @api-tester - E2E tests
- [ ] @architect - Final review
- [ ] @docs-writer - API documentation

### Blockers
None

### Notes
- Using existing JWT pattern from src/utils/jwt.py
- Rate limiting: 100 req/min per IP
```

## Example Agent Interactions

### Successful Research Handoff

```
@codebase-researcher:
"Analysis complete for user management:

Found patterns:
- Base repository: src/repositories/base.py
- User model: src/models/user.py (exists, needs extension)
- API pattern: FastAPI with dependency injection
- Auth pattern: JWT in src/utils/jwt.py

Recommendations:
1. Extend User model with profile fields
2. Use BaseRepository for CRUD
3. Follow existing error handling in src/exceptions/
4. Add tests in tests/repositories/ pattern

Similar implementations:
- Product service: src/services/product.py
- Product tests: tests/services/test_product.py"

@planner:
"Thanks @codebase-researcher! Based on your findings,
I'll create a plan that follows these patterns..."
```

### Feedback Loop

```
@api-tester:
"🐛 Bug Report: POST /api/v1/users

Expected: 201 Created with user object
Actual: 500 Internal Server Error

Reproduction:
1. POST /api/v1/users with valid payload
2. Observe 500 error

Error: IntegrityError: duplicate key value violates unique constraint

Logs: [attached]

@backend please fix"

@backend:
"Fixed! Added unique email validation before insert.
PR: #42"

@api-tester:
"✅ Verified! Tests passing."
```

## Configuration Reference

### opencode.json Key Settings

```json
{
  "agent": {
    "orchestrator": {
      "permission": {
        "task": {
          "*": "deny",
          "codebase-researcher": "allow",
          "planner": "allow",
          "backend": "allow",
          "frontend": "allow",
          "api-tester": "allow",
          "architect": "allow",
          "docs-writer": "allow"
        }
      }
    },
    "codebase-researcher": {
      "tools": { "write": false, "edit": false, "bash": true }
    },
    "planner": {
      "tools": { "write": true, "edit": true, "bash": false },
      "permission": {
        "task": {
          "codebase-researcher": "allow",
          "architect": "allow"
        }
      }
    }
  }
}
```

## Best Practices Summary

1. **Always start with research** - @codebase-researcher provides context
2. **Plan before coding** - @planner creates actionable tasks
3. **Get architecture approval** - @architect validates design
4. **Test early and often** - @api-tester catches issues early
5. **Document as you go** - @docs-writer keeps docs current
6. **Track state** - @orchestrator maintains workflow state
7. **Communicate clearly** - All agents report status and blockers
8. **Follow patterns** - Use existing codebase conventions
9. **Quality gates matter** - Don't skip reviews and tests
10. **Escalate blockers** - Don't let issues fester

---

**This architecture enables scalable, consistent multi-agent workflows across frontend and backend repositories.**
