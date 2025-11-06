import React from 'react';

interface ConfidenceIndicatorProps {
  confidence: number;
  showLabel?: boolean;
  size?: 'sm' | 'md';
  className?: string;
}

export function ConfidenceIndicator({ confidence, showLabel = true, size = 'md', className = '' }: ConfidenceIndicatorProps) {
  const percentage = Math.round(confidence * 100);

  let colorClass = 'bg-green-500';
  let textColorClass = 'text-green-700';

  if (percentage < 70) {
    colorClass = 'bg-red-500';
    textColorClass = 'text-red-700';
  } else if (percentage < 85) {
    colorClass = 'bg-yellow-500';
    textColorClass = 'text-yellow-700';
  }

  const height = size === 'sm' ? 'h-1.5' : 'h-2';
  const textSize = size === 'sm' ? 'text-xs' : 'text-sm';

  return (
    <div className={`${className}`}>
      {showLabel && <div className={`${textSize} font-medium ${textColorClass} mb-1`}>Confidence: {percentage}%</div>}
      <div className={`w-full bg-gray-200 rounded-full ${height}`}>
        <div
          className={`${colorClass} ${height} rounded-full transition-all duration-300`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}

export function ConfidenceBadge({ confidence }: { confidence: number }) {
  const percentage = Math.round(confidence * 100);

  let badgeClass = 'bg-green-100 text-green-800';

  if (percentage < 70) {
    badgeClass = 'bg-red-100 text-red-800';
  } else if (percentage < 85) {
    badgeClass = 'bg-yellow-100 text-yellow-800';
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${badgeClass}`}>
      {percentage}%
    </span>
  );
}
