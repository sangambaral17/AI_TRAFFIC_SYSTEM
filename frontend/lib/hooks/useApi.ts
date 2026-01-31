"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { incidentApi, resourceApi, assignmentApi } from "@/lib/api/client";

/**
 * Incidents
 */
export function useIncidents() {
    return useQuery({
        queryKey: ["incidents"],
        queryFn: () => incidentApi.getAll(),
        refetchInterval: 5000, // Refetch every 5 seconds
    });
}

export function useIncident(id: number) {
    return useQuery({
        queryKey: ["incident", id],
        queryFn: () => incidentApi.getById(id),
        enabled: !!id,
    });
}

export function useCreateIncident() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: incidentApi.create,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["incidents"] });
        },
    });
}

export function useUpdateIncidentStatus() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({ id, status }: { id: number; status: string }) =>
            incidentApi.updateStatus(id, status),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["incidents"] });
        },
    });
}

/**
 * Resources
 */
export function useResources() {
    return useQuery({
        queryKey: ["resources"],
        queryFn: () => resourceApi.getAll(),
        refetchInterval: 5000,
    });
}

export function useResource(id: number) {
    return useQuery({
        queryKey: ["resource", id],
        queryFn: () => resourceApi.getById(id),
        enabled: !!id,
    });
}

/**
 * Assignments
 */
export function useAutoAssign() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (incidentId: number) => assignmentApi.autoAssign(incidentId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ["incidents"] });
            queryClient.invalidateQueries({ queryKey: ["resources"] });
        },
    });
}
