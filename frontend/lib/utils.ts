import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Utility to merge Tailwind CSS classes with proper precedence
 */
export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

/**
 * Format incident number for display
 */
export function formatIncidentNumber(num: string): string {
    return num.toUpperCase();
}

/**
 * Format timestamp to readable format
 */
export function formatTimestamp(date: Date | string): string {
    const d = typeof date === "string" ? new Date(date) : date;
    return new Intl.DateTimeFormat("en-US", {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
    }).format(d);
}

/**
 * Get status color class
 */
export function getStatusColor(status: string): string {
    const statusMap: Record<string, string> = {
        critical: "text-status-critical",
        severe: "text-status-critical",
        warning: "text-status-warning",
        moderate: "text-status-warning",
        active: "text-status-active",
        available: "text-status-active",
        info: "text-status-info",
        minor: "text-status-info",
        neutral: "text-status-neutral",
    };

    return statusMap[status.toLowerCase()] || "text-status-neutral";
}
