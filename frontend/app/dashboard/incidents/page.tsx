"use client";

import { useIncidents } from "@/lib/hooks/useApi";
import { AlertTriangle, Plus, Search, Filter } from "lucide-react";
import { LoadingSkeleton } from "@/components/shared/LoadingSkeleton";

export default function IncidentsPage() {
    const { data: incidentsData, isLoading } = useIncidents();
    const incidents = incidentsData?.items || [];

    if (isLoading) {
        return <LoadingSkeleton />;
    }

    return (
        <div className="space-y-6">
            {/* Header Actions */}
            <div className="flex items-center justify-between">
                <div className="glass-card px-6 py-3 flex items-center gap-3 flex-1 max-w-md">
                    <Search className="h-5 w-5 text-gray-400" />
                    <input
                        type="text"
                        placeholder="Search incidents..."
                        className="bg-transparent text-sm focus:outline-none flex-1"
                    />
                </div>
                <div className="flex gap-3">
                    <button className="glass-card px-6 py-3 flex items-center gap-2 hover:bg-white/10 transition-all">
                        <Filter className="h-4 w-4" />
                        Filter
                    </button>
                    <button className="btn-premium px-6 py-3 flex items-center gap-2">
                        <Plus className="h-4 w-4" />
                        New Incident
                    </button>
                </div>
            </div>

            {/* Incidents Grid */}
            <div className="grid grid-cols-1 gap-4">
                {incidents.map((incident, index) => (
                    <div
                        key={incident.id}
                        className="glass-card p-6 hover:scale-[1.01] transition-all duration-300"
                        style={{ animationDelay: `${index * 0.05}s` }}
                    >
                        <div className="flex items-start justify-between">
                            <div className="flex items-start gap-4 flex-1">
                                <div className={`p-4 rounded-2xl relative ${getSeverityBg(incident.severity)}`}>
                                    <AlertTriangle className="h-6 w-6" />
                                    <div className="absolute inset-0 rounded-2xl blur-xl opacity-50" style={{
                                        background: getSeverityColor(incident.severity)
                                    }} />
                                </div>
                                <div className="flex-1">
                                    <div className="flex items-center gap-3 mb-2">
                                        <h3 className="text-xl font-bold">{incident.incident_number}</h3>
                                        <span className={`px-3 py-1 rounded-full text-xs font-bold ${getSeverityBg(incident.severity)}`}>
                                            {incident.severity.toUpperCase()}
                                        </span>
                                    </div>
                                    <p className="text-gray-400 mb-2">{incident.description}</p>
                                    <div className="flex items-center gap-4 text-sm text-gray-500">
                                        <span>{incident.type.toUpperCase()}</span>
                                        <span>•</span>
                                        <span>{incident.location.address}</span>
                                        <span>•</span>
                                        <span>{new Date(incident.reported_at).toLocaleString()}</span>
                                    </div>
                                </div>
                            </div>
                            <div className="text-right">
                                <span className={`px-4 py-2 rounded-xl text-sm font-bold ${getStatusBg(incident.status)}`}>
                                    {incident.status.toUpperCase()}
                                </span>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {incidents.length === 0 && (
                <div className="holo-card p-12 text-center">
                    <AlertTriangle className="h-16 w-16 text-blue-400 mx-auto mb-4 opacity-50" />
                    <h3 className="text-xl font-bold text-gray-400 mb-2">No Incidents</h3>
                    <p className="text-gray-500">No incidents have been reported yet.</p>
                </div>
            )}
        </div>
    );
}

function getSeverityColor(severity: string): string {
    const colors: Record<string, string> = {
        critical: "#ef4444",
        severe: "#ef4444",
        moderate: "#f59e0b",
        minor: "#3b82f6",
    };
    return colors[severity] || "#6b7280";
}

function getSeverityBg(severity: string): string {
    const colors: Record<string, string> = {
        critical: "bg-red-500/20 text-red-400",
        severe: "bg-red-500/20 text-red-400",
        moderate: "bg-amber-500/20 text-amber-400",
        minor: "bg-blue-500/20 text-blue-400",
    };
    return colors[severity] || "bg-gray-500/20 text-gray-400";
}

function getStatusBg(status: string): string {
    const colors: Record<string, string> = {
        reported: "bg-amber-500/20 text-amber-400",
        assigned: "bg-blue-500/20 text-blue-400",
        responding: "bg-green-500/20 text-green-400",
        on_scene: "bg-green-500/20 text-green-400",
        resolved: "bg-gray-500/20 text-gray-400",
    };
    return colors[status] || "bg-gray-500/20 text-gray-400";
}
