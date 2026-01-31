"use client";

import { MapPin, Layers, Navigation } from "lucide-react";

export default function MapPage() {
    return (
        <div className="space-y-6">
            {/* Map Controls */}
            <div className="flex items-center justify-between">
                <div className="glass-card px-6 py-3 flex items-center gap-4">
                    <Layers className="h-5 w-5 text-blue-400" />
                    <select className="bg-transparent text-sm font-medium focus:outline-none">
                        <option value="satellite">Satellite View</option>
                        <option value="street">Street View</option>
                        <option value="terrain">Terrain View</option>
                    </select>
                </div>
                <div className="flex gap-3">
                    <button className="btn-premium px-6 py-3 flex items-center gap-2">
                        <Navigation className="h-4 w-4" />
                        Center Map
                    </button>
                </div>
            </div>

            {/* Map Container */}
            <div className="holo-card p-8 animated-border">
                <div className="flex h-[600px] items-center justify-center rounded-2xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-white/10">
                    <div className="text-center">
                        <MapPin className="h-20 w-20 text-blue-400 mx-auto mb-4 animate-pulse" />
                        <h3 className="text-2xl font-bold text-gradient-premium mb-2">
                            3D Interactive Map
                        </h3>
                        <p className="text-gray-400 max-w-md">
                            Mapbox 3D integration will be implemented in Checkpoint 5 with real-time incident markers and resource tracking.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
