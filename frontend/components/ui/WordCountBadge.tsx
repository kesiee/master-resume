'use client';

interface WordCountBadgeProps {
  count: number;
  target: number;
  className?: string;
}

export default function WordCountBadge({ count, target, className = '' }: WordCountBadgeProps) {
  const color =
    count >= target
      ? 'bg-green-100 text-green-700'
      : count >= target * 0.5
        ? 'bg-yellow-100 text-yellow-700'
        : 'bg-gray-100 text-gray-600';

  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${color} ${className}`.trim()}
    >
      {count} / {target} words
    </span>
  );
}
