import React from 'react';

type BadgeVariant = 'default' | 'success' | 'warning' | 'danger' | 'info' | 'secondary';

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  className?: string;
}

const variantStyles: Record<BadgeVariant, string> = {
  default: 'bg-gray-100 text-gray-800',
  success: 'bg-green-100 text-green-800',
  warning: 'bg-yellow-100 text-yellow-800',
  danger: 'bg-red-100 text-red-800',
  info: 'bg-blue-100 text-blue-800',
  secondary: 'bg-purple-100 text-purple-800',
};

export function Badge({ children, variant = 'default', className = '' }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${variantStyles[variant]} ${className}`}
    >
      {children}
    </span>
  );
}

// Specific badge variants for common use cases
export function SentimentBadge({ sentiment }: { sentiment: string }) {
  const variants: Record<string, BadgeVariant> = {
    positive: 'success',
    supportive: 'success',
    neutral: 'default',
    negative: 'danger',
    concerned: 'warning',
    angry: 'danger',
  };

  return <Badge variant={variants[sentiment.toLowerCase()] || 'default'}>{sentiment}</Badge>;
}

export function SeverityBadge({ severity }: { severity: string }) {
  const variants: Record<string, BadgeVariant> = {
    low: 'default',
    medium: 'info',
    high: 'warning',
    critical: 'danger',
  };

  return <Badge variant={variants[severity.toLowerCase()] || 'default'}>{severity}</Badge>;
}

export function StatusBadge({ status }: { status: string }) {
  const variants: Record<string, BadgeVariant> = {
    open: 'warning',
    pending: 'warning',
    in_progress: 'info',
    completed: 'success',
    overdue: 'danger',
    cancelled: 'secondary',
  };

  const label = status.replace('_', ' ');
  return <Badge variant={variants[status.toLowerCase()] || 'default'}>{label}</Badge>;
}
