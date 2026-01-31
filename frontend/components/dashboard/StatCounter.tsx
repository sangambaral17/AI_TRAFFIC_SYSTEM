import { cn } from "@/lib/utils";

interface StatCounterProps {
    label: string;
    value: number;
    unit?: string;
    status?: "critical" | "warning" | "active" | "neutral";
}

export function StatCounter({
    label,
    value,
    unit,
    status = "neutral",
}: StatCounterProps) {
    const statusColors = {
        critical: "text-red-600",
        warning: "text-amber-600",
        active: "text-green-600",
        neutral: "text-blue-600",
    };

    const statusGradients = {
        critical: "from-red-400 to-pink-600",
        warning: "from-amber-400 to-orange-600",
        active: "from-green-400 to-emerald-600",
        neutral: "from-blue-400 to-purple-600",
    };

    return (
        <div className="text-center group">
            <div className="relative inline-block">
                <p className={cn("text-7xl font-black tracking-tighter drop-shadow-2xl", statusColors[status])}>
                    {value}
                    {unit && <span className="text-4xl ml-2 opacity-70">{unit}</span>}
                </p>
                <div className={cn(
                    "absolute -inset-6 bg-gradient-to-r blur-3xl opacity-0 group-hover:opacity-40 transition-opacity duration-500 -z-10 rounded-full",
                    statusGradients[status]
                )} />
            </div>
            <p className="mt-4 text-base text-slate-700 font-bold uppercase tracking-wide">{label}</p>
        </div>
    );
}
