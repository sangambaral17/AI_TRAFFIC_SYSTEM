"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, MapPin, AlertTriangle, Users, Settings, Activity, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

export default function DashboardLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    const pathname = usePathname();

    return (
        <div className="flex h-screen w-full overflow-hidden bg-gradient-to-br from-slate-50 via-blue-50 to-purple-50">
            {/* Sidebar */}
            <aside className="w-80 border-r-2 border-blue-200/50 bg-gradient-to-b from-white/95 to-blue-50/95 backdrop-blur-xl relative overflow-hidden shadow-2xl">
                {/* Animated Background */}
                <div className="absolute inset-0 bg-mesh opacity-40" />

                <div className="relative flex h-full flex-col z-10">
                    {/* Logo */}
                    <div className="flex h-24 items-center justify-center border-b-2 border-blue-200/50 px-6">
                        <div className="relative">
                            <div className="flex items-center gap-3">
                                <div className="relative">
                                    <Sparkles className="h-10 w-10 text-blue-600 animate-pulse" />
                                    <div className="absolute inset-0 blur-xl bg-blue-500 opacity-50 animate-pulse" />
                                </div>
                                <div>
                                    <h1 className="text-3xl font-black text-gradient-premium glow-text">
                                        COMMAND
                                    </h1>
                                    <p className="text-xs font-bold text-purple-600">CENTER PRO</p>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Navigation */}
                    <nav className="flex-1 space-y-3 p-6">
                        <NavLink href="/dashboard" icon={LayoutDashboard} active={pathname === "/dashboard"}>
                            Dashboard
                        </NavLink>
                        <NavLink href="/dashboard/map" icon={MapPin} active={pathname === "/dashboard/map"}>
                            Live Map
                        </NavLink>
                        <NavLink href="/dashboard/incidents" icon={AlertTriangle} active={pathname === "/dashboard/incidents"}>
                            Incidents
                        </NavLink>
                        <NavLink href="/dashboard/resources" icon={Users} active={pathname === "/dashboard/resources"}>
                            Resources
                        </NavLink>
                        <NavLink href="/dashboard/settings" icon={Settings} active={pathname === "/dashboard/settings"}>
                            Settings
                        </NavLink>
                    </nav>

                    {/* Status Card */}
                    <div className="border-t-2 border-blue-200/50 p-6">
                        <div className="holo-card p-5 animated-border neon-glow">
                            <div className="flex items-center gap-4">
                                <div className="relative">
                                    <div className="h-4 w-4 rounded-full bg-gradient-to-r from-green-400 to-emerald-500 animate-pulse" />
                                    <div className="absolute inset-0 h-4 w-4 rounded-full bg-green-400 animate-ping" />
                                </div>
                                <div>
                                    <p className="text-sm font-black text-slate-900">System Online</p>
                                    <p className="text-xs text-slate-600">All systems operational</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-auto relative">
                {/* Animated Background */}
                <div className="fixed inset-0 bg-mesh opacity-30 pointer-events-none" />

                {/* Header */}
                <header className="sticky top-0 z-20 border-b-2 border-blue-200/50 backdrop-blur-xl bg-white/80 shadow-lg">
                    <div className="flex h-24 items-center justify-between px-10">
                        <div>
                            <h2 className="text-4xl font-black text-gradient-premium glow-text">
                                {getPageTitle(pathname)}
                            </h2>
                            <p className="text-sm text-slate-600 mt-2 font-medium">
                                Real-time emergency coordination platform
                            </p>
                        </div>
                        <div className="flex items-center gap-6">
                            <div className="glass-card px-8 py-4 flex items-center gap-4 neon-glow">
                                <Activity className="h-6 w-6 text-green-500 animate-pulse" />
                                <div>
                                    <p className="text-xs text-slate-500 font-medium">Status</p>
                                    <p className="text-lg font-black text-green-600">Active</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <div className="p-10 relative z-10">{children}</div>
            </main>
        </div>
    );
}

function NavLink({
    href,
    icon: Icon,
    children,
    active,
}: {
    href: string;
    icon: React.ElementType;
    children: React.ReactNode;
    active: boolean;
}) {
    return (
        <Link
            href={href}
            className={cn(
                "group relative flex items-center gap-4 rounded-2xl px-6 py-4 text-base font-bold transition-all duration-300",
                active
                    ? "bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-2xl shadow-blue-500/50 scale-105"
                    : "text-slate-700 hover:text-blue-600 hover:bg-white/80 hover:shadow-lg"
            )}
        >
            {active && (
                <>
                    <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-blue-500 to-purple-600 blur-xl opacity-60 -z-10 animate-pulse" />
                    <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-blue-400 to-purple-500 opacity-20 animate-pulse" />
                </>
            )}
            <Icon className={cn(
                "h-6 w-6 transition-all duration-300",
                active ? "text-white drop-shadow-lg" : "text-slate-500 group-hover:text-blue-600 group-hover:scale-110"
            )} />
            <span className={active ? "drop-shadow-lg" : ""}>{children}</span>
            {active && (
                <div className="absolute right-0 top-1/2 -translate-y-1/2 w-2 h-12 bg-gradient-to-b from-yellow-400 to-pink-500 rounded-l-full shadow-lg" />
            )}
        </Link>
    );
}

function getPageTitle(pathname: string): string {
    const titles: Record<string, string> = {
        "/dashboard": "Command Center",
        "/dashboard/map": "Live Map",
        "/dashboard/incidents": "Incident Management",
        "/dashboard/resources": "Resource Control",
        "/dashboard/settings": "System Settings",
    };
    return titles[pathname] || "Command Center";
}
