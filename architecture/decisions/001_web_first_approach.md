# ADR-001: Web-First Approach for Phase-1

**Date:** 2026-01-30

**Status:** Accepted

**Deciders:** Walsong Group Technical Team

---

## Context

The AITMS platform needs to provide emergency coordination capabilities to police, ambulance, and fire services. We must decide whether to build web applications, native mobile apps, or both for Phase-1.

## Decision Drivers

- Time to market for pilot deployment
- Development resource constraints
- Target user environment (control rooms vs. field personnel)
- Cross-platform compatibility requirements
- Maintenance and update complexity
- User training requirements

## Considered Options

### Option 1: Web Application Only

**Description:** Build responsive web application accessible via browsers

**Pros:**
- Single codebase for all platforms
- No app store approval process
- Instant updates without user action
- Lower development cost
- Works on any device with browser
- Easier to demonstrate to stakeholders

**Cons:**
- Requires internet connection
- Limited offline capabilities
- No native device features (initially)
- May have performance limitations

### Option 2: Native Mobile Apps

**Description:** Build separate iOS and Android applications

**Pros:**
- Better performance
- Offline capabilities
- Native device integration
- Better user experience on mobile

**Cons:**
- Multiple codebases to maintain
- App store approval delays
- Update distribution challenges
- Higher development cost
- Longer time to market

### Option 3: Hybrid Approach

**Description:** Web app for control rooms, mobile apps for field personnel

**Pros:**
- Optimized for each use case
- Best of both worlds

**Cons:**
- Highest development cost
- Most complex to maintain
- Longest time to market

## Decision Outcome

**Chosen Option:** Option 1 - Web Application Only

**Justification:**

Phase-1 focuses on command and control from police stations, ambulance dispatch centers, and fire stations. These are primarily desktop/laptop environments where web applications excel.

Key factors:
1. **Primary users are dispatchers** in control rooms with desktop computers
2. **Faster deployment** enables quicker pilot and feedback cycles
3. **Lower cost** allows more resources for core functionality
4. **Easier updates** critical during pilot phase iterations
5. **Cross-platform by default** works on any device if needed

Mobile apps can be added in Phase-2 once core functionality is validated and field personnel integration becomes priority.

## Consequences

### Positive
- Faster time to pilot deployment
- Single codebase reduces maintenance burden
- Instant updates enable rapid iteration
- Lower development cost
- Works on tablets if field personnel need mobile access

### Negative
- Limited offline capabilities
- Cannot leverage some native device features
- May need mobile apps sooner than Phase-2 if field adoption is high

### Neutral
- Responsive design required for tablet compatibility
- Progressive Web App (PWA) can bridge gap to native features if needed

## Implementation Notes

- Use modern JavaScript framework (React/Vue)
- Implement responsive design for tablet compatibility
- Design API-first to enable future mobile app development
- Consider PWA features for improved mobile experience
- Plan for offline-first architecture in future phases

## Related Decisions

- ADR-002: No Traffic Signals in Phase-1
- Future: ADR on mobile app technology stack

## References

- Phase-1 scope document
- Stakeholder interviews with police and ambulance services
- Cost-benefit analysis of development approaches

---
