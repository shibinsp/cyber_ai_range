import { motion } from 'framer-motion'
import { LucideIcon, TrendingUp, TrendingDown } from 'lucide-react'
import { cn } from '@/utils/cn'
import { GlassCard } from './GlassCard'

interface StatsCardProps {
  title: string;
  value: string | number;
  change?: number;
  changeLabel?: string;
  icon: LucideIcon;
  color?: 'cyan' | 'purple' | 'green' | 'pink' | 'orange';
  loading?: boolean;
}

const colorStyles = {
  cyan: {
    icon: 'text-cyber-cyan',
    bg: 'bg-cyber-cyan/10',
    glow: 'shadow-glow-cyan',
  },
  purple: {
    icon: 'text-cyber-purple',
    bg: 'bg-cyber-purple/10',
    glow: 'shadow-glow-purple',
  },
  green: {
    icon: 'text-cyber-green',
    bg: 'bg-cyber-green/10',
    glow: 'shadow-glow-green',
  },
  pink: {
    icon: 'text-cyber-pink',
    bg: 'bg-cyber-pink/10',
    glow: 'shadow-glow-pink',
  },
  orange: {
    icon: 'text-cyber-orange',
    bg: 'bg-cyber-orange/10',
    glow: '',
  },
}

export function StatsCard({
  title,
  value,
  change,
  changeLabel,
  icon: Icon,
  color = 'cyan',
  loading = false,
}: StatsCardProps) {
  const isPositive = change !== undefined && change >= 0

  return (
    <GlassCard hoverable glow={color === 'orange' ? 'none' : color} className="relative">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm text-white/60 mb-1">{title}</p>
          {loading ? (
            <div className="h-8 w-24 bg-white/10 rounded animate-pulse" />
          ) : (
            <motion.p
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              className="text-2xl font-bold text-white font-display"
            >
              {typeof value === 'number' ? value.toLocaleString() : value}
            </motion.p>
          )}

          {change !== undefined && (
            <div className="flex items-center gap-1 mt-2">
              {isPositive ? (
                <TrendingUp className="w-4 h-4 text-cyber-green" />
              ) : (
                <TrendingDown className="w-4 h-4 text-status-critical" />
              )}
              <span
                className={cn(
                  'text-sm font-medium',
                  isPositive ? 'text-cyber-green' : 'text-status-critical'
                )}
              >
                {isPositive ? '+' : ''}{change}%
              </span>
              {changeLabel && (
                <span className="text-xs text-white/40 ml-1">{changeLabel}</span>
              )}
            </div>
          )}
        </div>

        <div className={cn('p-3 rounded-xl', colorStyles[color].bg)}>
          <Icon className={cn('w-6 h-6', colorStyles[color].icon)} />
        </div>
      </div>

      {/* Decorative elements */}
      <div
        className={cn(
          'absolute bottom-0 left-0 right-0 h-1 rounded-b-xl opacity-50',
          `bg-gradient-to-r from-transparent via-${color === 'cyan' ? 'cyber-cyan' : color === 'purple' ? 'cyber-purple' : color === 'green' ? 'cyber-green' : color === 'pink' ? 'cyber-pink' : 'cyber-orange'} to-transparent`
        )}
      />
    </GlassCard>
  )
}
