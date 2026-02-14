# AGENTS.md - Agentic Coding Guidelines

> Guidelines for AI agents working in this repository.

## Project Overview

Python 3.10+ medical AI application for eye disease diagnosis using RAG (Retrieval-Augmented Generation). Uses PyTorch, BiomedCLIP, Qdrant vector DB, and Gradio UI.

## Build, Test & Lint Commands

### Setup
```bash
pip install -r requirements.txt
pip install -e ".[dev]"
```

### Testing
```bash
# Run all tests
pytest tests/ -v

# Run single test file
pytest tests/test_metrics.py -v

# Run single test function
pytest tests/test_metrics.py::test_calculate_accuracy -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=term-missing
```

### Linting & Formatting
```bash
# Check code with ruff
ruff check .

# Auto-fix ruff issues
ruff check --fix .

# Format with black
black .

# Type check with mypy
mypy src/

# Run all checks
ruff check . && black --check . && mypy src/
```

### Running the Application
```bash
# Development
python -m src.ui.app

# Using entry point
medical-rag

# Docker
 docker-compose -f docker/docker-compose.yml up -d
```

## Code Style Guidelines

### Formatting
- **Line length:** 100 characters (configured in pyproject.toml)
- **Formatter:** Black with Python 3.10 target
- **Linter:** Ruff with E, F, I, UP, W, B, C90 rules

### Imports
- Use absolute imports within packages
- Group imports: stdlib → third-party → local
- Use `from typing import` for type hints (List, Dict, Optional, etc.)

### Type Hints
- **Required:** All function parameters and return types must be annotated
- Use Pydantic models for configuration and data validation
- Enable strict mypy mode: `disallow_untyped_defs = true`

### Naming Conventions
- **Classes:** PascalCase (`BiomedCLIPEmbedder`, `AppConfig`)
- **Functions/Variables:** snake_case (`embed_image`, `get_config`)
- **Constants:** UPPER_SNAKE_CASE
- **Private:** Leading underscore (`_internal_method`)

### Docstrings
- Use Google-style docstrings
- Include Args, Returns, and Raises sections
- Add module-level docstrings explaining purpose

### Error Handling
- Use specific exception types, not bare `except:`
- Log errors with context using the configured logger
- Prefer `try/except` over checking preconditions when appropriate

### Project Structure
- Source code in `src/`
- Tests in `tests/` with `test_*.py` naming
- Scripts in `scripts/` for data pipeline
- Configuration in `pyproject.toml`

## Pre-commit Checklist

Before committing, run:
```bash
ruff check --fix . && black . && mypy src/ && pytest tests/ -v
```

## Environment

- Copy `.env.example` to `.env` and fill in API keys
- Python 3.10+ required
- Use virtual environment for isolation

## Multi-Agent Workflow (Multi-Repo Setup)

This project uses a specialized multi-agent workflow for coordinating frontend and backend development across separate repositories.

### Agent Ecosystem

#### Phase 1: Planning & Research
| Agent | Responsibility | Mode |
|-------|---------------|------|
| **@orchestrator** | Main coordinator, delegates tasks, tracks progress | Primary |
| **@codebase-researcher** | Analyzes codebase patterns, finds references, provides context | Subagent |
| **@planner** | Creates detailed implementation plans, breaks down tasks | Subagent |
| **@architect** | Architecture review, design validation, pattern approval | Subagent |

#### Phase 2: Implementation
| Agent | Responsibility | Mode |
|-------|---------------|------|
| **@backend** | Backend API Gateway, authentication, endpoints | Subagent |
| **@frontend** | UI components, state management, API integration | Subagent |

#### Phase 3: Quality Assurance
| Agent | Responsibility | Mode |
|-------|---------------|------|
| **@api-tester** | API testing, contract validation, provides feedback | Subagent |
| **@docs-writer** | Documentation, API docs, READMEs, ADRs | Subagent |

### Usage

```bash
# Start orchestrator (primary agent) - Recommended
@orchestrator Implement user authentication system

# Direct agent usage for specific tasks
@codebase-researcher Analyze codebase patterns for authentication
@planner Create implementation plan for user auth
@architect Review authentication architecture
@backend Create /auth/login endpoint with JWT
@frontend Build Login component with form validation
@api-tester Test the authentication flow
@docs-writer Document the auth API
```

### Workflow Patterns

#### Pattern 1: Complete Feature Implementation (Recommended)
```
1. @orchestrator receives feature request
2. @codebase-researcher analyzes existing codebase patterns
3. @planner creates detailed implementation plan
4. @architect reviews and approves design
5. @backend implements API (using research context)
6. @api-tester validates API contract
7. @frontend implements UI (using research context)
8. @api-tester tests E2E integration
9. @architect final architecture review
10. @docs-writer updates documentation
11. @orchestrator approves completion
```

#### Pattern 2: Quick Feature (Simple/Well-Understood)
```
1. @orchestrator receives simple feature request
2. @codebase-researcher finds similar implementations
3. @backend or @frontend implements directly
4. @api-tester tests
5. @orchestrator approves
```

#### Pattern 3: API Contract Change
```
1. @backend notifies about API change
2. @codebase-researcher identifies all API usages
3. @architect approves breaking changes
4. @planner coordinates migration plan
5. @backend implements changes
6. @api-tester validates new contract
7. @frontend updates API consumption
8. @api-tester tests E2E integration
9. @docs-writer updates API docs
```

#### Pattern 4: Bug Fix
```
1. @orchestrator receives bug report
2. @codebase-researcher finds related code patterns
3. @api-tester reproduces issue
4. @backend or @frontend fixes (using research context)
5. @api-tester verifies fix
6. @docs-writer updates if needed
7. @orchestrator approves
```

### Multi-Repo Structure

```
workspace/
├── backend-api/          # @backend agent workspace
│   ├── src/
│   ├── tests/
│   └── docs/
├── frontend-app/         # @frontend agent workspace
│   ├── src/
│   ├── tests/
│   └── docs/
└── shared-docs/          # @docs-writer workspace
    ├── api/
    ├── architecture/
    └── setup/
```

### Communication Rules & Agent Relationships

#### Reporting Chain
- **All agents** → Report to **@orchestrator**

#### Planning Phase Relationships
- **@codebase-researcher** → Provides context to **@planner**, **@architect**, **@backend**, **@frontend**
- **@planner** → Creates plans for **@backend**, **@frontend**, coordinates with **@architect**
- **@architect** → Reviews plans from **@planner**, guides **@backend** and **@frontend**

#### Implementation Phase Relationships
- **@backend** ↔ **@frontend**: Coordinate on API contracts
- **@backend** ← Gets feedback from **@api-tester**
- **@frontend** ← Gets feedback from **@api-tester**
- **@backend**/**@frontend** → Guided by **@codebase-researcher** findings

#### Quality Phase Relationships
- **@api-tester** → Reports bugs to **@backend**/**@frontend**, reports to **@orchestrator**
- **@architect** → Final review of **@backend**/**@frontend** work
- **@docs-writer** → Documents work from all implementation agents

### Quality Gates

#### Phase 1: Planning & Research
- [ ] @codebase-researcher: Codebase analysis complete
- [ ] @planner: Detailed implementation plan created with acceptance criteria
- [ ] @architect: Design reviewed and approved

#### Phase 2: Implementation
- [ ] @backend: API endpoints implemented with tests
- [ ] @api-tester: API contracts validated
- [ ] @frontend: UI components implemented with integration
- [ ] @api-tester: Frontend-Backend integration tested

#### Phase 3: Final Review
- [ ] @architect: Final architecture compliance review
- [ ] @docs-writer: API documentation and guides updated
- [ ] All linting checks pass
- [ ] All tests passing (unit + integration + E2E)

### Example Commands

```bash
# Full feature implementation
@orchestrator Create user profile management feature

# Specific agent tasks
@backend In backend-api repo: Implement GET /users/{id} endpoint
@frontend In frontend-app repo: Create UserProfile component
@api-tester Test the user profile endpoints and integration
@architect Review the user management architecture
@docs-writer Document the user API endpoints
```

### Configuration

Agent configurations are stored in:
- `.opencode/agents/*.md` - Individual agent definitions
- `opencode.json` - Main configuration with permissions
