# Data Models

## Core Entities

### Incident

Represents an emergency incident requiring response.

**Planned Attributes:**
- Incident ID (unique identifier)
- Type (accident, fire, medical, hazard)
- Severity (minor, moderate, severe, critical)
- Location (coordinates, address)
- Status (reported, assigned, responding, on-scene, resolved)
- Timestamps (created, assigned, arrived, resolved)
- Description
- Reporter information
- Assigned resources
- AI classification metadata

### Resource

Represents an emergency response resource (vehicle, team, station).

**Planned Attributes:**
- Resource ID
- Type (police, ambulance, fire)
- Status (available, assigned, responding, on-scene, unavailable)
- Current location
- Home station
- Capabilities
- Contact information
- Assignment history

### User

Represents system users (dispatchers, supervisors, field personnel).

**Planned Attributes:**
- User ID
- Name
- Role (dispatcher, supervisor, admin)
- Department
- Contact information
- Authentication credentials
- Permissions
- Activity log

### Location

Represents geographic locations (stations, landmarks, incident sites).

**Planned Attributes:**
- Location ID
- Name
- Type (station, hospital, landmark)
- Coordinates
- Address
- Service area
- Associated resources

### AuditLog

Represents system activity for accountability and analysis.

**Planned Attributes:**
- Log ID
- Timestamp
- User ID
- Action type
- Entity affected
- Previous state
- New state
- IP address
- Session ID

## Relationships

- Incident has many assigned Resources
- Resource belongs to Location (home station)
- User performs many Actions (audit logs)
- Incident has many AuditLog entries

## Data Integrity

- All timestamps in UTC
- Coordinates in WGS84 format
- Unique constraints on critical IDs
- Foreign key relationships enforced
- Soft deletes for historical data
- Immutable audit logs

---

*Detailed schema definitions will be implemented during prototype development using appropriate database technology.*
