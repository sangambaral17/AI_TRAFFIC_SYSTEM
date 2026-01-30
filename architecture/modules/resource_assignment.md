# Resource Assignment Module

## Purpose

Manages emergency resources (police, ambulance, fire) and optimizes their assignment to incidents.

## Responsibilities

- Track resource availability and status
- Calculate optimal resource assignments
- Manage resource allocation
- Prevent double-assignment
- Track resource utilization
- Support manual override of assignments

## Resource States

- **Available:** Ready for assignment
- **Assigned:** Assigned to incident but not yet responding
- **Responding:** En route to incident
- **On-Scene:** Arrived at incident location
- **Unavailable:** Off-duty or out of service

## Assignment Algorithm

### Phase-1: Nearest Available
1. Filter resources by type and availability
2. Calculate distance to incident
3. Rank by distance
4. Recommend top 3 options
5. Allow dispatcher to select

### Future: Advanced Optimization
- Consider current workload
- Predict incident duration
- Maintain coverage for new incidents
- Multi-objective optimization

## Interfaces

**List Available Resources**
```
GET /api/resources?type=police&status=available
→ [{ id, type, location, capabilities }]
```

**Assign Resource**
```
POST /api/resources/{id}/assign
{ "incidentId": "string" }
→ { success: boolean, assignment: {...} }
```

**Update Resource Status**
```
PATCH /api/resources/{id}/status
{ "status": "responding|on-scene|available" }
→ { success: boolean }
```

## Business Rules

- Resource can only be assigned to one incident at a time
- Status transitions must be valid
- Assignment requires available resource
- Unassignment returns resource to available
- All changes logged for audit

## Performance Requirements

- Resource query: < 200ms
- Assignment operation: < 500ms
- Support 500+ resources
- Real-time status updates

---

*Resource assignment is the core optimization problem that determines response effectiveness.*
