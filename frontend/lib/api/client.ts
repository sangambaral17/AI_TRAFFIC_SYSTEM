import { API_CONFIG, buildApiUrl } from "./config";
import type { Incident, Resource, Assignment, PaginatedResponse } from "./types";

/**
 * Generic API fetch wrapper with error handling
 */
async function apiFetch<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = buildApiUrl(endpoint);

    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options?.headers,
        },
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: "Unknown error" }));
        throw new Error(error.detail || `API Error: ${response.status}`);
    }

    return response.json();
}

/**
 * Incident API
 */
export const incidentApi = {
    getAll: async (params?: { limit?: number; offset?: number }) => {
        const query = new URLSearchParams({
            limit: String(params?.limit || 100),
            offset: String(params?.offset || 0),
        });
        return apiFetch<PaginatedResponse<Incident>>(`/incidents?${query}`);
    },

    getById: async (id: number) => {
        return apiFetch<Incident>(`/incidents/${id}`);
    },

    create: async (data: Partial<Incident>) => {
        return apiFetch<Incident>("/incidents", {
            method: "POST",
            body: JSON.stringify(data),
        });
    },

    updateStatus: async (id: number, status: string) => {
        return apiFetch<Incident>(`/incidents/${id}/status`, {
            method: "PATCH",
            body: JSON.stringify({ status }),
        });
    },
};

/**
 * Resource API
 */
export const resourceApi = {
    getAll: async (params?: { limit?: number; offset?: number }) => {
        const query = new URLSearchParams({
            limit: String(params?.limit || 100),
            offset: String(params?.offset || 0),
        });
        return apiFetch<PaginatedResponse<Resource>>(`/resources?${query}`);
    },

    getById: async (id: number) => {
        return apiFetch<Resource>(`/resources/${id}`);
    },

    updateStatus: async (id: number, status: string) => {
        return apiFetch<Resource>(`/resources/${id}/status`, {
            method: "PATCH",
            body: JSON.stringify({ status }),
        });
    },
};

/**
 * Assignment API
 */
export const assignmentApi = {
    autoAssign: async (incidentId: number) => {
        return apiFetch<{ assignments: Assignment[]; incident_id: number }>(
            `/assignments/auto-assign/${incidentId}`,
            { method: "POST" }
        );
    },

    markArrival: async (id: number) => {
        return apiFetch<Assignment>(`/assignments/${id}/arrival`, {
            method: "POST",
        });
    },

    markCompletion: async (id: number) => {
        return apiFetch<Assignment>(`/assignments/${id}/completion`, {
            method: "POST",
        });
    },
};
