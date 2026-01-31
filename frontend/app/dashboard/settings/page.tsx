"use client";

import { Settings as SettingsIcon, Bell, Shield, Database, Zap } from "lucide-react";

export default function SettingsPage() {
    return (
        <div className="space-y-6">
            {/* Settings Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Notifications */}
                <div className="glass-card p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 rounded-xl bg-blue-500/20">
                            <Bell className="h-6 w-6 text-blue-400" />
                        </div>
                        <h3 className="text-xl font-bold">Notifications</h3>
                    </div>
                    <div className="space-y-4">
                        <SettingToggle label="Critical Alerts" description="Receive alerts for critical incidents" defaultChecked />
                        <SettingToggle label="Email Notifications" description="Get updates via email" />
                        <SettingToggle label="SMS Alerts" description="Receive SMS for urgent incidents" defaultChecked />
                    </div>
                </div>

                {/* Security */}
                <div className="glass-card p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 rounded-xl bg-green-500/20">
                            <Shield className="h-6 w-6 text-green-400" />
                        </div>
                        <h3 className="text-xl font-bold">Security</h3>
                    </div>
                    <div className="space-y-4">
                        <SettingToggle label="Two-Factor Authentication" description="Enhanced account security" defaultChecked />
                        <SettingToggle label="Session Timeout" description="Auto-logout after inactivity" defaultChecked />
                        <SettingToggle label="Audit Logging" description="Track all system activities" defaultChecked />
                    </div>
                </div>

                {/* Data Management */}
                <div className="glass-card p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 rounded-xl bg-purple-500/20">
                            <Database className="h-6 w-6 text-purple-400" />
                        </div>
                        <h3 className="text-xl font-bold">Data Management</h3>
                    </div>
                    <div className="space-y-3">
                        <button className="w-full glass-card px-4 py-3 text-left hover:bg-white/5 transition-all rounded-lg">
                            <p className="font-medium">Export Data</p>
                            <p className="text-sm text-gray-400">Download system data</p>
                        </button>
                        <button className="w-full glass-card px-4 py-3 text-left hover:bg-white/5 transition-all rounded-lg">
                            <p className="font-medium">Backup Settings</p>
                            <p className="text-sm text-gray-400">Create system backup</p>
                        </button>
                    </div>
                </div>

                {/* System Performance */}
                <div className="glass-card p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 rounded-xl bg-amber-500/20">
                            <Zap className="h-6 w-6 text-amber-400" />
                        </div>
                        <h3 className="text-xl font-bold">Performance</h3>
                    </div>
                    <div className="space-y-4">
                        <div>
                            <p className="text-sm text-gray-400 mb-2">Auto-refresh Interval</p>
                            <select className="w-full glass-card px-4 py-3 rounded-lg bg-transparent focus:outline-none">
                                <option value="5">5 seconds</option>
                                <option value="10">10 seconds</option>
                                <option value="30">30 seconds</option>
                            </select>
                        </div>
                        <SettingToggle label="Real-time Updates" description="Enable live data streaming" defaultChecked />
                    </div>
                </div>
            </div>

            {/* System Info */}
            <div className="holo-card p-6 animated-border">
                <h3 className="text-xl font-bold mb-4 text-gradient-premium">System Information</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div>
                        <p className="text-sm text-gray-400">Version</p>
                        <p className="text-lg font-bold">2.0.0</p>
                    </div>
                    <div>
                        <p className="text-sm text-gray-400">Uptime</p>
                        <p className="text-lg font-bold">99.9%</p>
                    </div>
                    <div>
                        <p className="text-sm text-gray-400">Last Updated</p>
                        <p className="text-lg font-bold">Today</p>
                    </div>
                    <div>
                        <p className="text-sm text-gray-400">Status</p>
                        <p className="text-lg font-bold text-green-400">Operational</p>
                    </div>
                </div>
            </div>
        </div>
    );
}

function SettingToggle({ label, description, defaultChecked = false }: {
    label: string;
    description: string;
    defaultChecked?: boolean;
}) {
    return (
        <div className="flex items-center justify-between">
            <div>
                <p className="font-medium">{label}</p>
                <p className="text-sm text-gray-400">{description}</p>
            </div>
            <label className="relative inline-block w-12 h-6">
                <input type="checkbox" className="sr-only peer" defaultChecked={defaultChecked} />
                <div className="w-12 h-6 bg-gray-700 rounded-full peer peer-checked:bg-gradient-to-r peer-checked:from-blue-500 peer-checked:to-purple-500 transition-all duration-300"></div>
                <div className="absolute left-1 top-1 w-4 h-4 bg-white rounded-full transition-all duration-300 peer-checked:translate-x-6"></div>
            </label>
        </div>
    );
}
