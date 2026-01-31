"use client";

import { KPICard } from "@/components/dashboard/KPICard";
import { StatCounter } from "@/components/dashboard/StatCounter";
import { EmptyState } from "@/components/shared/EmptyState";
import { LoadingSkeleton } from "@/components/shared/LoadingSkeleton";
import { useIncidents, useResources } from "@/lib/hooks/useApi";
import { AlertTriangle, Users, MapPin, Activity, TrendingUp, Zap, Sparkles } from "lucide-react";

export default function DashboardPage() {
    const { data: incidentsData, isLoading: incidentsLoading } = useIncidents();
    const { data: resourcesData, isLoading: resourcesLoading } = useResources();

    const incidents = incidentsData?.items || [];
    const resources = resourcesData?.items || [];

    // Calculate metrics
    const activeIncidents = incidents.filter((i) => i.status !== "resolved").length;
    const availableResources = resources.filter((r) => r.status === "available").length;
    const respondingUnits = resources.filter((r) => r.status === "responding").length;
    const criticalIncidents = incidents.filter((i) => i.severity === "critical").length;
    const resolvedToday = incidents.filter((i) => i.status === "resolved").length;

    if (incidentsLoading || resourcesLoading) {
        return <LoadingSkeleton />;
    }

    return (
        <div className="space-y-10">
            {/* KPI Grid */}
            <div className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-4">
                <div className="float" style={{ animationDelay: "0s" }}>
                    <KPICard
                        title="Active Incidents"
                        value={activeIncidents}
                        subtitle="Awaiting response"
                        status={activeIncidents > 0 ? "warning" : "neutral"}
                        icon={<AlertTriangle className="h-8 w-8" />}
                    />
                </div>
                <div className="float" style={{ animationDelay: "0.2s" }}>
                    <KPICard
                        title="Available Resources"
                        value={availableResources}
                        subtitle="Ready to deploy"
                        status="active"
                        icon={<Users className="h-8 w-8" />}
                    />
                </div>
                <div className="float" style={{ animationDelay: "0.4s" }}>
                    <KPICard
                        title="Responding Units"
                        value={respondingUnits}
                        subtitle="En route"
                        status={respondingUnits > 0 ? "warning" : "neutral"}
                        icon={<Activity className="h-8 w-8" />}
                    />
                </div>
                <div className="float" style={{ animationDelay: "0.6s" }}>
                    <KPICard
                        title="Total Resources"
                        value={resources.length}
                        subtitle="System capacity"
                        status="neutral"
                        icon={<Zap className="h-8 w-8" />}
                    />
                </div>
            </div>

            {/* Stats Row */}
            <div className="holo-card p-10 animated-border neon-glow">
                <div className="flex items-center justify-between mb-10">
                    <div className="flex items-center gap-4">
                        <Sparkles className="h-8 w-8 text-purple-600 animate-pulse" />
                        <h3 className="text-3xl font-black text-gradient-premium">System Overview</h3>
                    </div>
                    <TrendingUp className="h-8 w-8 text-green-600 animate-pulse" />
                </div>
                <div className="grid grid-cols-2 gap-10 md:grid-cols-4">
                    <StatCounter
                        label="Total Incidents Today"
                        value={incidents.length}
                        status="neutral"
                    />
                    <StatCounter
                        label="Critical Alerts"
                        value={criticalIncidents}
                        status={criticalIncidents > 0 ? "critical" : "neutral"}
                    />
                    <StatCounter
                        label="Resources Deployed"
                        value={respondingUnits}
                        status="active"
                    />
                    <StatCounter
                        label="Resolved Cases"
                        value={resolvedToday}
                        status="active"
                    />
                </div>
            </div>

            {/* Recent Activity */}
            <div className="glass-card p-8">
                <h3 className="mb-8 text-3xl font-black text-gradient-premium flex items-center gap-3">
                    <Activity className="h-8 w-8 text-blue-600" />
                    Recent Incidents
                </h3>
                {incidents.length === 0 ? (
                    <EmptyState
                        title="No Recent Activity"
                        description="No incidents have been reported yet."
                        icon={<Activity className="h-16 w-16" />}
                    />
                ) : (
                    <div className="space-y-4">
                        {incidents.slice(0, 5).map((incident, index) => (
                            <div
                                key={incident.id}
                                className="glass-card p-6 hover:scale-[1.02] transition-all duration-300 border-2 border-transparent hover:border-blue-300"
                                style={{ animationDelay: `${index * 0.1}s` }}
                            >
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center gap-5">
                                        <div className={`relative p-4 rounded-2xl shadow-2xl ${getSeverityBg(incident.severity)}`}>
                                            <AlertTriangle className="h-6 w-6 text-white" />
                                            <div className="absolute inset-0 rounded-2xl blur-xl opacity-60 animate-pulse" style={{
                                                background: getSeverityColor(incident.severity)
                                            }} />
                                        </div>
                                        <div>
                                            <p className="font-black text-xl text-slate-900">{incident.incident_number}</p>
                                            <p className="text-sm text-slate-600 font-medium mt-1">
                                                {incident.type.toUpperCase()} • {incident.location.address}
                                            </p>
                                        </div>
                                    </div>
                                    <div className="text-right">
                                        <p className={`text-sm font-black px-4 py-2 rounded-xl shadow-lg ${getStatusBg(incident.status)}`}>
                                            {incident.status.toUpperCase()}
                                        </p>
                                        <p className="text-xs text-slate-500 mt-2 font-medium">
                                            {new Date(incident.reported_at).toLocaleTimeString()}
                                        </p>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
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
        critical: "bg-gradient-to-br from-red-500 to-pink-600",
        severe: "bg-gradient-to-br from-red-500 to-pink-600",
        moderate: "bg-gradient-to-br from-amber-500 to-orange-600",
        minor: "bg-gradient-to-br from-blue-500 to-indigo-600",
    };
    return colors[severity] || "bg-gradient-to-br from-gray-500 to-slate-600";
}

function getStatusBg(status: string): string {
    const colors: Record<string, string> = {
        reported: "bg-gradient-to-r from-amber-400 to-orange-500 text-white",
        assigned: "bg-gradient-to-r from-blue-400 to-indigo-500 text-white",
        responding: "bg-gradient-to-r from-green-400 to-emerald-500 text-white",
        on_scene: "bg-gradient-to-r from-green-400 to-teal-500 text-white",
        resolved: "bg-gradient-to-r from-gray-400 to-slate-500 text-white",
    };
    return colors[status] || "bg-gradient-to-r from-gray-400 to-slate-500 text-white";
}
