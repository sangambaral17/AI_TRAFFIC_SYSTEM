import { cn } from "@/lib/utils";

interface KPICardProps {
    title: string;
    value: string | number;
    subtitle?: string;
    trend?: "up" | "down" | "neutral";
    status?: "critical" | "warning" | "active" | "neutral";
    icon?: React.ReactNode;
}

export function KPICard({
    title,
    value,
    subtitle,
    trend,
    status = "neutral",
    icon,
}: KPICardProps) {
    const statusGradients = {
        critical: "from-red-400 via-pink-500 to-rose-600",
        warning: "from-amber-400 via-orange-500 to-yellow-600",
        active: "from-green-400 via-emerald-500 to-teal-600",
        neutral: "from-blue-400 via-indigo-500 to-purple-600",
    };

    const statusText = {
        critical: "text-red-600",
        warning: "text-amber-600",
        active: "text-green-600",
        neutral: "text-blue-600",
    };

    return (
        <div className="glass-card p-8 group relative overflow-hidden">
            {/* Animated gradient background */}
            <div className={cn(
                "absolute inset-0 bg-gradient-to-br opacity-0 group-hover:opacity-20 transition-opacity duration-500",
                statusGradients[status]
            )} />

            <div className="relative z-10 flex items-start justify-between">
                <div className="flex-1">
                    <p className="text-sm text-slate-600 font-bold uppercase tracking-wide">{title}</p>
                    <p className={cn(
                        "mt-4 text-6xl font-black tracking-tight drop-shadow-lg",
                        statusText[status]
                    )}>
                        {value}
                    </p>
                    {subtitle && (
                        <p className="mt-3 text-sm text-slate-500 font-medium">{subtitle}</p>
                    )}
                </div>
                {icon && (
                    <div className={cn(
                        "p-5 rounded-3xl relative shadow-2xl",
                        status === "critical" && "bg-gradient-to-br from-red-400 to-pink-600",
                        status === "warning" && "bg-gradient-to-br from-amber-400 to-orange-600",
                        status === "active" && "bg-gradient-to-br from-green-400 to-emerald-600",
                        status === "neutral" && "bg-gradient-to-br from-blue-400 to-purple-600"
                    )}>
                        <div className="text-white">{icon}</div>
                        <div className="absolute inset-0 rounded-3xl blur-2xl opacity-60 animate-pulse" style={{
                            background: status === "critical" ? "#ef4444" :
                                status === "warning" ? "#f59e0b" :
                                    status === "active" ? "#10b981" : "#3b82f6"
                        }} />
                    </div>
                )}
            </div>
        </div>
    );
}
