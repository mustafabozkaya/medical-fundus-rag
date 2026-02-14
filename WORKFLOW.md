# Multi-Agent Workflow Setup

This repository uses a specialized multi-agent workflow for orchestrating frontend and backend development across separate repositories.

## Overview

The workflow consists of 8 specialized agents organized into 3 phases:

### Phase 1: Planning & Research
| Agent | Role | Responsibility |
|-------|------|----------------|
| **@orchestrator** | Primary | Coordinates all agents, manages workflow, delegates tasks |
| **@codebase-researcher** | Subagent | Analyzes codebase patterns, finds references, provides context |
| **@planner** | Subagent | Creates detailed implementation plans with acceptance criteria |
| **@architect** | Subagent | Architecture review, design validation, pattern approval |

### Phase 2: Implementation
| Agent | Role | Responsibility |
|-------|------|----------------|
| **@backend** | Subagent | Backend API Gateway, authentication, endpoints |
| **@frontend** | Subagent | UI components, state management, API integration |

### Phase 3: Quality Assurance
| Agent | Role | Responsibility |
|-------|------|----------------|
| **@api-tester** | Subagent | API testing, contract validation, provides feedback |
| **@architect** | Subagent | Final architecture review and approval |
| **@docs-writer** | Subagent | Documentation, API docs, READMEs, ADRs |

## Quick Start

### 1. Initialize OpenCode

```bash
opencode
/init
```

### 2. Switch to Orchestrator Agent

Press **TAB** to switch agents until you see **@orchestrator**.

### 3. Start a Feature

```
@orchestrator Implement user authentication system with JWT
```

### 4. Watch the Workflow

The orchestrator will automatically delegate to:
1. **@codebase-researcher** - Analyze existing patterns
2. **@planner** - Create implementation plan
3. **@architect** - Review design
4. **@backend** - Implement API
5. **@api-tester** - Test endpoints
6. **@frontend** - Build UI
7. **@api-tester** - Integration testing
8. **@docs-writer** - Documentation
9. **@architect** - Final review
10. **@orchestrator** - Approve completion

## Usage Examples

### Example 1: Complete Feature Implementation (with Research & Planning)

```
User: @orchestrator Create a user profile management feature

@orchestrator:
"I'll coordinate this feature across our multi-repo setup using our 
3-phase workflow with research and planning.

📋 Feature: User Profile Management

Phase 1: Planning & Research
├── @codebase-researcher - Analyze existing user-related patterns
├── @planner - Create detailed implementation plan
└── @architect - Review and approve design

Phase 2: Implementation
├── @backend - Implement GET/PUT /users/{id} endpoints
├── @api-tester - Test the API endpoints
└── @frontend - Create UserProfile component

Phase 3: Quality Assurance
├── @api-tester - Test frontend-backend integration
├── @architect - Final architecture review
└── @docs-writer - Document the API

Starting with Phase 1 - Research..."

@codebase-researcher: 
"Analyzing codebase for user patterns...
Found: src/models/user.py, src/api/users.py
Pattern: Repository pattern with FastAPI dependency injection
Recommendation: Follow existing pattern in src/services/base.py"

@planner:
"Creating implementation plan based on research...
Phase 2 Tasks:
1. Backend: Extend User model, add profile endpoints
2. Frontend: Create UserProfile component with edit form
3. Testing: API contract validation + E2E tests

Phase 3 Tasks:
1. Integration testing
2. Architecture review
3. Documentation"

@architect: 
"Reviewing plan... Design approved with recommendations:
- Use existing repository pattern
- Add validation layer
- Consider pagination for large profiles"

[Phase 2 & 3 continue with @backend, @frontend, @api-tester...]
```

### Example 2: API-First Development

```
User: @orchestrator I need a new /orders endpoint

@orchestrator:
"I'll coordinate the API development:

1. @backend - Design and implement /orders endpoint
2. @api-tester - Validate the API contract
3. @frontend - Integrate with UI (after API ready)
4. @docs-writer - Update API documentation"
```

### Example 3: Bug Fix Workflow

```
User: @orchestrator Fix login not working on mobile

@orchestrator:
"Investigating mobile login issue:

1. @api-tester - Reproduce the issue
2. @frontend - Check mobile UI implementation  
3. @backend - Verify API handling
4. @api-tester - Validate fix
5. @docs-writer - Document if needed"
```

## Workflow Patterns

### Pattern 1: Complete Feature Implementation (Recommended)

Full 3-phase workflow with research, planning, and quality gates:

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PHASE 1: Planning                           │
├─────────────────────────────────────────────────────────────────────┤
│  @codebase-researcher  →  @planner  →  @architect                  │
│  (Analyze patterns)      (Create plan)   (Review design)           │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      PHASE 2: Implementation                       │
├─────────────────────────────────────────────────────────────────────┤
│  @backend  →  @api-tester  →  @frontend                            │
│  (API dev)     (Test API)      (UI dev)                            │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    PHASE 3: Quality Assurance                      │
├─────────────────────────────────────────────────────────────────────┤
│  @api-tester  →  @architect  →  @docs-writer  →  ✅ Complete       │
│  (E2E test)      (Final review)   (Documentation)                   │
└─────────────────────────────────────────────────────────────────────┘
```

### Pattern 2: Quick Feature (Simple/Well-Understood)

Skip detailed planning for small, familiar changes:

```
@orchestrator: "Quick task - Add email validation"
@codebase-researcher: "Found existing validation pattern"
@backend: "Implemented following existing pattern"
@api-tester: "Tests pass"
✅ Complete
```

### Pattern 3: API-First Development

Focus on contract and backend before UI:

```
@codebase-researcher: Analyze current API patterns
@planner: Design API contract first
@architect: Approve API design
@backend: Implement API
@api-tester: Validate contract
@frontend: Consume API
@api-tester: Integration test
```

### Pattern 4: Architecture-First Development

For complex features requiring upfront design:

```
@codebase-researcher: Deep architecture analysis
@architect: Design solution with diagrams
@planner: Create phased implementation plan
[Follow Pattern 1 for each phase]
```

## Direct Agent Usage

You can also invoke agents directly for specific tasks:

### Research & Planning
```bash
# Codebase analysis
@codebase-researcher Analyze authentication patterns in the codebase
@codebase-researcher Find all API endpoint definitions
@codebase-researcher Map database relationships

# Implementation planning
@planner Create implementation plan for user management feature
@planner Break down search functionality into tasks
@planner Define acceptance criteria for order processing
```

### Implementation
```bash
# Backend development
@backend In backend-api repo: Create /api/v1/products CRUD endpoints
@backend Implement JWT authentication middleware
@backend Add rate limiting to API gateway

# Frontend development  
@frontend In frontend-app repo: Build ProductList component
@frontend Create login form with validation
@frontend Implement infinite scroll for user list
```

### Testing & Quality
```bash
# Testing
@api-tester Test all product endpoints and validate response schemas
@api-tester Run integration tests for checkout flow
@api-tester Load test the search endpoint

# Architecture review
@architect Review the product catalog architecture
@architect Evaluate microservices boundaries
@architect Review database schema changes

# Documentation
@docs-writer Create API documentation for product endpoints
@docs-writer Update README with setup instructions
@docs-writer Write ADR for authentication choice
```

## Configuration

### File Structure

```
.opencode/
└── agents/
    ├── orchestrator.md          # Main coordinator
    ├── codebase-researcher.md   # Codebase analysis
    ├── planner.md               # Implementation planning
    ├── backend.md               # Backend specialist
    ├── frontend.md              # Frontend specialist
    ├── api-tester.md            # Testing specialist
    ├── architect.md             # Architecture reviewer
    └── docs-writer.md           # Documentation specialist

opencode.json             # Main configuration
AGENTS.md                 # Project guidelines
WORKFLOW.md              # This file
```

### Agent Permissions

Configured in `opencode.json`:

- **@orchestrator**: Can invoke all subagents
- **@backend**: Write/Edit/Bash for backend repos
- **@frontend**: Write/Edit/Bash for frontend repos
- **@api-tester**: Test commands, bash for testing
- **@architect**: Read-only + webfetch for research
- **@docs-writer**: Write/Edit for documentation

## Multi-Repo Setup

Expected directory structure:

```
workspace/
├── backend-api/          # Backend repository
│   ├── src/
│   ├── tests/
│   └── docs/
├── frontend-app/         # Frontend repository
│   ├── src/
│   ├── tests/
│   └── docs/
└── shared-docs/          # Shared documentation
    ├── api/
    ├── architecture/
    └── setup/
```

When delegating tasks, always specify the repo:

```
@backend In backend-api repo: Implement auth middleware
@frontend In frontend-app repo: Create Login page
```

## Communication Protocol

### Agent Reporting Chain

```
@orchestrator (Primary)
    ├─→ @codebase-researcher (reports findings)
    ├─→ @planner (reports plan)
    ├─→ @architect (reports review)
    ├─→ @backend (reports implementation)
    ├─→ @frontend (reports implementation)
    ├─→ @api-tester (reports test results)
    └─→ @docs-writer (reports documentation)
```

### Cross-Agent Communication

#### Planning Phase
```
@codebase-researcher ──provides context──→ @planner
                                      ↓
                              @architect ──reviews──→ @planner
```

#### Implementation Phase
```
@backend ←──API contract──→ @frontend
     ↓                        ↓
@api-tester (feedback)   @api-tester (feedback)
     ↓                        ↓
@orchestrator ←──coordinates──→ @architect
```

### Task Status Tracking

@orchestrator maintains workflow state:

```markdown
📋 Feature: User Auth

Phase 1: Planning & Research
├── ✅ @codebase-researcher - Analysis complete
├── ✅ @planner - Plan created
└── ✅ @architect - Design approved

Phase 2: Implementation
├── 🔄 @backend - Implementing API (in progress)
├── ⏳ @api-tester - Waiting for backend
├── ⏳ @frontend - Waiting for API
└── ⏳ @api-tester - Waiting for integration

Phase 3: Quality Assurance
├── ⏳ @architect - Waiting for final review
└── ⏳ @docs-writer - Waiting for implementation
```

## Quality Gates

Before marking complete:

- [ ] @backend: Code implemented + unit tests
- [ ] @api-tester: API contract validated
- [ ] @frontend: UI integrated with API
- [ ] @api-tester: E2E integration tests pass
- [ ] @architect: Architecture approved
- [ ] @docs-writer: Documentation complete
- [ ] All linting checks pass
- [ ] All tests green

## Tips

### Getting Started
1. **Always start with @orchestrator** for complex features
2. **Use @codebase-researcher first** to understand existing patterns
3. **Let @planner create detailed plans** before implementation
4. **Get @architect approval** for significant design decisions

### During Implementation
5. **Be specific about repo location** when delegating to @backend/@frontend
6. **Use @api-tester early** to catch contract issues before integration
7. **Wait for feedback** before moving to next phase
8. **Keep @docs-writer updated** throughout development

### Quality & Review
9. **Don't skip quality gates** - each phase has important checks
10. **Escalate blockers immediately** via @orchestrator
11. **Document decisions** for future reference

## Troubleshooting

### Agent not responding
- Check `opencode.json` configuration
- Verify agent markdown files exist in `.opencode/agents/`
- Ensure $schema is correct

### Permission denied
- Review permission settings in `opencode.json`
- Use `/permission` command to check current settings
- Check agent-specific permissions

### Workflow stuck
- Check `.opencode/state/workflow.md` for status
- Identify which agent is blocking progress
- Use `/undo` to rollback if needed
- Escalate to user via @orchestrator

### Research taking too long
- Give @codebase-researcher specific files/patterns to look for
- Narrow scope to relevant directories
- Use existing patterns as starting point

### Plan unclear
- Ask @planner to break down tasks further
- Request specific acceptance criteria
- Get @architect to clarify design decisions

## Resources

- [OpenCode Agents Docs](https://opencode.ai/docs/agents/)
- [OpenCode Permissions](https://opencode.ai/docs/permissions/)
- [Task Tool](https://opencode.ai/docs/tools/#task-tool)
- [GitHub Repo](https://github.com/anomalyco/opencode)

---

**Remember**: 
- **@orchestrator** is your entry point for all multi-agent workflows
- **3 phases**: Planning → Implementation → Quality Assurance
- **Research first** to build on existing patterns
- **Plan before code** to avoid rework
