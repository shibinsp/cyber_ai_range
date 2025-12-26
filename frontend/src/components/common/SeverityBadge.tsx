import { cn } from '@/utils/cn'

interface SeverityBadgeProps {
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  size?: 'sm' | 'md' | 'lg';
  pulse?: boolean;
}

const severityStyles = {
  critical: {
    bg: 'bg-status-critical/20',
    text: 'text-status-critical',
    border: 'border-status-critical/50',
    pulse: 'animate-pulse',
  },
  high: {
    bg: 'bg-status-high/20',
    text: 'text-status-high',
    border: 'border-status-high/50',
    pulse: '',
  },
  medium: {
    bg: 'bg-status-medium/20',
    text: 'text-status-medium',
    border: 'border-status-medium/50',
    pulse: '',
  },
  low: {
    bg: 'bg-status-low/20',
    text: 'text-status-low',
    border: 'border-status-low/50',
    pulse: '',
  },
  info: {
    bg: 'bg-status-info/20',
    text: 'text-status-info',
    border: 'border-status-info/50',
    pulse: '',
  },
}

const sizeStyles = {
  sm: 'px-1.5 py-0.5 text-xs',
  md: 'px-2 py-1 text-xs',
  lg: 'px-3 py-1.5 text-sm',
}

export function SeverityBadge({ severity, size = 'md', pulse = false }: SeverityBadgeProps) {
  const styles = severityStyles[severity]

  return (
    <span
      className={cn(
        'inline-flex items-center font-medium rounded-full border',
        styles.bg,
        styles.text,
        styles.border,
        sizeStyles[size],
        pulse && severity === 'critical' && styles.pulse
      )}
    >
      {pulse && severity === 'critical' && (
        <span className="w-2 h-2 bg-status-critical rounded-full mr-1.5 animate-ping" />
      )}
      {severity.toUpperCase()}
    </span>
  )
}

export function StatusBadge({
  status,
  size = 'md',
}: {
  status: 'active' | 'investigating' | 'contained' | 'resolved' | 'running' | 'completed' | 'failed' | 'draft' | 'paused';
  size?: 'sm' | 'md' | 'lg';
}) {
  const statusStyles: Record<string, { bg: string; text: string; border: string }> = {
    active: { bg: 'bg-cyber-cyan/20', text: 'text-cyber-cyan', border: 'border-cyber-cyan/50' },
    investigating: { bg: 'bg-status-medium/20', text: 'text-status-medium', border: 'border-status-medium/50' },
    contained: { bg: 'bg-cyber-purple/20', text: 'text-cyber-purple', border: 'border-cyber-purple/50' },
    resolved: { bg: 'bg-cyber-green/20', text: 'text-cyber-green', border: 'border-cyber-green/50' },
    running: { bg: 'bg-cyber-cyan/20', text: 'text-cyber-cyan', border: 'border-cyber-cyan/50' },
    completed: { bg: 'bg-cyber-green/20', text: 'text-cyber-green', border: 'border-cyber-green/50' },
    failed: { bg: 'bg-status-critical/20', text: 'text-status-critical', border: 'border-status-critical/50' },
    draft: { bg: 'bg-white/10', text: 'text-white/60', border: 'border-white/20' },
    paused: { bg: 'bg-status-medium/20', text: 'text-status-medium', border: 'border-status-medium/50' },
  }

  const styles = statusStyles[status] || statusStyles.draft

  return (
    <span
      className={cn(
        'inline-flex items-center font-medium rounded-full border',
        styles.bg,
        styles.text,
        styles.border,
        sizeStyles[size]
      )}
    >
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  )
}
