# AITMS System Architecture Documentation

**AI-Assisted Integrated Traffic Management System**  
**Phase-1A: Emergency Response Coordination Core**

**Organization**: Walsong Group  
**Classification**: National-Grade Emergency & Incident Coordination Platform  
**Document Version**: 1.0  
**Last Updated**: 2026-01-31  
**Status**: Phase-1A Complete, Phase-1B Planned

---

## 1. Executive Summary

### 1.1 System Purpose

The AI-Assisted Integrated Traffic Management System (AITMS) is a national-grade emergency response coordination platform designed for government deployment in Nepal. The system provides deterministic, auditable, and explainable coordination of emergency resources (police, ambulance, fire) in response to traffic incidents and emergencies.

### 1.2 National Relevance

Emergency response coordination in Nepal faces critical challenges:
- Fragmented communication between agencies
- Manual, error-prone resource allocation
- Lack of accountability and audit trails
- No centralized incident tracking
- Delayed response times due to coordination failures

AITMS addresses these challenges with a software-first approach that prioritizes:
- **Auditability**: Every action is logged immutably
- **Determinism**: Predictable, explainable behavior
- **Accountability**: Clear attribution of all decisions
- **Scalability**: Free-tier start, enterprise-ready architecture

### 1.3 Why Emergency Coordination as Phase-1

Emergency response coordination was selected as the initial use case because:

1. **High Impact**: Directly saves lives through faster response
2. **Clear Requirements**: Well-defined state machines and workflows
3. **Government Priority**: Aligns with national safety objectives
4. **Measurable Outcomes**: Response times, resource utilization
5. **Foundation for Expansion**: Traffic management, AI prediction, multi-agency coordination build on this core

### 1.4 Document Purpose

This document serves as:
- **Technical Reference**: For engineers implementing, maintaining, or extending the system
- **Audit Documentation**: For government technical reviewers and compliance officers
- **Onboarding Guide**: For new contributors to understand architectural decisions
- **Knowledge Base**: For NotebookLM and AI-assisted analysis

---

## 2. Problem Context: Nepal-Specific Challenges

### 2.1 Current Emergency Response Landscape

**Fragmentation**:
- Police, ambulance, and fire departments operate independently
- No unified incident tracking system
- Manual phone-based coordination
- Duplicate or missed responses

**Accountability Gaps**:
- No audit trail of decisions
- Unclear responsibility for delays
- Difficult to analyze performance
- No data for improvement

**Resource Inefficiency**:
- Nearest-available logic done manually
- No real-time resource status tracking
- Suboptimal assignments common
- No predictive allocation

### 2.2 Why Software-First Approach

**Traditional Approaches (Rejected)**:
- ❌ Paper-based systems: Not scalable, no audit trail
- ❌ Spreadsheet tracking: Error-prone, no real-time updates
- ❌ Radio dispatch only: No persistence, no analytics
- ❌ Off-the-shelf foreign systems: Not customizable, expensive, vendor lock-in

**Software-First Benefits**:
- ✅ Complete audit trail (legal defensibility)
- ✅ Real-time coordination
- ✅ Explainable decisions (government trust)
- ✅ Data-driven improvement
- ✅ Scalable to national level
- ✅ Free-tier deployment possible

### 2.3 Stakeholder Requirements

**Government IT Departments**:
- Must be reviewable and auditable
- Must run on modest infrastructure
- Must not require constant vendor support
- Must be explainable to non-technical leadership

**Emergency Services**:
- Must be reliable (no downtime during emergencies)
- Must be fast (sub-second response times)
- Must be simple (field personnel can use it)
- Must track accountability

**Public Oversight**:
- Must be transparent
- Must protect citizen data
- Must demonstrate value for public funds

---

## 3. System Vision & Engineering Principles

### 3.1 Core Principles (Non-Negotiable)

#### Audit-First Design
- Every state change creates an immutable audit event
- Append-only audit log (never modified or deleted)
- Before/after state capture for all updates
- Actor attribution for all actions
- Timestamp precision (UTC, ISO 8601)

**Rationale**: Government systems must be legally defensible. In case of disputes, lawsuits, or investigations, the audit log provides irrefutable evidence of what happened, when, and by whom.

#### Deterministic Behavior
- Explicit state machines with validated transitions
- No hidden state or implicit logic
- Predictable outcomes for identical inputs
- No randomness in core logic

**Rationale**: Emergency response decisions must be explainable. "The system assigned Resource X because..." must have a clear, deterministic answer.

#### Clean Architecture
- Domain layer: Pure business logic, zero dependencies
- Application layer: Use case orchestration
- Infrastructure layer: External concerns (database, APIs)
- API layer: Thin HTTP boundary

**Rationale**: Separation of concerns ensures the system remains maintainable, testable, and adaptable as requirements evolve. Business logic is protected from framework changes.

#### Zero Business Logic in API Layer
- Route handlers only orchestrate
- All validation in domain or application layers
- API schemas separate from domain entities
- HTTP concerns isolated from business rules

**Rationale**: API frameworks change. Business rules don't. Keeping them separate ensures long-term stability and prevents framework lock-in.

#### Long-Term Scalability
- Free-tier deployment initially
- No architectural changes needed for scale
- Database-agnostic design (SQLite → PostgreSQL)
- Horizontal scaling ready

**Rationale**: Government budgets are constrained. The system must prove value on free infrastructure before requesting funding for scale.

### 3.2 Quality Standards

**Code Quality**:
- Type hints on all functions
- Docstrings on all public interfaces
- Meaningful variable names (no abbreviations)
- Maximum function length: ~50 lines
- Single Responsibility Principle

**Testing (Phase-1B)**:
- Domain entities: 100% coverage
- Use cases: 100% coverage
- Repositories: Integration tests
- API: Contract tests

**Documentation**:
- Architecture decisions documented
- State machines diagrammed
- API contracts versioned
- Deployment procedures written

---

## 4. Architecture Overview

### 4.1 Clean Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│                      API Layer                          │
│  FastAPI routes, Pydantic schemas, HTTP concerns        │
│  - Thin orchestration only                              │
│  - No business logic                                    │
│  - Transaction boundaries                               │
└────────────────────┬────────────────────────────────────┘
                     │ Depends on ↓
┌────────────────────▼────────────────────────────────────┐
│                 Application Layer                       │
│  Use cases, domain services, orchestration              │
│  - CreateIncidentUseCase                                │
│  - AssignResourcesUseCase                               │
│  - UpdateIncidentStatusUseCase                          │
└────────────────────┬────────────────────────────────────┘
                     │ Depends on ↓
┌────────────────────▼────────────────────────────────────┐
│                   Domain Layer                          │
│  Entities, value objects, business rules                │
│  - Incident, Resource, Assignment, AuditEvent           │
│  - Location, Status enums                               │
│  - State machines, invariants                           │
│  - ZERO external dependencies                           │
└────────────────────┬────────────────────────────────────┘
                     │ Used by ↑
┌────────────────────▼────────────────────────────────────┐
│               Infrastructure Layer                      │
│  Repositories, database, external APIs                  │
│  - SQLAlchemy models                                    │
│  - Repository implementations                           │
│  - Database configuration                               │
└─────────────────────────────────────────────────────────┘
```

### 4.2 Dependency Flow

**Key Rule**: Dependencies point inward only.

- API layer depends on Application and Domain
- Application layer depends on Domain only
- Domain layer depends on nothing (pure Python)
- Infrastructure layer implements interfaces defined by Application/Domain

**Why This Matters**:
- Domain logic can be tested without database
- Business rules can't be corrupted by framework changes
- Infrastructure can be swapped (SQLite → PostgreSQL) without touching domain
- API framework can be replaced without rewriting business logic

### 4.3 Data Flow (Request → Response)

1. **HTTP Request** arrives at API layer
2. **API Route** validates request schema (Pydantic)
3. **Dependency Injection** provides use case instance
4. **Use Case** orchestrates domain entities and repositories
5. **Domain Entities** enforce business rules and state transitions
6. **Repositories** persist changes to database
7. **Audit Events** created for all state changes
8. **Transaction Commit** or rollback on error
9. **API Response** mapped from domain entities to response schemas
10. **HTTP Response** returned to client

### 4.4 Transaction Boundaries

Transactions are managed at the **API layer**:
- One HTTP request = One database transaction
- Use case executes within transaction
- Commit on success, rollback on exception
- Audit events included in same transaction

**Why**: Ensures consistency. If incident creation fails, audit event is also rolled back. No partial states.

---

## 5. Phase-1A Implementation Deep Dive

### 5.1 Domain Layer

**Philosophy**: The domain layer is the heart of the system. It contains all business logic, rules, and invariants. It has zero dependencies on frameworks, databases, or external libraries (except Python standard library and dataclasses).

#### 5.1.1 Entities

**Incident** ([`domain/entities/incident.py`](file:///d:/AI_Traffic_System/backend/domain/entities/incident.py))

Represents an emergency event requiring response.

**Attributes**:
- `id`: Database identifier (optional until persisted)
- `incident_number`: Business identifier (e.g., INC-0001)
- `type`: IncidentType enum (accident, fire, medical, hazard)
- `severity`: Severity enum (minor, moderate, severe, critical)
- `status`: IncidentStatus enum (reported, assigned, responding, on_scene, resolved)
- `location`: Location value object
- `description`: Free text
- `reported_by`, `reported_at`, `resolved_at`: Lifecycle tracking
- `created_at`, `updated_at`, `created_by`, `updated_by`: Audit fields
- `version`: Optimistic locking

**Business Rules**:
- Status transitions must follow state machine (see Section 5.1.4)
- Cannot resolve without going through intermediate states
- Location and description are required
- Timestamps are immutable once set

**Key Methods**:
- `transition_to(new_status)`: Validates and executes state transition
- `mark_as_assigned()`, `mark_as_responding()`, etc.: Convenience methods
- `is_active()`, `is_resolved()`: Status queries

**Resource** ([`domain/entities/resource.py`](file:///d:/AI_Traffic_System/backend/domain/entities/resource.py))

Represents an emergency response unit.

**Attributes**:
- `id`, `resource_number`: Identifiers
- `type`: ResourceType enum (police, ambulance, fire)
- `name`: Human-readable name
- `status`: ResourceStatus enum
- `station_location`: Home base (immutable)
- `current_location`: Current position (mutable)
- `capabilities`, `contact_number`: Optional metadata
- Audit fields and version

**Business Rules**:
- Can only be assigned if status is AVAILABLE
- Returns to station location when becoming available
- Status transitions validated by state machine

**Key Methods**:
- `assign()`: Mark as assigned (validates availability)
- `update_location(new_location)`: Update current position
- `distance_to(location)`: Calculate distance to incident

**Assignment** ([`domain/entities/assignment.py`](file:///d:/AI_Traffic_System/backend/domain/entities/assignment.py))

Links a resource to an incident, tracking response lifecycle.

**Attributes**:
- `incident_id`, `resource_id`: Foreign keys
- `assigned_at`, `arrived_at`, `completed_at`: Lifecycle timestamps
- `distance_km`, `estimated_time_min`, `actual_time_min`: Metrics

**Business Rules**:
- Cannot mark arrived before assignment
- Cannot mark completed before arrival
- Actual time calculated automatically on arrival

**Key Methods**:
- `mark_arrived()`: Record arrival at scene
- `mark_completed()`: Complete the assignment

**AuditEvent** ([`domain/entities/audit_event.py`](file:///d:/AI_Traffic_System/backend/domain/entities/audit_event.py))

Immutable record of every significant action.

**Attributes**:
- `timestamp`, `actor`, `action`, `entity_type`, `entity_id`
- `description`: Human-readable summary
- `before_state`, `after_state`: JSON state capture
- `ip_address`, `session_id`, `metadata`: Context

**Business Rules**:
- Completely immutable (frozen dataclass)
- Append-only (no updates or deletes)
- Actor and description required

#### 5.1.2 Value Objects

**Location** ([`domain/value_objects/location.py`](file:///d:/AI_Traffic_System/backend/domain/value_objects/location.py))

Immutable geographic location.

**Attributes**:
- `latitude`: -90 to 90
- `longitude`: -180 to 180
- `address`: Human-readable string

**Validation**:
- Coordinates must be within valid ranges
- Address cannot be empty

**Methods**:
- `distance_to(other)`: Haversine formula distance calculation

**Why Immutable**: Prevents accidental mutation. If location changes, create a new Location object.

**Status Enums** ([`domain/value_objects/status.py`](file:///d:/AI_Traffic_System/backend/domain/value_objects/status.py))

- `IncidentStatus`: reported, assigned, responding, on_scene, resolved
- `ResourceStatus`: available, assigned, responding, on_scene, unavailable
- `IncidentType`: accident, fire, medical, hazard
- `Severity`: minor, moderate, severe, critical
- `ResourceType`: police, ambulance, fire

**Why Enums**: Type safety, IDE autocomplete, prevents typos, explicit valid values.

#### 5.1.3 State Machines

**Incident State Machine**:

```
REPORTED → ASSIGNED → RESPONDING → ON_SCENE → RESOLVED
```

**Valid Transitions**:
- REPORTED → ASSIGNED (resources allocated)
- ASSIGNED → RESPONDING (resources dispatched)
- RESPONDING → ON_SCENE (resources arrived)
- ON_SCENE → RESOLVED (incident completed)

**Invalid Transitions** (examples):
- ❌ REPORTED → RESOLVED (cannot skip states)
- ❌ ON_SCENE → RESPONDING (cannot go backwards)
- ❌ RESOLVED → anything (terminal state)

**Validation**: `IncidentStatus.validate_transition(from, to)` raises `ValueError` on invalid transitions.

**Resource State Machine**:

```
AVAILABLE ⇄ ASSIGNED → RESPONDING → ON_SCENE → AVAILABLE
     ↕
UNAVAILABLE
```

**Flexibility**: Resources can return to AVAILABLE from multiple states (assignment cancelled, incident resolved, etc.).

**Why Explicit State Machines**:
1. **Predictability**: Behavior is deterministic
2. **Auditability**: Every transition is logged
3. **Government Trust**: No "black box" logic
4. **Error Prevention**: Invalid states caught at domain level

#### 5.1.4 Invariants

**System-Wide Invariants**:
1. Every incident must progress through states in order
2. Only available resources can be assigned
3. Assignments must reference valid incident and resource
4. Every state change must create an audit event
5. All coordinates must be within Earth's valid ranges
6. Concurrent updates detected via optimistic locking

**Why Invariants Matter**: They are the "laws of physics" for the system. Violating an invariant means the system is in an invalid state, which could lead to incorrect emergency response.

### 5.2 Application Layer

**Philosophy**: The application layer orchestrates domain entities and repositories to fulfill use cases. It defines transaction boundaries and ensures audit events are created.

#### 5.2.1 Use Cases

**CreateIncidentUseCase** ([`application/use_cases/create_incident.py`](file:///d:/AI_Traffic_System/backend/application/use_cases/create_incident.py))

**Responsibility**: Create a new incident with audit logging.

**Flow**:
1. Validate input (type, severity, location)
2. Create Incident domain entity
3. Persist via IncidentRepository
4. Create AuditEvent
5. Return created incident

**No Business Logic**: Delegates validation to domain entity constructor.

**AssignResourcesUseCase** ([`application/use_cases/assign_resources.py`](file:///d:/AI_Traffic_System/backend/application/use_cases/assign_resources.py))

**Responsibility**: Automatically assign resources to an incident.

**Flow**:
1. Load incident from repository
2. Determine required resources (via AssignmentService)
3. Find nearest available resources (via AssignmentService)
4. For each resource:
   - Create Assignment entity
   - Update resource status to ASSIGNED
   - Persist assignment and resource
   - Create audit event
5. Update incident status to ASSIGNED
6. Generate human-readable explanation
7. Return assignments and explanation

**Orchestration**: Coordinates multiple repositories and domain entities.

**UpdateIncidentStatusUseCase** ([`application/use_cases/update_incident_status.py`](file:///d:/AI_Traffic_System/backend/application/use_cases/update_incident_status.py))

**Responsibility**: Update incident status with validation.

**Flow**:
1. Load incident
2. Validate transition (domain entity method)
3. Update status
4. Persist
5. Create audit event

#### 5.2.2 Domain Services

**AssignmentService** ([`application/services/assignment_service.py`](file:///d:/AI_Traffic_System/backend/application/services/assignment_service.py))

**Responsibility**: Encapsulate resource assignment logic.

**Resource Requirements Matrix**:
```python
(IncidentType.ACCIDENT, Severity.SEVERE) → {
    ResourceType.POLICE: 2,
    ResourceType.AMBULANCE: 2,
    ResourceType.FIRE: 0
}
```

**Methods**:
- `get_required_resources(type, severity)`: Lookup requirements
- `find_nearest_resources(available, location, count)`: Sort by distance
- `estimate_travel_time(distance_km)`: Calculate ETA
- `generate_assignment_explanation(...)`: Human-readable summary

**Why Domain Service**: This logic doesn't belong to a single entity (it involves incidents, resources, and assignments) but is still business logic.

### 5.3 Infrastructure Layer

**Philosophy**: The infrastructure layer handles external concerns (database, file system, external APIs). It implements interfaces defined by the application layer.

#### 5.3.1 Database Schema Philosophy

**Separation of Concerns**:
- **Domain Entities**: Pure Python dataclasses
- **Database Models**: SQLAlchemy ORM models

**Why Separate**:
- Domain entities can be tested without database
- Database schema can change without affecting domain
- Supports multiple persistence strategies (SQL, NoSQL, etc.)

**Mapping**: Repositories handle entity ↔ model conversion.

#### 5.3.2 Database Models

**IncidentModel** ([`infrastructure/database/models.py`](file:///d:/AI_Traffic_System/backend/infrastructure/database/models.py))

**Schema**:
```sql
CREATE TABLE incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_number TEXT UNIQUE NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('accident', 'fire', 'medical', 'hazard')),
    severity TEXT NOT NULL CHECK(severity IN ('minor', 'moderate', 'severe', 'critical')),
    status TEXT NOT NULL CHECK(status IN ('reported', 'assigned', 'responding', 'on_scene', 'resolved')),
    location_address TEXT NOT NULL,
    location_lat REAL NOT NULL CHECK(location_lat BETWEEN -90 AND 90),
    location_lon REAL NOT NULL CHECK(location_lon BETWEEN -180 AND 180),
    description TEXT NOT NULL,
    reported_by TEXT NOT NULL,
    reported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT NOT NULL,
    updated_by TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1
);
```

**Constraints**:
- Check constraints enforce enum values at database level
- Coordinate validation prevents invalid locations
- Unique constraint on incident_number
- Indexes on status, created_at for common queries

**Similar schemas** for ResourceModel, AssignmentModel, AuditEventModel.

#### 5.3.3 Repositories

**Repository Pattern**:
- **Interface**: Abstract base class defines contract ([`infrastructure/repositories/interfaces.py`](file:///d:/AI_Traffic_System/backend/infrastructure/repositories/interfaces.py))
- **Implementation**: Concrete class implements interface ([`infrastructure/repositories/incident_repository.py`](file:///d:/AI_Traffic_System/backend/infrastructure/repositories/incident_repository.py))

**Example - IIncidentRepository**:
```python
class IIncidentRepository(ABC):
    @abstractmethod
    def create(self, incident: Incident) -> Incident: pass
    
    @abstractmethod
    def get_by_id(self, incident_id: int) -> Optional[Incident]: pass
    
    @abstractmethod
    def update(self, incident: Incident) -> Incident: pass
    
    # ... other methods
```

**Why Repository Pattern**:
- Application layer doesn't know about database
- Easy to mock for testing
- Can swap implementations (SQL → NoSQL)
- Enforces single responsibility

**Optimistic Locking**:
```python
def update(self, incident: Incident) -> Incident:
    model = self.session.query(IncidentModel).filter(...).first()
    
    if model.version != incident.version - 1:
        raise ValueError("Concurrent modification detected")
    
    # Update model
    self.session.flush()
    return incident
```

**Why Optimistic Locking**: Prevents lost updates in concurrent scenarios without database-level locks.

#### 5.3.4 Configuration Strategy

**Pydantic Settings** ([`config/settings.py`](file:///d:/AI_Traffic_System/backend/config/settings.py))

**Environment-Based**:
```python
class Settings(BaseSettings):
    environment: str = "development"
    database_url: str = "sqlite:///./data/aitms_dev.db"
    cors_origins: list[str] = ["http://localhost:8080"]
    
    class Config:
        env_file = ".env"
```

**Benefits**:
- Type validation via Pydantic
- Environment variable override
- No hardcoded values
- Easy to test (inject test settings)

### 5.4 API Layer

**Philosophy**: The API layer is a thin HTTP boundary. It translates HTTP requests to use case requests, executes use cases, and translates domain entities to HTTP responses. **Zero business logic**.

#### 5.4.1 FastAPI Design

**Main Application** ([`main.py`](file:///d:/AI_Traffic_System/backend/main.py))

**Features**:
- CORS middleware for frontend integration
- Global exception handler for consistent errors
- Startup event initializes database
- Health check endpoint
- OpenAPI documentation at `/docs`

**Why FastAPI**:
- Automatic OpenAPI schema generation
- Pydantic integration (type safety)
- Async support (future scalability)
- Fast performance
- Active community

#### 5.4.2 Pydantic Schemas

**Separation from Domain**:
- **Domain Entities**: Business logic, state machines
- **API Schemas**: HTTP contracts, validation

**Example - IncidentCreateRequest** ([`api/schemas/incident_schemas.py`](file:///d:/AI_Traffic_System/backend/api/schemas/incident_schemas.py)):
```python
class IncidentCreateRequest(BaseModel):
    type: str
    severity: str
    location: LocationSchema
    description: str
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v.lower() not in ['accident', 'fire', 'medical', 'hazard']:
            raise ValueError("Invalid incident type")
        return v.lower()
```

**Why Separate Schemas**:
- API contracts can evolve independently
- Domain entities don't leak to API
- Versioning possible (v1, v2 schemas)

#### 5.4.3 Dependency Injection

**Container** ([`api/dependencies.py`](file:///d:/AI_Traffic_System/backend/api/dependencies.py))

**Pattern**:
```python
def get_create_incident_use_case(db: Session) -> CreateIncidentUseCase:
    incident_repo = get_incident_repository(db)
    audit_repo = get_audit_repository(db)
    return CreateIncidentUseCase(incident_repo, audit_repo)
```

**Usage in Routes**:
```python
@router.post("/incidents")
async def create_incident(
    request_data: IncidentCreateRequest,
    db: Session = Depends(get_db)
):
    use_case = get_create_incident_use_case(db)
    incident = use_case.execute(...)
    db.commit()
    return _map_incident_to_response(incident)
```

**Benefits**:
- Testable (inject mocks)
- Explicit dependencies
- Single responsibility (route doesn't construct use cases)

#### 5.4.4 Error Handling

**Consistent Error Responses**:
```python
{
    "error": "ValidationError",
    "message": "Invalid status transition from 'reported' to 'resolved'",
    "details": [...]
}
```

**Exception Mapping**:
- `ValueError` (domain) → 400 Bad Request
- `NotFoundError` → 404 Not Found
- `ConcurrentModificationError` → 409 Conflict
- Unhandled exceptions → 500 Internal Server Error (logged)

**Why Consistent**: Clients can reliably parse errors. Government auditors can understand failures.

#### 5.4.5 Auth Placeholders

**Current State**: Authentication is stubbed with `actor="System"`.

**Future Design**:
```python
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    # JWT validation
    # Role extraction
    return user

@router.post("/incidents")
async def create_incident(
    ...,
    current_user: User = Depends(get_current_user)
):
    use_case_request.actor = current_user.username
    # Role-based authorization checks
```

**Roles Planned**:
- `dispatcher`: Create incidents, assign resources
- `field_officer`: Update incident status, mark arrived/completed
- `admin`: Full access
- `auditor`: Read-only access to audit log

---

## 6. Audit & Compliance Model

### 6.1 Event Immutability

**Guarantee**: Once an audit event is created, it **cannot be modified or deleted**.

**Implementation**:
- Frozen dataclass (`@dataclass(frozen=True)`)
- Repository has no `update()` or `delete()` methods
- Database table has no UPDATE or DELETE operations

**Why**: Legal defensibility. If an audit log can be tampered with, it has no value in court or government review.

### 6.2 Traceability

**Every Audit Event Captures**:
- **Who**: Actor (username or "System")
- **What**: Action type (create, update, status_change, assign, etc.)
- **When**: Timestamp (UTC, ISO 8601)
- **Where**: Entity type and ID
- **Why**: Description (human-readable)
- **How**: Before/after state (JSON)

**Example Audit Trail for Incident**:
```
2026-01-31T10:15:00Z | System | create | incident | 1 | Created incident INC-0001
2026-01-31T10:15:02Z | System | status_change | incident | 1 | Status: reported → assigned
2026-01-31T10:20:00Z | System | status_change | incident | 1 | Status: assigned → responding
2026-01-31T10:30:00Z | FieldOfficer | status_change | incident | 1 | Status: responding → on_scene
2026-01-31T11:00:00Z | FieldOfficer | status_change | incident | 1 | Status: on_scene → resolved
```

### 6.3 Government Compliance Alignment

**Alignment with Government Standards**:
- **Transparency**: All actions are logged
- **Accountability**: Actor attribution on every event
- **Non-Repudiation**: Immutable log prevents denial
- **Retention**: Designed for 7+ year retention
- **Accessibility**: Query API for auditors

**Legal Defensibility**:
- In case of lawsuit: "Who decided to assign Resource X?"
  - Answer: Audit log shows System (auto-assignment) at timestamp T
- In case of delay: "Why was response slow?"
  - Answer: Audit log shows no available resources of required type
- In case of dispute: "Did dispatcher follow protocol?"
  - Answer: Audit log shows all state transitions followed state machine

### 6.4 Query Capabilities

**Audit API Endpoints** ([`api/routes/audit.py`](file:///d:/AI_Traffic_System/backend/api/routes/audit.py)):

- `GET /api/audit` - List all events (with filters)
- `GET /api/audit/{event_id}` - Get specific event
- `GET /api/audit/entity/{type}/{id}` - Get complete trail for entity

**Filters**:
- Entity type (incident, resource, assignment)
- Entity ID
- Actor
- Time range
- Action type

**Use Cases**:
- **Incident Timeline**: All events for incident #123
- **User Activity**: All actions by dispatcher@example.com
- **Compliance Report**: All events in January 2026
- **Forensic Analysis**: All status changes for resource POL-0001

---

## 7. Technology Stack

### 7.1 Backend

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| Language | Python | 3.12+ | Government familiarity, extensive libraries, type hints |
| Web Framework | FastAPI | 0.109.0 | Modern, fast, automatic OpenAPI docs, async support |
| ORM | SQLAlchemy | 2.0.25 | Industry standard, database-agnostic, mature |
| Migrations | Alembic | 1.13.1 | Standard for SQLAlchemy, version control for schema |
| Validation | Pydantic | 2.5.3 | Type safety, automatic validation, FastAPI integration |
| Server | Uvicorn | 0.27.0 | ASGI server, production-ready, fast |

### 7.2 Database

| Environment | Database | Justification |
|-------------|----------|---------------|
| Development | SQLite | Zero setup, file-based, perfect for local dev |
| Staging | PostgreSQL | Production-like, free tier available (Supabase, Neon) |
| Production | PostgreSQL | Enterprise-grade, ACID compliance, government trust |

**Migration Path**: SQLAlchemy abstracts database. Code works on both SQLite and PostgreSQL without changes.

### 7.3 Hosting Strategy

#### Free Tier (Phase-1, Phase-2)

**Backend**:
- **Render.com** (Free tier): 750 hours/month, auto-sleep after inactivity
- **Railway.app** (Free tier): $5 credit/month
- **Fly.io** (Free tier): 3 VMs, shared CPU

**Database**:
- **Supabase** (Free tier): 500MB PostgreSQL, unlimited API requests
- **Neon** (Free tier): 3GB storage, serverless PostgreSQL

**Total Cost**: $0/month initially

#### Paid Tier (Phase-3+)

**Backend**:
- **Render.com** (Starter): $7/month per service
- **AWS EC2** (t3.small): ~$15/month
- **Google Cloud Run**: Pay per request

**Database**:
- **Supabase** (Pro): $25/month (8GB, dedicated resources)
- **AWS RDS** (PostgreSQL): ~$30/month (db.t3.micro)

**Total Cost**: ~$50-100/month for national deployment

#### Enterprise (Government Contract)

**On-Premise Deployment**:
- Government data center
- Dedicated PostgreSQL server
- Load balancer + multiple app servers
- Full control, no vendor dependency

**Hybrid**:
- Cloud for public-facing API
- On-premise for sensitive data
- VPN connection between layers

### 7.4 Why Each Technology

**Python**:
- ✅ Government IT departments familiar with it
- ✅ Extensive ecosystem (data science, AI future)
- ✅ Readable code (government review)
- ❌ Slower than Go/Rust (acceptable for this use case)

**FastAPI**:
- ✅ Automatic API documentation (government review)
- ✅ Type safety (fewer bugs)
- ✅ Modern async support (future scalability)
- ❌ Younger than Flask/Django (acceptable, active development)

**SQLAlchemy**:
- ✅ Database-agnostic (SQLite → PostgreSQL)
- ✅ Mature, battle-tested
- ✅ ORM + raw SQL support
- ❌ Learning curve (acceptable, well-documented)

**PostgreSQL**:
- ✅ Government trust (used by many agencies)
- ✅ ACID compliance (data integrity)
- ✅ JSON support (flexible metadata)
- ❌ Requires server (acceptable, free tiers available)

### 7.5 Future Migration Paths

**If Requirements Change**:
- **Database**: SQLAlchemy supports MySQL, Oracle, SQL Server
- **Web Framework**: Domain/Application layers independent of FastAPI
- **Language**: Core logic could be ported to Go/Rust if performance critical
- **Deployment**: Containerized (Docker), can run anywhere

**No Re-Architecture Needed**: Clean architecture ensures business logic survives technology changes.

---

## 8. Phase-1B Plan: Verification & Readiness

**Objective**: Establish trust in the system through testing, observability, and deployment readiness. **No new features**.

### 8.1 Testing Strategy

#### Unit Tests (Domain Layer)

**Target**: 100% coverage of domain entities and value objects.

**Tests**:
- `test_incident.py`: State transitions, validation, business rules
- `test_resource.py`: Status management, location updates
- `test_assignment.py`: Lifecycle tracking, time calculations
- `test_audit_event.py`: Immutability, change summary generation
- `test_location.py`: Coordinate validation, distance calculation
- `test_status.py`: State machine validation

**Why 100%**: Domain is the heart. If domain is wrong, everything is wrong.

#### Integration Tests (Repositories)

**Target**: All repository methods tested with real database.

**Tests**:
- `test_incident_repository.py`: CRUD operations, optimistic locking
- `test_resource_repository.py`: Filtering, counting
- `test_assignment_repository.py`: Queries by incident/resource
- `test_audit_event_repository.py`: Append-only behavior, queries

**Why Integration**: Ensures entity ↔ model mapping is correct.

#### Use Case Tests (Application Layer)

**Target**: All use cases tested with mocked repositories.

**Tests**:
- `test_create_incident_use_case.py`: Incident creation, audit logging
- `test_assign_resources_use_case.py`: Resource assignment logic, explanations
- `test_update_incident_status_use_case.py`: Status transitions, validation

**Why Mocked**: Use cases should work without database. Tests are fast.

#### API Contract Tests (API Layer)

**Target**: All endpoints tested with test database.

**Tests**:
- `test_incident_routes.py`: POST, GET, PATCH endpoints
- `test_resource_routes.py`: CRUD operations
- `test_assignment_routes.py`: Auto-assignment, lifecycle updates
- `test_audit_routes.py`: Query filters, pagination

**Why Contract**: Ensures API schemas match domain entities.

### 8.2 Observability

#### Structured Logging

**Implementation**:
```python
import logging
import json

logger = logging.getLogger(__name__)

logger.info(json.dumps({
    "event": "incident_created",
    "incident_id": incident.id,
    "incident_number": incident.incident_number,
    "actor": "System",
    "timestamp": datetime.utcnow().isoformat()
}))
```

**Benefits**:
- Machine-parseable logs
- Easy to aggregate (CloudWatch, Datadog)
- Searchable by fields

#### Health Checks

**Endpoints**:
- `GET /health` - Basic liveness check
- `GET /health/db` - Database connectivity check
- `GET /health/ready` - Readiness check (all dependencies healthy)

**Why**: Load balancers need health checks. Kubernetes needs readiness probes.

#### Metrics (Future)

**Planned**:
- Request count, latency (per endpoint)
- Database query time
- Incident creation rate
- Resource utilization
- Error rate

**Tools**: Prometheus + Grafana

### 8.3 Environment Configuration

**Environments**:
1. **Development**: Local SQLite, debug logging
2. **Staging**: PostgreSQL (free tier), info logging
3. **Production**: PostgreSQL (paid tier), warning logging

**Configuration Files**:
- `.env.development`
- `.env.staging`
- `.env.production`

**Secrets Management**:
- Development: `.env` file (gitignored)
- Staging/Production: Environment variables (Render, AWS Secrets Manager)

### 8.4 Deployment Readiness

#### Docker Containerization

**Dockerfile**:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Benefits**:
- Consistent environment (dev = prod)
- Easy deployment (Render, AWS ECS, Kubernetes)
- Isolated dependencies

#### Database Migrations

**Alembic Setup**:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

**Why**: Version control for database schema. Rollback support.

#### CI/CD Pipeline (Future)

**GitHub Actions**:
1. Run tests on every commit
2. Build Docker image
3. Deploy to staging on merge to `main`
4. Manual approval for production deploy

**Why**: Automated testing prevents regressions. Automated deployment reduces human error.

---

## 9. Hosting & Deployment Strategy

### 9.1 Free-Tier Hosting (Current)

**Backend Deployment**:
1. Push code to GitHub
2. Connect Render.com to repository
3. Configure environment variables
4. Auto-deploy on push to `main`

**Database Setup**:
1. Create Supabase project
2. Get connection string
3. Set `DATABASE_URL` environment variable
4. Run Alembic migrations

**Total Time**: ~30 minutes  
**Total Cost**: $0/month

### 9.2 Paid Cloud Readiness

**When to Upgrade**:
- Free tier limits exceeded (traffic, storage)
- Need guaranteed uptime (no auto-sleep)
- Need dedicated resources (faster response)

**Migration Path**:
1. Upgrade Render.com to Starter ($7/month)
2. Upgrade Supabase to Pro ($25/month)
3. Enable auto-scaling if needed

**Zero Re-Architecture**: Same code, same database schema. Just change environment variables.

### 9.3 Environment Separation

**Development**:
- Local machine
- SQLite database
- Debug logging
- Hot reload enabled

**Staging**:
- Render.com (free tier)
- Supabase (free tier)
- Info logging
- Mirrors production config

**Production**:
- Render.com (paid tier) or AWS
- Supabase (pro tier) or RDS
- Warning logging
- Monitoring enabled

**Why Staging**: Test deployments before production. Catch environment-specific bugs.

---

## 10. Security & Future Hardening

**Note**: This section describes planned security features. Phase-1A has authentication stubbed.

### 10.1 Authentication & Authorization (Planned)

#### JWT-Based Authentication

**Flow**:
1. User logs in with username/password
2. Server validates credentials
3. Server issues JWT token (expires in 1 hour)
4. Client includes token in `Authorization: Bearer <token>` header
5. Server validates token on each request

**Implementation**:
```python
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    user = get_user_by_username(payload["sub"])
    return user
```

#### Role-Based Access Control (RBAC)

**Roles**:
- `dispatcher`: Create incidents, assign resources
- `field_officer`: Update incident status, mark arrived/completed
- `admin`: Full CRUD access
- `auditor`: Read-only access to audit log

**Enforcement**:
```python
def require_role(required_role: str):
    def decorator(func):
        async def wrapper(..., current_user: User = Depends(get_current_user)):
            if current_user.role != required_role:
                raise HTTPException(403, "Insufficient permissions")
            return await func(...)
        return wrapper
    return decorator

@router.post("/incidents")
@require_role("dispatcher")
async def create_incident(...):
    ...
```

### 10.2 Data Protection

**At Rest**:
- Database encryption (PostgreSQL supports TLS)
- Encrypted backups

**In Transit**:
- HTTPS only (TLS 1.3)
- No HTTP fallback

**Sensitive Data**:
- Passwords hashed (bcrypt, cost factor 12)
- JWT secrets in environment variables (not in code)
- No PII in logs (unless required by regulation)

### 10.3 Access Control Evolution

**Phase-1B**: Basic authentication (username/password)  
**Phase-2**: Role-based access control (RBAC)  
**Phase-3**: Multi-factor authentication (MFA)  
**Phase-4**: Single sign-on (SSO) for government integration

---

## 11. Roadmap Beyond Phase-1

### 11.1 Phase-1C: Production Hardening

**Objective**: Make the system production-ready for government deployment.

**Deliverables**:
- Full test coverage (unit, integration, E2E)
- Performance testing (load testing, stress testing)
- Security audit (penetration testing)
- Documentation (deployment guide, user manual)
- Training materials (for dispatchers, field officers)

**Timeline**: 2-3 weeks

### 11.2 Phase-2: UI & Field Operations

**Objective**: Build user interfaces for dispatchers and field officers.

**Features**:
- **Dispatcher Dashboard**: Create incidents, view real-time status, assign resources manually
- **Field Officer Mobile App**: Update incident status, mark arrived/completed, view assignments
- **Map View**: Visualize incidents and resources on map (Google Maps / OpenStreetMap)
- **Real-Time Updates**: WebSocket for live status updates

**Technology**:
- Frontend: React + TypeScript
- Mobile: React Native or Progressive Web App (PWA)
- Real-Time: WebSocket (FastAPI supports it)

**Timeline**: 4-6 weeks

### 11.3 Phase-3: AI & Traffic Systems

**Objective**: Add predictive capabilities and traffic management.

**Features**:
- **Predictive Resource Allocation**: ML model predicts incident hotspots, pre-positions resources
- **Traffic Flow Optimization**: Integrate with traffic signals, suggest route diversions
- **Incident Prediction**: Analyze historical data to predict high-risk times/locations
- **Natural Language Incident Reporting**: Voice-to-text incident creation

**Technology**:
- ML: TensorFlow / PyTorch
- Traffic Integration: MQTT for traffic signal control
- NLP: OpenAI API or local model (Whisper)

**Timeline**: 8-12 weeks

### 11.4 National Scale Vision

**Objective**: Deploy nationwide with multi-agency coordination.

**Features**:
- **Multi-City Support**: Separate databases per city, federated queries
- **Inter-Agency Coordination**: Police, ambulance, fire, hospital, traffic all integrated
- **National Dashboard**: Government oversight of all cities
- **Data Analytics**: National-level insights, policy recommendations
- **Public API**: Third-party integrations (news media, insurance companies)

**Challenges**:
- Data sovereignty (each city owns its data)
- Network reliability (rural areas)
- Training (thousands of users)
- Governance (who has access to what)

**Timeline**: 6-12 months

---

## 12. Engineering Standards & Non-Negotiables

### 12.1 No Shortcuts

**Principle**: Every feature must meet quality bar before merging.

**Quality Bar**:
- ✅ Tests written and passing
- ✅ Code reviewed by at least one other engineer
- ✅ Documentation updated
- ✅ No linting errors
- ✅ Performance acceptable (sub-second response times)

**Why**: Government systems must be reliable. Shortcuts create technical debt that becomes impossible to fix later.

### 12.2 Test Coverage Expectations

**Minimum Coverage**:
- Domain layer: 100%
- Application layer: 100%
- Infrastructure layer: 80% (integration tests)
- API layer: 80% (contract tests)

**Why 100% for Domain/Application**: These layers contain business logic. If they're wrong, the system is wrong.

**Why 80% for Infrastructure/API**: Some code is hard to test (database connection failures, network errors). Focus on happy path and common errors.

### 12.3 Audit Guarantees

**Non-Negotiable**:
- Every state change creates an audit event
- Audit events are immutable
- Audit log is append-only
- Audit events include before/after state

**Enforcement**:
- Code review checks for audit event creation
- Integration tests verify audit events are persisted
- Repository pattern prevents direct database access (bypassing audit)

**Why**: Audit trail is the foundation of government trust. Without it, the system is worthless.

### 12.4 Review Discipline

**Code Review Requirements**:
- At least one approval before merge
- No self-merging
- Reviewer must understand the change (not rubber-stamping)
- Reviewer checks for business logic in API layer (forbidden)

**Architecture Review**:
- Major changes (new layer, new external dependency) require architecture review
- Architecture review includes:
  - Why is this change needed?
  - What alternatives were considered?
  - What are the long-term implications?

**Why**: Two pairs of eyes catch more bugs. Architecture reviews prevent accidental complexity.

---

## 13. Conclusion

### 13.1 Current State

**Phase-1A Complete**:
- ✅ Domain layer with business logic
- ✅ Application layer with use cases
- ✅ Infrastructure layer with repositories
- ✅ API layer with thin orchestration
- ✅ Comprehensive documentation
- ✅ Clean git history

**Ready For**:
- Phase-1B: Testing and verification
- Government technical review
- Deployment to free-tier hosting

### 13.2 Why This Approach Works

**For Government**:
- Auditable (every action logged)
- Explainable (deterministic behavior)
- Reviewable (clean architecture, readable code)
- Affordable (free-tier start, no vendor lock-in)

**For Engineers**:
- Maintainable (separation of concerns)
- Testable (dependency injection, mocked repositories)
- Scalable (clean architecture supports growth)
- Documented (architecture decisions explained)

**For Citizens**:
- Faster emergency response (automated resource allocation)
- Transparent (audit log can be made public)
- Accountable (clear responsibility for delays)

### 13.3 Next Steps

1. **Phase-1B Execution**: Create `phase-1b-verification` branch, implement tests
2. **Government Review**: Present this document to government IT departments
3. **Deployment**: Deploy to free-tier hosting (Render + Supabase)
4. **Pilot**: Test with one city (Kathmandu) for 1-2 months
5. **Iterate**: Fix bugs, improve based on feedback
6. **Scale**: Expand to other cities

### 13.4 Long-Term Vision

**Year 1**: Emergency response coordination (Phase-1, Phase-2)  
**Year 2**: Traffic management integration (Phase-3)  
**Year 3**: National deployment, multi-agency coordination  
**Year 5**: AI-powered prediction, policy recommendations

**Ultimate Goal**: A national-scale, AI-assisted traffic and emergency management system that saves lives, reduces congestion, and serves as a model for other developing nations.

---

## Appendix A: File Structure

```
backend/
├── domain/
│   ├── entities/
│   │   ├── incident.py
│   │   ├── resource.py
│   │   ├── assignment.py
│   │   └── audit_event.py
│   └── value_objects/
│       ├── location.py
│       └── status.py
├── application/
│   ├── services/
│   │   └── assignment_service.py
│   └── use_cases/
│       ├── create_incident.py
│       ├── assign_resources.py
│       └── update_incident_status.py
├── infrastructure/
│   ├── database/
│   │   ├── database.py
│   │   └── models.py
│   └── repositories/
│       ├── interfaces.py
│       ├── incident_repository.py
│       ├── resource_repository.py
│       ├── assignment_repository.py
│       └── audit_event_repository.py
├── api/
│   ├── routes/
│   │   ├── incidents.py
│   │   ├── resources.py
│   │   ├── assignments.py
│   │   └── audit.py
│   ├── schemas/
│   │   ├── incident_schemas.py
│   │   ├── resource_schemas.py
│   │   ├── assignment_schemas.py
│   │   ├── audit_schemas.py
│   │   └── common_schemas.py
│   └── dependencies.py
├── config/
│   └── settings.py
├── main.py
└── requirements.txt
```

---

## Appendix B: Key Metrics

| Metric | Value |
|--------|-------|
| Total Python Files | 42 |
| Total Lines of Code | ~4,250 |
| Domain Entities | 4 |
| Value Objects | 2 |
| Use Cases | 3 |
| Repositories | 4 |
| API Endpoints | 15+ |
| Git Commits | 5 |
| Test Coverage | 0% (Phase-1B target: 90%+) |

---

## Appendix C: Contact & Support

**Project Lead**: Walsong Group  
**Repository**: [GitHub - AI_Traffic_System](https://github.com/sangambaral17/AI_TRAFFIC_SYSTEM)  
**Documentation**: `/docs/system-architecture.md`  
**Issues**: GitHub Issues  
**Deployment**: Render.com + Supabase (free tier)

---

**END OF DOCUMENT**

*This document is a living artifact. It will be updated as the system evolves. All changes should be committed to version control with clear commit messages.*
