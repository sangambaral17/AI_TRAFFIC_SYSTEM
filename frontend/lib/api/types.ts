/**
 * Incident Types
 */
export type IncidentType = "accident" | "fire" | "medical" | "hazard";

export type Severity = "minor" | "moderate" | "severe" | "critical";

export type IncidentStatus =
    | "reported"
    | "assigned"
    | "responding"
    | "on_scene"
    | "resolved";

export interface Location {
    latitude: number;
    longitude: number;
    address: string;
}

export interface Incident {
    id: number;
    incident_number: string;
    type: IncidentType;
    severity: Severity;
    status: IncidentStatus;
    location: Location;
    description: string;
    reported_by: string;
    reported_at: string;
    resolved_at: string | null;
    created_at: string;
    updated_at: string;
}

/**
 * Resource Types
 */
export type ResourceType = "police" | "ambulance" | "fire";

export type ResourceStatus =
    | "available"
    | "assigned"
    | "responding"
    | "on_scene"
    | "unavailable";

export interface Resource {
    id: number;
    resource_number: string;
    type: ResourceType;
    name: string;
    status: ResourceStatus;
    station_location: Location;
    current_location: Location;
    capabilities: string[];
    contact_number: string;
    created_at: string;
    updated_at: string;
}

/**
 * Assignment Types
 */
export interface Assignment {
    id: number;
    incident_id: number;
    resource_id: number;
    assigned_at: string;
    arrived_at: string | null;
    completed_at: string | null;
    distance_km: number;
    estimated_time_min: number;
    actual_time_min: number | null;
}

/**
 * API Response Types
 */
export interface PaginatedResponse<T> {
    items: T[];
    total: number;
    limit: number;
    offset: number;
}

export interface ApiError {
    detail: string;
    status_code: number;
}
