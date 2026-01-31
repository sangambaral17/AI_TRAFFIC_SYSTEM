export function EmptyState({
    title,
    description,
    icon,
}: {
    title: string;
    description: string;
    icon?: React.ReactNode;
}) {
    return (
        <div className="flex flex-col items-center justify-center py-12 text-center">
            {icon && (
                <div className="mb-4 rounded-full bg-white/[0.05] p-6 text-status-neutral">
                    {icon}
                </div>
            )}
            <h3 className="text-h3 font-semibold text-authority-secondary">
                {title}
            </h3>
            <p className="mt-2 max-w-md text-caption text-status-neutral">
                {description}
            </p>
        </div>
    );
}
