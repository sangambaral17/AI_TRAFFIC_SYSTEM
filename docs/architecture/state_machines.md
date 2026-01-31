# State Machines - Phase-1A

## Overview

All entities in the system follow explicit state machines with validated transitions. This ensures predictable behavior, prevents invalid states, and provides clear audit trails.

## Incident State Machine

### States

```
┌──────────┐
│ REPORTED │ (Initial state)
└────┬─────┘
     │
     ▼
┌──────────┐
│ ASSIGNED │ (Resources allocated)
└────┬─────┘
     │
     ▼
┌────────────┐
│ RESPONDING │ (Resources en route)
└─────┬──────┘
      │
      ▼
┌──────────┐
│ ON_SCENE │ (Resources arrived)
└────┬─────┘
     │
     ▼
┌──────────┐
│ RESOLVED │ (Terminal state)
└──────────┘
```

### Valid Transitions

| From State | To State(s) |
|-----------|-------------|
| REPORTED | ASSIGNED |
| ASSIGNED | RESPONDING |
| RESPONDING | ON_SCENE |
| ON_SCENE | RESOLVED |
| RESOLVED | *(none - terminal)* |

### Business Rules

1. **Sequential Progression**: Incidents must progress through states in order
2. **No Skipping**: Cannot jump from REPORTED to ON_SCENE
3. **No Regression**: Cannot go backwards (e.g., ON_SCENE → RESPONDING)
4. **Terminal State**: RESOLVED is final, no transitions allowed
5. **Assignment Required**: Cannot transition from REPORTED without resource assignment

### Validation

```python
# Example: Attempting invalid transition
incident.status = IncidentStatus.REPORTED
incident.transition_to(IncidentStatus.RESOLVED)
# Raises: ValueError("Invalid status transition from 'reported' to 'resolved'. 
#                     Valid next statuses: assigned")
```

### Timestamps

- `reported_at`: Set when incident created
- `resolved_at`: Set when transitioning to RESOLVED
- `updated_at`: Updated on every transition

---

## Resource State Machine

### States

```
                    ┌─────────────┐
              ┌────▶│ UNAVAILABLE │◀────┐
              │     └─────────────┘     │
              │                         │
         ┌────┴─────┐              ┌────┴─────┐
         │ AVAILABLE│              │ ON_SCENE │
         └────┬─────┘              └────▲─────┘
              │                         │
              ▼                         │
         ┌─────────┐              ┌─────┴──────┐
         │ASSIGNED │─────────────▶│ RESPONDING │
         └─────────┘              └────────────┘
```

### Valid Transitions

| From State | To State(s) |
|-----------|-------------|
| AVAILABLE | ASSIGNED, UNAVAILABLE |
| ASSIGNED | RESPONDING, AVAILABLE |
| RESPONDING | ON_SCENE, AVAILABLE |
| ON_SCENE | AVAILABLE, UNAVAILABLE |
| UNAVAILABLE | AVAILABLE |

### Business Rules

1. **Assignment Gate**: Only AVAILABLE resources can be assigned
2. **Flexible Return**: Can return to AVAILABLE from multiple states
3. **Maintenance Mode**: UNAVAILABLE for out-of-service resources
4. **Location Reset**: Returning to AVAILABLE resets location to station

### Validation

```python
# Example: Attempting to assign unavailable resource
resource.status = ResourceStatus.UNAVAILABLE
resource.assign()
# Raises: ValueError("Cannot assign resource POL-0001: 
#                     current status is unavailable, must be available")
```

### Location Tracking

- `station_location`: Never changes (home base)
- `current_location`: Updated as resource moves
- When transitioning to AVAILABLE: `current_location = station_location`

---

## Assignment Lifecycle

### States (Implicit)

```
┌──────────┐
│ ASSIGNED │ (created, not yet arrived)
└────┬─────┘
     │
     ▼
┌─────────┐
│ ARRIVED │ (at scene, not completed)
└────┬────┘
     │
     ▼
┌───────────┐
│ COMPLETED │ (terminal)
└───────────┘
```

### Valid Transitions

| From State | To State(s) |
|-----------|-------------|
| ASSIGNED | ARRIVED |
| ARRIVED | COMPLETED |
| COMPLETED | *(none - terminal)* |

### Business Rules

1. **Sequential Only**: Must arrive before completing
2. **No Completion Without Arrival**: Cannot complete if not arrived
3. **Time Tracking**: Actual time calculated on arrival
4. **Immutable History**: Cannot un-arrive or un-complete

### Validation

```python
# Example: Attempting to complete before arrival
assignment.arrived_at = None
assignment.mark_completed()
# Raises: ValueError("Cannot complete assignment before arrival")
```

### Metrics

- `assigned_at`: When assignment created
- `arrived_at`: When `mark_arrived()` called
- `completed_at`: When `mark_completed()` called
- `actual_time_min`: Calculated as `(arrived_at - assigned_at)` in minutes

---

## Coordinated State Changes

### Incident + Resource Assignment

When assigning resources to an incident:

1. **Incident**: REPORTED → ASSIGNED
2. **Resource**: AVAILABLE → ASSIGNED
3. **Assignment**: Created with ASSIGNED state

```python
# Coordinated transition
incident.mark_as_assigned()        # REPORTED → ASSIGNED
resource.assign()                   # AVAILABLE → ASSIGNED
assignment = Assignment(...)        # New assignment created
```

### Resource Dispatch

When resource begins responding:

1. **Incident**: ASSIGNED → RESPONDING
2. **Resource**: ASSIGNED → RESPONDING

### Resource Arrival

When resource arrives at scene:

1. **Incident**: RESPONDING → ON_SCENE
2. **Resource**: RESPONDING → ON_SCENE
3. **Assignment**: ASSIGNED → ARRIVED

### Incident Resolution

When incident is resolved:

1. **Incident**: ON_SCENE → RESOLVED
2. **Resource**: ON_SCENE → AVAILABLE (returns to station)
3. **Assignment**: ARRIVED → COMPLETED

---

## State Transition Audit

Every state transition creates an `AuditEvent`:

```python
AuditEvent(
    actor="Dispatcher",
    action=AuditAction.STATUS_CHANGE,
    entity_type=EntityType.INCIDENT,
    entity_id=incident.id,
    description="Incident INC-0001 status changed from reported to assigned",
    before_state={"status": "reported"},
    after_state={"status": "assigned"}
)
```

---

## Error Handling

### Invalid Transition Attempt

```python
try:
    incident.transition_to(IncidentStatus.RESOLVED)
except ValueError as e:
    # Log error
    # Return 400 Bad Request to API caller
    # Audit the failed attempt
```

### Concurrent Modification

```python
try:
    incident_repository.update(incident)
except ValueError as e:
    # Optimistic locking failure
    # Reload incident and retry
    # Or return 409 Conflict to API caller
```

---

## Design Rationale

### Why Explicit State Machines?

1. **Predictability**: Behavior is deterministic and documented
2. **Validation**: Invalid transitions caught at domain level
3. **Auditability**: Every transition is logged
4. **Government Trust**: Clear, explainable logic (no "black box")

### Why No Backward Transitions?

1. **Audit Integrity**: History should be append-only
2. **Simplicity**: Easier to reason about
3. **Real-World Model**: Emergency response is forward-progressing

### Why Terminal States?

1. **Data Integrity**: Resolved incidents shouldn't change
2. **Reporting**: Clear distinction between active and historical
3. **Performance**: Can archive resolved incidents

---

## Future Enhancements

### Potential Additions (Out of Scope for Phase-1A)

- **Incident Cancellation**: REPORTED → CANCELLED
- **Resource Reassignment**: ASSIGNED → AVAILABLE → ASSIGNED (different incident)
- **Partial Resolution**: ON_SCENE → PARTIALLY_RESOLVED → RESOLVED
- **Escalation**: Any state → ESCALATED (severity increase)

These would require:
- Updated state machine diagrams
- New validation rules
- Additional audit events
- API changes
