# ADR-002: No Traffic Signal Control in Phase-1

**Date:** 2026-01-30

**Status:** Accepted

**Deciders:** Walsong Group Leadership, Technical Team

---

## Context

The original vision for AITMS includes traffic signal control and optimization. However, we must decide the scope for Phase-1 given constraints and priorities.

## Decision Drivers

- Government approvals required for traffic infrastructure access
- Hardware integration complexity
- Time to demonstrate value
- Risk management
- Resource constraints
- Stakeholder priorities

## Considered Options

### Option 1: Include Traffic Signal Control in Phase-1

**Description:** Build full system including traffic signal integration from the start

**Pros:**
- Complete vision realized immediately
- Demonstrates full capability
- Addresses traffic congestion directly

**Cons:**
- Requires government approvals not yet secured
- Needs hardware access and integration
- Significantly longer development time
- Higher risk of delays
- More complex pilot deployment
- Delays proving core emergency response value

### Option 2: Focus Phase-1 on Emergency Response Only

**Description:** Build incident coordination and emergency response system first, defer traffic signals to future phase

**Pros:**
- Can deploy without traffic infrastructure access
- Faster time to value
- Lower risk
- Proves core concept
- Builds government trust before requesting infrastructure access
- Clear, measurable impact on emergency response

**Cons:**
- Doesn't address traffic congestion immediately
- May disappoint some stakeholders
- Requires clear communication about phased approach

## Decision Outcome

**Chosen Option:** Option 2 - Emergency Response Focus for Phase-1

**Justification:**

Emergency response coordination delivers immediate, measurable life-saving impact without requiring government infrastructure access or lengthy approval processes.

Key factors:
1. **No infrastructure dependencies** - can deploy immediately
2. **Clear value proposition** - faster emergency response saves lives
3. **Builds trust** - successful Phase-1 creates foundation for infrastructure access
4. **Lower risk** - simpler system, faster deployment, easier to demonstrate
5. **Stakeholder alignment** - police, ambulance, fire services are ready partners
6. **Measurable impact** - response time improvements are clear and quantifiable

Traffic signal integration becomes Phase-3 after:
- Phase-1 proves emergency coordination value
- Phase-2 adds enhanced intelligence and mobile apps
- Government approvals and partnerships are secured
- Trust and track record are established

## Consequences

### Positive
- Faster deployment and value realization
- Lower risk of delays
- Clear focus on life-saving impact
- No dependency on government infrastructure approvals
- Easier pilot site selection
- Simpler system to demonstrate and validate

### Negative
- Traffic congestion not addressed in Phase-1
- Some stakeholders may expect full system immediately
- Requires clear communication about phased roadmap

### Neutral
- Architecture must support future traffic signal integration
- System design should anticipate this capability
- Documentation must explain long-term vision

## Implementation Notes

- Design system architecture to accommodate future traffic signal module
- Maintain clear documentation of long-term vision
- Communicate phased approach to all stakeholders
- Include traffic signal integration in Phase-3 roadmap
- Ensure Phase-1 success creates foundation for infrastructure access

## Related Decisions

- ADR-001: Web-First Approach
- Future: ADR on traffic signal integration architecture

## References

- Phase-1 scope definition
- Stakeholder priority analysis
- Government approval requirements research
- Risk assessment documentation

---
