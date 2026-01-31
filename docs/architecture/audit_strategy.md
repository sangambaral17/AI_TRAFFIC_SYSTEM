# Audit Strategy - Phase-1A

## Overview

The Phase-1A system implements a comprehensive, immutable audit trail for complete traceability of all actions. This is critical for government deployment, compliance, and forensic analysis.

## Audit Principles

### 1. Append-Only

- Audit events are **never modified or deleted**
- Once created, an audit event is immutable
- Provides tamper-evident history

### 2. Complete Coverage

Every significant action creates an audit event:
- Entity creation
- Entity updates
- Status transitions
- Resource assignments
- Failed operations (optional)

### 3. Explainable

- Human-readable descriptions
- Before/after state capture
- Actor identification
- Contextual metadata

### 4. Queryable

- Filter by entity type, entity ID, actor, time range
- Support compliance reporting
- Enable forensic investigation

---

## Audit Event Structure

### Core Fields

```python
@dataclass(frozen=True)
class AuditEvent:
    id: Optional[int]
    timestamp: datetime              # UTC, immutable
    actor: str                       # Who performed the action
    action: AuditAction             # What type of action
    entity_type: EntityType         # What was affected
    entity_id: Optional[int]        # Which specific entity
    description: str                # Human-readable summary
    before_state: Optional[Dict]    # State before action
    after_state: Optional[Dict]     # State after action
    ip_address: Optional[str]       # Network context
    session_id: Optional[str]       # Session context
    metadata: Optional[Dict]        # Additional data
```

### Action Types

```python
class AuditAction(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    STATUS_CHANGE = "status_change"
    ASSIGN = "assign"
    UNASSIGN = "unassign"
    ARRIVE = "arrive"
    COMPLETE = "complete"
```

### Entity Types

```python
class EntityType(str, Enum):
    INCIDENT = "incident"
    RESOURCE = "resource"
    ASSIGNMENT = "assignment"
    USER = "user"
```

---

## What Gets Audited

### Incident Lifecycle

| Action | Audit Event |
|--------|-------------|
| Create incident | `CREATE` with incident details in `after_state` |
| Update description | `UPDATE` with before/after description |
| Status change | `STATUS_CHANGE` with before/after status |
| Resolve incident | `STATUS_CHANGE` to RESOLVED |

**Example:**
```python
AuditEvent(
    actor="Dispatcher",
    action=AuditAction.CREATE,
    entity_type=EntityType.INCIDENT,
    entity_id=1,
    description="Created incident INC-0001: accident (severe)",
    after_state={
        "incident_number": "INC-0001",
        "type": "accident",
        "severity": "severe",
        "status": "reported",
        "location": "Ring Road, Koteshwor"
    },
    ip_address="192.168.1.100"
)
```

### Resource Management

| Action | Audit Event |
|--------|-------------|
| Create resource | `CREATE` with resource details |
| Update location | `UPDATE` with before/after location |
| Status change | `STATUS_CHANGE` with before/after status |
| Assign to incident | `ASSIGN` (via Assignment entity) |

### Assignment Tracking

| Action | Audit Event |
|--------|-------------|
| Create assignment | `ASSIGN` with incident/resource IDs, distance, ETA |
| Resource arrives | `ARRIVE` with arrival timestamp |
| Complete assignment | `COMPLETE` with completion timestamp |

**Example:**
```python
AuditEvent(
    actor="System",
    action=AuditAction.ASSIGN,
    entity_type=EntityType.ASSIGNMENT,
    entity_id=5,
    description="Assigned Kathmandu Police Unit 1 (POL-0001) to incident INC-0001",
    after_state={
        "incident_id": 1,
        "resource_id": 3,
        "distance_km": 2.5,
        "estimated_time_min": 10
    }
)
```

---

## Implementation Details

### Repository Pattern

```python
class IAuditEventRepository(ABC):
    @abstractmethod
    def create(self, event: AuditEvent) -> AuditEvent:
        """Append-only: create new audit event."""
        pass
    
    # NO update() or delete() methods - immutable!
    
    @abstractmethod
    def get_all(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AuditEvent]:
        """Query audit events with filters."""
        pass
```

### Database Schema

```sql
CREATE TABLE audit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actor VARCHAR(100) NOT NULL,
    action VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER,
    description TEXT NOT NULL,
    before_state JSON,
    after_state JSON,
    ip_address VARCHAR(50),
    session_id VARCHAR(100),
    metadata JSON,
    
    -- Indexes for common queries
    INDEX idx_audit_entity (entity_type, entity_id, timestamp),
    INDEX idx_audit_actor_timestamp (actor, timestamp),
    INDEX idx_audit_timestamp (timestamp)
);
```

### Use Case Integration

Every use case creates audit events:

```python
class CreateIncidentUseCase:
    def execute(self, request):
        # 1. Create incident
        incident = self.incident_repository.create(incident)
        
        # 2. Create audit event
        audit_event = AuditEvent(
            actor=request.actor,
            action=AuditAction.CREATE,
            entity_type=EntityType.INCIDENT,
            entity_id=incident.id,
            description=f"Created incident {incident.incident_number}",
            after_state={...},
            ip_address=request.ip_address
        )
        self.audit_repository.create(audit_event)
        
        return incident
```

---

## Query Capabilities

### By Entity

Get all actions on a specific incident:

```python
events = audit_repository.get_all(
    entity_type="incident",
    entity_id=1
)
```

### By Actor

Get all actions by a specific user:

```python
events = audit_repository.get_all(
    actor="Dispatcher"
)
```

### By Time Range

Get all actions in a time period:

```python
events = audit_repository.get_all(
    start_time=datetime(2026, 1, 1),
    end_time=datetime(2026, 1, 31)
)
```

### Combined Filters

```python
events = audit_repository.get_all(
    entity_type="incident",
    entity_id=1,
    action="status_change",
    start_time=yesterday,
    end_time=now
)
```

---

## Compliance & Reporting

### Incident Timeline

Generate complete timeline for an incident:

```python
events = audit_repository.get_all(
    entity_type="incident",
    entity_id=incident_id
)

for event in events:
    print(f"{event.timestamp}: {event.description}")
```

**Output:**
```
2026-01-31 10:15:00: Created incident INC-0001: accident (severe)
2026-01-31 10:15:02: Incident INC-0001 status changed from reported to assigned
2026-01-31 10:20:00: Incident INC-0001 status changed from assigned to responding
2026-01-31 10:30:00: Incident INC-0001 status changed from responding to on_scene
2026-01-31 11:00:00: Incident INC-0001 status changed from on_scene to resolved
```

### Resource Utilization

Track resource activity:

```python
events = audit_repository.get_all(
    entity_type="resource",
    entity_id=resource_id
)
```

### User Activity

Audit user actions for accountability:

```python
events = audit_repository.get_all(
    actor="dispatcher@example.com",
    start_time=shift_start,
    end_time=shift_end
)
```

---

## Security Considerations

### Data Protection

- **No PII in audit logs** (unless required by regulation)
- IP addresses stored for network forensics
- Session IDs for correlation, not authentication

### Access Control (Future)

- Read-only access for auditors
- Admin-only access for full audit log
- Role-based filtering

### Retention Policy (Future)

- Retain audit logs for minimum 7 years (government requirement)
- Archive to cold storage after 1 year
- Never delete (append-only)

---

## Performance Considerations

### Indexing

Critical indexes for query performance:
- `(entity_type, entity_id, timestamp)`: Entity timeline
- `(actor, timestamp)`: User activity
- `(timestamp)`: Time-range queries

### Partitioning (Future)

For high-volume production:
- Partition by month/year
- Separate hot (recent) and cold (archived) data
- Use time-series database for audit logs

### Async Writes (Future)

- Audit events written asynchronously
- Don't block main transaction
- Ensure eventual consistency

---

## Explainability

### Change Summary Generation

```python
event.get_change_summary()
# Returns: "Incident INC-0001 status changed. Changes: status: reported → assigned"
```

### Human-Readable Descriptions

Every audit event includes a description:
- "Created incident INC-0001: accident (severe)"
- "Assigned Kathmandu Police Unit 1 (POL-0001) to incident INC-0001"
- "Incident INC-0001 status changed from reported to assigned"

### Before/After State

Capture complete state for forensics:

```python
before_state = {
    "status": "reported",
    "updated_at": "2026-01-31T10:15:00Z"
}

after_state = {
    "status": "assigned",
    "updated_at": "2026-01-31T10:15:02Z"
}
```

---

## Future Enhancements (Out of Scope)

### Event Sourcing

- Use audit events as source of truth
- Rebuild entity state from events
- Enable time-travel debugging

### Real-Time Streaming

- Stream audit events to monitoring system
- Alert on suspicious patterns
- Real-time dashboards

### Machine Learning

- Anomaly detection on audit patterns
- Predict resource needs
- Optimize response times

### Blockchain Integration

- Immutable audit trail on blockchain
- Cryptographic proof of integrity
- Multi-party verification

---

## Design Rationale

### Why Immutable?

1. **Tamper Evidence**: Cannot hide actions
2. **Forensics**: Complete history preserved
3. **Compliance**: Regulatory requirements
4. **Trust**: Government confidence

### Why Append-Only Repository?

1. **Simplicity**: No update/delete logic
2. **Performance**: Optimized for writes
3. **Safety**: Cannot accidentally modify
4. **Clear Intent**: Explicit design constraint

### Why Before/After State?

1. **Completeness**: Know exactly what changed
2. **Rollback**: Could reconstruct previous state
3. **Analysis**: Understand change patterns
4. **Debugging**: Trace state evolution

---

## Testing Strategy

### Unit Tests

- Verify audit events created for each action
- Validate immutability (frozen dataclass)
- Test query filters

### Integration Tests

- Verify audit events persisted to database
- Test concurrent audit writes
- Validate query performance

### Compliance Tests

- Verify all required actions are audited
- Validate audit event completeness
- Test retention policy (future)
