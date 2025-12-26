import { motion, HTMLMotionProps } from 'framer-motion'
import { cn } from '@/utils/cn'

interface GlassCardProps extends HTMLMotionProps<'div'> {
  children: React.ReactNode;
  className?: string;
  glow?: 'cyan' | 'purple' | 'green' | 'pink' | 'none';
  hoverable?: boolean;
  padding?: 'none' | 'sm' | 'md' | 'lg';
}

const glowStyles = {
  cyan: 'hover:shadow-glow-cyan hover:border-cyber-cyan/50',
  purple: 'hover:shadow-glow-purple hover:border-cyber-purple/50',
  green: 'hover:shadow-glow-green hover:border-cyber-green/50',
  pink: 'hover:shadow-glow-pink hover:border-cyber-pink/50',
  none: '',
}

const paddingStyles = {
  none: '',
  sm: 'p-3',
  md: 'p-4',
  lg: 'p-6',
}

export function GlassCard({
  children,
  className,
  glow = 'cyan',
  hoverable = false,
  padding = 'md',
  ...props
}: GlassCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={cn(
        'relative overflow-hidden rounded-xl',
        'bg-white/5 backdrop-blur-xl',
        'border border-white/10',
        hoverable && 'transition-all duration-300 cursor-pointer',
        hoverable && glowStyles[glow],
        hoverable && 'hover:bg-white/10 hover:scale-[1.02]',
        paddingStyles[padding],
        className
      )}
      {...props}
    >
      {/* Subtle gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-br from-white/5 via-transparent to-transparent pointer-events-none" />

      {/* Content */}
      <div className="relative z-10">{children}</div>
    </motion.div>
  )
}

export function GlassCardHeader({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn('flex items-center justify-between mb-4', className)}>
      {children}
    </div>
  )
}

export function GlassCardTitle({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <h3 className={cn('text-lg font-semibold text-white', className)}>
      {children}
    </h3>
  )
}
