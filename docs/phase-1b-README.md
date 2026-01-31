# Phase-1B: Verification & Readiness

**Branch**: `phase-1b-verification`  
**Objective**: Establish trust through testing, observability, and deployment readiness  
**Status**: In Progress

---

## Overview

Phase-1B focuses on **verification and trust** without adding new features. The goal is to ensure the Phase-1A core backend is production-ready through comprehensive testing, observability, and deployment preparation.

### Guiding Principles

1. **No New Features**: Only testing, logging, and deployment infrastructure
2. **Trust Through Testing**: 90%+ code coverage target
3. **Government-Ready**: All code must be auditable and explainable
4. **Deployment-Ready**: Can deploy to free-tier hosting with confidence

---

## Objectives

### 1. Testing Infrastructure ✅ (Target)

- [x] Set up pytest configuration
- [x] Create test fixtures and factories
- [x] Set up test database configuration
- [x] Add code coverage reporting

### 2. Unit Tests (Domain Layer) 🎯 (Target: 100% Coverage)

- [ ] Test incident entity (state transitions, validation)
- [ ] Test resource entity (status management, location)
- [ ] Test assignment entity (lifecycle, time calculations)
- [ ] Test audit event entity (immutability)
- [ ] Test location value object (validation, distance)
- [ ] Test status enums (state machine validation)

### 3. Integration Tests (Infrastructure Layer) 🎯 (Target: 80% Coverage)

- [ ] Test incident repository (CRUD, optimistic locking)
- [ ] Test resource repository (filtering, queries)
- [ ] Test assignment repository (relationships)
- [ ] Test audit event repository (append-only, queries)

### 4. Use Case Tests (Application Layer) 🎯 (Target: 100% Coverage)

- [ ] Test CreateIncidentUseCase
- [ ] Test AssignResourcesUseCase
- [ ] Test UpdateIncidentStatusUseCase
- [ ] Test AssignmentService

### 5. API Contract Tests 🎯 (Target: 80% Coverage)

- [ ] Test incident routes (POST, GET, PATCH)
- [ ] Test resource routes (CRUD operations)
- [ ] Test assignment routes (auto-assign, lifecycle)
- [ ] Test audit routes (queries, filters)
- [ ] Test error responses
- [ ] Test validation

### 6. Observability

- [ ] Implement structured logging
- [ ] Add health check endpoints
- [ ] Add database health check
- [ ] Add metrics collection (future)

### 7. Deployment Readiness

- [ ] Create Dockerfile
- [ ] Set up Alembic migrations
- [ ] Create environment configuration docs
- [ ] Test deployment to Render.com
- [ ] Test database on Supabase

### 8. Code Quality

- [ ] Add type checking (mypy)
- [ ] Add linting (ruff or pylint)
- [ ] Add pre-commit hooks
- [ ] Achieve 90%+ test coverage

---

## Testing Strategy

### Test Pyramid

```
        /\
       /  \      E2E Tests (Few)
      /____\     - Full API workflows
     /      \    
    /        \   Integration Tests (Some)
   /__________\  - Repository + Database
  /            \ 
 /              \ Unit Tests (Many)
/________________\ - Domain entities, use cases
```

### Coverage Targets

| Layer | Target | Rationale |
|-------|--------|-----------|
| Domain | 100% | Business logic must be correct |
| Application | 100% | Orchestration must be correct |
| Infrastructure | 80% | Focus on happy path + common errors |
| API | 80% | Contract tests, not implementation |

### Test Database

- **Development**: SQLite in-memory (`:memory:`)
- **CI/CD**: SQLite file (`test.db`)
- **Staging**: PostgreSQL test instance

---

## File Structure (New Files)

```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py                    # Pytest configuration
│   ├── fixtures/
│   │   ├── __init__.py
│   │   ├── database.py                # DB fixtures
│   │   └── factories.py               # Test data factories
│   ├── unit/
│   │   ├── domain/
│   │   │   ├── test_incident.py
│   │   │   ├── test_resource.py
│   │   │   ├── test_assignment.py
│   │   │   ├── test_audit_event.py
│   │   │   ├── test_location.py
│   │   │   └── test_status.py
│   │   └── application/
│   │       ├── test_create_incident_use_case.py
│   │       ├── test_assign_resources_use_case.py
│   │       ├── test_update_incident_status_use_case.py
│   │       └── test_assignment_service.py
│   ├── integration/
│   │   └── infrastructure/
│   │       ├── test_incident_repository.py
│   │       ├── test_resource_repository.py
│   │       ├── test_assignment_repository.py
│   │       └── test_audit_event_repository.py
│   └── api/
│       ├── test_incident_routes.py
│       ├── test_resource_routes.py
│       ├── test_assignment_routes.py
│       └── test_audit_routes.py
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── Dockerfile
├── .dockerignore
├── pytest.ini
├── mypy.ini
└── .pre-commit-config.yaml
```

---

## Commands

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=backend --cov-report=html
```

### Run Specific Layer
```bash
pytest tests/unit/domain/          # Domain tests only
pytest tests/integration/          # Integration tests only
pytest tests/api/                  # API tests only
```

### Type Checking
```bash
mypy backend/
```

### Linting
```bash
ruff check backend/
```

### Run Migrations
```bash
alembic upgrade head
```

### Build Docker Image
```bash
docker build -t aitms-backend .
```

### Run Docker Container
```bash
docker run -p 8000:8000 --env-file .env aitms-backend
```

---

## Quality Gates

Before merging to `main`, all of the following must pass:

- ✅ All tests passing
- ✅ Code coverage ≥ 90%
- ✅ No type errors (mypy)
- ✅ No linting errors (ruff)
- ✅ Documentation updated
- ✅ Code reviewed by at least one other engineer

---

## Timeline

**Estimated Duration**: 2-3 weeks

- **Week 1**: Testing infrastructure + Domain/Application tests
- **Week 2**: Integration tests + API tests
- **Week 3**: Observability + Deployment readiness + Documentation

---

## Success Criteria

Phase-1B is complete when:

1. ✅ Test coverage ≥ 90%
2. ✅ All tests passing
3. ✅ Dockerfile working
4. ✅ Alembic migrations set up
5. ✅ Deployed to Render.com (free tier)
6. ✅ Database on Supabase (free tier)
7. ✅ Health checks working
8. ✅ Structured logging implemented
9. ✅ Documentation complete

---

## Next Phase

After Phase-1B completion:

**Phase-1C**: Production hardening (security audit, performance testing, training materials)

**Phase-2**: UI & Field Operations (dispatcher dashboard, field officer mobile app)

---

## Notes

- **No Feature Work**: If a bug is found, fix it. But no new features.
- **Test-Driven**: Write tests first, then fix bugs if needed.
- **Documentation**: Update docs as you go, not at the end.
- **Review Discipline**: All code reviewed before merge.

---

**Last Updated**: 2026-01-31  
**Branch**: `phase-1b-verification`  
**Status**: Ready to begin testing implementation
