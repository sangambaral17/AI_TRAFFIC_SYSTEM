# Domain Model - Phase-1A

## Overview

The Phase-1A domain model represents the core business concepts of the emergency response coordination system. It follows Domain-Driven Design principles with rich entities, immutable value objects, and explicit business rules.

## Core Entities

### Incident

Represents an emergency event requiring response coordination.

**Attributes:**
- `id`: Database identifier
- `incident_number`: Business identifier (e.g., INC-0001)
- `type`: IncidentType enum (accident, fire, medical, hazard)
- `severity`: Severity enum (minor, moderate, severe, critical)
- `status`: IncidentStatus enum (reported, assigned, responding, on_scene, resolved)
- `location`: Location value object
- `description`: Text description
- `reported_by`: Who reported the incident
- `reported_at`, `resolved_at`: Lifecycle timestamps
- `created_at`, `updated_at`, `created_by`, `updated_by`: Audit fields
- `version`: Optimistic locking version

**Business Rules:**
- Status transitions must follow defined state machine
- Cannot resolve incident without going through intermediate states
- Location and description are required
- Timestamps are immutable once set

**Key Methods:**
- `transition_to(new_status)`: Validate and execute status transition
- `mark_as_assigned()`, `mark_as_responding()`, etc.: Convenience methods
- `is_active()`, `is_resolved()`: Status queries
- `requires_resources()`: Check if needs assignment

---

### Resource

Represents an emergency response unit (police, ambulance, fire truck).

**Attributes:**
- `id`: Database identifier
- `resource_number`: Business identifier (e.g., POL-0001)
- `type`: ResourceType enum (police, ambulance, fire)
- `name`: Resource name
- `status`: ResourceStatus enum (available, assigned, responding, on_scene, unavailable)
- `station_location`: Home base Location
- `current_location`: Current position Location
- `capabilities`: Optional capabilities description
- `contact_number`: Optional contact
- `created_at`, `updated_at`, `created_by`, `updated_by`: Audit fields
- `version`: Optimistic locking version

**Business Rules:**
- Can only be assigned if status is "available"
- Status transitions must follow defined state machine
- Returns to station location when becoming available
- Location coordinates must be valid

**Key Methods:**
- `assign()`: Mark as assigned (validates availability)
- `mark_responding()`, `mark_on_scene()`, `mark_available()`: Status updates
- `update_location(new_location)`: Update current position
- `is_available()`, `is_active()`: Status queries
- `distance_to(location)`: Calculate distance to location

---

### Assignment

Links a resource to an incident, tracking the response lifecycle.

**Attributes:**
- `id`: Database identifier
- `incident_id`: Foreign key to incident
- `resource_id`: Foreign key to resource
- `assigned_at`: When assignment was created
- `arrived_at`: When resource arrived at scene
- `completed_at`: When assignment was completed
- `distance_km`: Distance from resource to incident
- `estimated_time_min`: Estimated travel time
- `actual_time_min`: Actual travel time (calculated)
- `created_by`, `updated_by`: Audit fields
- `version`: Optimistic locking version

**Business Rules:**
- Must have both incident_id and resource_id
- Cannot mark arrived before assignment
- Cannot mark completed before arrival
- Actual time calculated automatically on arrival

**Key Methods:**
- `mark_arrived()`: Record arrival at scene
- `mark_completed()`: Complete the assignment
- `is_active()`, `is_completed()`, `has_arrived()`: Status queries
- `is_en_route()`: Check if traveling to scene
- `get_response_time_minutes()`: Get actual response time

---

### AuditEvent

Immutable record of every significant action in the system.

**Attributes:**
- `id`: Database identifier
- `timestamp`: When action occurred (UTC)
- `actor`: Who performed the action
- `action`: AuditAction enum (create, update, delete, status_change, assign, etc.)
- `entity_type`: EntityType enum (incident, resource, assignment, user)
- `entity_id`: ID of affected entity
- `description`: Human-readable description
- `before_state`: State before action (JSON)
- `after_state`: State after action (JSON)
- `ip_address`: Optional IP address
- `session_id`: Optional session identifier
- `metadata`: Optional additional data (JSON)

**Business Rules:**
- Completely immutable (frozen dataclass)
- Append-only (no updates or deletes)
- Actor and description are required
- Timestamp defaults to UTC now

**Key Methods:**
- `get_change_summary()`: Generate human-readable change summary

---

## Value Objects

### Location

Immutable geographic location.

**Attributes:**
- `latitude`: Decimal degrees (-90 to 90)
- `longitude`: Decimal degrees (-180 to 180)
- `address`: Human-readable address

**Validation:**
- Coordinates must be within valid ranges
- Address cannot be empty

**Methods:**
- `distance_to(other)`: Calculate distance using Haversine formula

---

### Status Enums

#### IncidentStatus
- `REPORTED`: Initial state
- `ASSIGNED`: Resources allocated
- `RESPONDING`: Resources en route
- `ON_SCENE`: Resources arrived
- `RESOLVED`: Incident completed

#### ResourceStatus
- `AVAILABLE`: Ready for assignment
- `ASSIGNED`: Allocated to incident
- `RESPONDING`: En route to incident
- `ON_SCENE`: At incident location
- `UNAVAILABLE`: Out of service

#### IncidentType
- `ACCIDENT`: Traffic accident
- `FIRE`: Fire emergency
- `MEDICAL`: Medical emergency
- `HAZARD`: Road hazard

#### Severity
- `MINOR`: Low severity
- `MODERATE`: Medium severity
- `SEVERE`: High severity
- `CRITICAL`: Highest severity

#### ResourceType
- `POLICE`: Police unit
- `AMBULANCE`: Ambulance
- `FIRE`: Fire truck

---

## Domain Relationships

```
Incident (1) ──< (N) Assignment (N) >── (1) Resource
    │                                        │
    │                                        │
    └─── Location                            └─── Location (station)
                                             └─── Location (current)

AuditEvent ──> Entity (Incident/Resource/Assignment)
```

## Invariants

1. **Incident Lifecycle**: Every incident must progress through states in order
2. **Resource Availability**: Only available resources can be assigned
3. **Assignment Integrity**: Assignment must reference valid incident and resource
4. **Audit Completeness**: Every state change must create an audit event
5. **Location Validity**: All coordinates must be within Earth's valid ranges
6. **Optimistic Locking**: Concurrent updates detected via version field

## Design Decisions

### Why Rich Domain Entities?

Domain entities contain business logic rather than being anemic data containers. This ensures:
- Business rules are enforced at the domain level
- Validation happens before persistence
- State transitions are explicit and validated
- Code is self-documenting

### Why Immutable Value Objects?

Value objects like `Location` and status enums are immutable to ensure:
- Thread safety
- Predictable behavior
- No accidental mutations
- Clear equality semantics

### Why Separate Audit Entity?

`AuditEvent` is separate from other entities because:
- Audit log is append-only
- Different lifecycle from business entities
- Supports compliance and forensics
- Can be queried independently

### Why Optimistic Locking?

Version fields enable optimistic locking to:
- Detect concurrent modifications
- Prevent lost updates
- Avoid database-level locks
- Support distributed systems
