import { forwardRef } from 'react'
import { motion, HTMLMotionProps } from 'framer-motion'
import { Loader2 } from 'lucide-react'
import { cn } from '@/utils/cn'

type MotionButtonProps = Omit<HTMLMotionProps<'button'>, 'children'>

interface NeonButtonProps extends MotionButtonProps {
  variant?: 'cyan' | 'purple' | 'green' | 'pink' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: React.ReactNode;
  children?: React.ReactNode;
}

const variantStyles = {
  cyan: 'bg-gradient-to-r from-cyber-cyan/20 to-cyber-blue/20 border-cyber-cyan/50 hover:border-cyber-cyan hover:shadow-glow-cyan text-cyber-cyan',
  purple: 'bg-gradient-to-r from-cyber-purple/20 to-cyber-pink/20 border-cyber-purple/50 hover:border-cyber-purple hover:shadow-glow-purple text-cyber-purple',
  green: 'bg-gradient-to-r from-cyber-green/20 to-emerald-500/20 border-cyber-green/50 hover:border-cyber-green hover:shadow-glow-green text-cyber-green',
  pink: 'bg-gradient-to-r from-cyber-pink/20 to-rose-500/20 border-cyber-pink/50 hover:border-cyber-pink hover:shadow-glow-pink text-cyber-pink',
  danger: 'bg-gradient-to-r from-status-critical/20 to-cyber-pink/20 border-status-critical/50 hover:border-status-critical text-status-critical',
  ghost: 'bg-transparent border-white/20 hover:border-white/40 hover:bg-white/5 text-white/80',
}

const sizeStyles = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-sm',
  lg: 'px-6 py-3 text-base',
}

export const NeonButton = forwardRef<HTMLButtonElement, NeonButtonProps>(
  ({ className, variant = 'cyan', size = 'md', loading, disabled, icon, children, ...props }, ref) => {
    return (
      <motion.button
        ref={ref}
        whileHover={{ scale: disabled || loading ? 1 : 1.02 }}
        whileTap={{ scale: disabled || loading ? 1 : 0.98 }}
        className={cn(
          'relative inline-flex items-center justify-center gap-2',
          'rounded-lg border font-medium',
          'transition-all duration-300',
          'disabled:opacity-50 disabled:cursor-not-allowed',
          variantStyles[variant],
          sizeStyles[size],
          className
        )}
        disabled={disabled || loading}
        {...props}
      >
        {loading ? (
          <Loader2 className="w-4 h-4 animate-spin" />
        ) : icon ? (
          <span className="w-4 h-4">{icon}</span>
        ) : null}
        {children}
      </motion.button>
    )
  }
)

NeonButton.displayName = 'NeonButton'
