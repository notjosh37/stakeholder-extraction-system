import { format, formatDistanceToNow } from 'date-fns';

interface DateDisplayProps {
  date: string | Date | null;
  showRelative?: boolean;
  className?: string;
}

export function DateDisplay({ date, showRelative = false, className = '' }: DateDisplayProps) {
  if (!date) return <span className={`text-gray-400 ${className}`}>No date</span>;

  const dateObj = typeof date === 'string' ? new Date(date) : date;

  if (isNaN(dateObj.getTime())) {
    return <span className={`text-gray-400 ${className}`}>Invalid date</span>;
  }

  if (showRelative) {
    return (
      <span className={className} title={format(dateObj, 'PPpp')}>
        {formatDistanceToNow(dateObj, { addSuffix: true })}
      </span>
    );
  }

  return <span className={className}>{format(dateObj, 'PPP')}</span>;
}

export function DateTimeDisplay({ date, className = '' }: { date: string | Date | null; className?: string }) {
  if (!date) return <span className={`text-gray-400 ${className}`}>No date</span>;

  const dateObj = typeof date === 'string' ? new Date(date) : date;

  if (isNaN(dateObj.getTime())) {
    return <span className={`text-gray-400 ${className}`}>Invalid date</span>;
  }

  return <span className={className}>{format(dateObj, 'PPpp')}</span>;
}
