"use client";

import { useResources } from "@/lib/hooks/useApi";
import { Users, Plus, Search, Filter, MapPin } from "lucide-react";
import { LoadingSkeleton } from "@/components/shared/LoadingSkeleton";

export default function ResourcesPage() {
    const { data: resourcesData, isLoading } = useResources();
    const resources = resourcesData?.items || [];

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
                        placeholder="Search resources..."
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
                        Add Resource
                    </button>
                </div>
            </div>

            {/* Resources Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {resources.map((resource, index) => (
                    <div
                        key={resource.id}
                        className="glass-card p-6 hover:scale-[1.02] transition-all duration-300 float"
                        style={{ animationDelay: `${index * 0.1}s` }}
                    >
                        <div className="flex items-start justify-between mb-4">
                            <div className={`p-3 rounded-xl ${getTypeBg(resource.type)}`}>
                                <Users className="h-6 w-6" />
                            </div>
                            <span className={`px-3 py-1 rounded-full text-xs font-bold ${getStatusBg(resource.status)}`}>
                                {resource.status.toUpperCase()}
                            </span>
                        </div>

                        <h3 className="text-xl font-bold mb-2">{resource.name}</h3>
                        <p className="text-sm text-gray-400 mb-1">{resource.resource_number}</p>
                        <p className="text-sm text-gray-500 mb-4">{resource.type.toUpperCase()}</p>

                        <div className="flex items-center gap-2 text-sm text-gray-400 mb-3">
                            <MapPin className="h-4 w-4" />
                            <span>{resource.station_location.address}</span>
                        </div>

                        {resource.capabilities && resource.capabilities.length > 0 && (
                            <div className="flex flex-wrap gap-2">
                                {resource.capabilities.map((cap, i) => (
                                    <span key={i} className="px-2 py-1 rounded-lg bg-blue-500/20 text-blue-400 text-xs">
                                        {cap}
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>
                ))}
            </div>

            {resources.length === 0 && (
                <div className="holo-card p-12 text-center">
                    <Users className="h-16 w-16 text-blue-400 mx-auto mb-4 opacity-50" />
                    <h3 className="text-xl font-bold text-gray-400 mb-2">No Resources</h3>
                    <p className="text-gray-500">No resources have been added yet.</p>
                </div>
            )}
        </div>
    );
}

function getTypeBg(type: string): string {
    const colors: Record<string, string> = {
        police: "bg-blue-500/20 text-blue-400",
        ambulance: "bg-red-500/20 text-red-400",
        fire: "bg-orange-500/20 text-orange-400",
    };
    return colors[type] || "bg-gray-500/20 text-gray-400";
}

function getStatusBg(status: string): string {
    const colors: Record<string, string> = {
        available: "bg-green-500/20 text-green-400",
        assigned: "bg-blue-500/20 text-blue-400",
        responding: "bg-amber-500/20 text-amber-400",
        on_scene: "bg-purple-500/20 text-purple-400",
        unavailable: "bg-gray-500/20 text-gray-400",
    };
    return colors[status] || "bg-gray-500/20 text-gray-400";
}
