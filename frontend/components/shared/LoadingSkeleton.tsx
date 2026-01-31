export function LoadingSkeleton() {
    return (
        <div className="animate-pulse space-y-4">
            <div className="h-32 rounded-card bg-white/[0.03]" />
            <div className="grid grid-cols-3 gap-4">
                <div className="h-24 rounded-card bg-white/[0.03]" />
                <div className="h-24 rounded-card bg-white/[0.03]" />
                <div className="h-24 rounded-card bg-white/[0.03]" />
            </div>
            <div className="h-64 rounded-card bg-white/[0.03]" />
        </div>
    );
}

export function CardSkeleton() {
    return (
        <div className="glass-card animate-pulse p-6">
            <div className="h-4 w-24 rounded bg-white/[0.05]" />
            <div className="mt-4 h-8 w-32 rounded bg-white/[0.05]" />
            <div className="mt-2 h-3 w-40 rounded bg-white/[0.05]" />
        </div>
    );
}
