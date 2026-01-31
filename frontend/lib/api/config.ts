/**
 * API Configuration
 */
export const API_CONFIG = {
    BASE_URL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
    API_PREFIX: "/api",
    TIMEOUT: 30000,
} as const;

/**
 * API Endpoints
 */
export const API_ENDPOINTS = {
    // Incidents
    INCIDENTS: "/incidents",
    INCIDENT_BY_ID: (id: number) => `/incidents/${id}`,
    INCIDENT_STATUS: (id: number) => `/incidents/${id}/status`,

    // Resources
    RESOURCES: "/resources",
    RESOURCE_BY_ID: (id: number) => `/resources/${id}`,
    RESOURCE_STATUS: (id: number) => `/resources/${id}/status`,

    // Assignments
    ASSIGNMENTS: "/assignments",
    AUTO_ASSIGN: (incidentId: number) => `/assignments/auto-assign/${incidentId}`,
    ASSIGNMENT_ARRIVAL: (id: number) => `/assignments/${id}/arrival`,
    ASSIGNMENT_COMPLETION: (id: number) => `/assignments/${id}/completion`,

    // Audit
    AUDIT: "/audit",
} as const;

/**
 * Build full API URL
 */
export function buildApiUrl(endpoint: string): string {
    return `${API_CONFIG.BASE_URL}${API_CONFIG.API_PREFIX}${endpoint}`;
}
