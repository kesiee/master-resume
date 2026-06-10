'use client';

interface CompletenessBarProps {
  completeness: number; // 0.0 - 1.0
  className?: string;
}

export default function CompletenessBar({ completeness, className = '' }: CompletenessBarProps) {
  const pct = Math.round(completeness * 100);

  const barColor =
    pct >= 70
      ? 'bg-green-500'
      : pct >= 40
        ? 'bg-yellow-500'
        : 'bg-red-500';

  return (
    <div className={`flex items-center gap-3 ${className}`.trim()}>
      <span className="text-sm font-medium text-gray-700 whitespace-nowrap">
        Completeness: {pct}%
      </span>
      <div className="flex-1 h-2.5 bg-gray-200 rounded-full overflow-hidden min-w-[120px]">
        <div
          className={`h-full rounded-full transition-all duration-500 ease-out ${barColor}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
