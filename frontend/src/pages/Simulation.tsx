import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Crosshair,
  Play,
  Plus,
  Clock,
  Target,
  Shield,
  Zap,
  AlertTriangle,
  CheckCircle,
  ChevronRight,
} from 'lucide-react'
import { GlassCard } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { StatusBadge } from '@/components/common/SeverityBadge'
import { cn } from '@/utils/cn'

interface Scenario {
  id: string;
  name: string;
  description: string;
  type: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  duration: number;
  icon: React.ReactNode;
}

const scenarios: Scenario[] = [
  {
    id: 'ransomware',
    name: 'Ransomware Attack',
    description: 'Simulate a ransomware attack including initial access, lateral movement, and encryption',
    type: 'ransomware',
    difficulty: 'intermediate',
    duration: 60,
    icon: <AlertTriangle className="w-6 h-6" />,
  },
  {
    id: 'phishing',
    name: 'Phishing Campaign',
    description: 'Execute a controlled phishing campaign to test user awareness',
    type: 'phishing',
    difficulty: 'beginner',
    duration: 30,
    icon: <Target className="w-6 h-6" />,
  },
  {
    id: 'apt',
    name: 'APT Campaign',
    description: 'Multi-stage Advanced Persistent Threat simulation with stealth tactics',
    type: 'apt',
    difficulty: 'expert',
    duration: 120,
    icon: <Crosshair className="w-6 h-6" />,
  },
  {
    id: 'ddos',
    name: 'DDoS Attack',
    description: 'Test infrastructure resilience against distributed denial of service',
    type: 'ddos',
    difficulty: 'intermediate',
    duration: 45,
    icon: <Zap className="w-6 h-6" />,
  },
]

const recentSimulations = [
  { id: '1', name: 'Phishing Test Q4', status: 'completed', progress: 100, date: '2024-01-15' },
  { id: '2', name: 'Ransomware Drill', status: 'running', progress: 67, date: '2024-01-20' },
  { id: '3', name: 'SQL Injection Test', status: 'draft', progress: 0, date: '2024-01-22' },
]

const difficultyColors = {
  beginner: 'text-cyber-green border-cyber-green/30 bg-cyber-green/10',
  intermediate: 'text-status-medium border-status-medium/30 bg-status-medium/10',
  advanced: 'text-status-high border-status-high/30 bg-status-high/10',
  expert: 'text-status-critical border-status-critical/30 bg-status-critical/10',
}

export function SimulationPage() {
  const [selectedScenario, setSelectedScenario] = useState<string | null>(null)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Threat Simulation Lab
          </h1>
          <p className="text-white/60 mt-1">
            Execute realistic attack scenarios in a safe environment
          </p>
        </div>
        <NeonButton variant="cyan" icon={<Plus className="w-4 h-4" />}>
          Create Custom Scenario
        </NeonButton>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Scenario Library */}
        <div className="lg:col-span-2 space-y-4">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Shield className="w-5 h-5 text-cyber-cyan" />
            Scenario Library
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {scenarios.map((scenario) => (
              <motion.div
                key={scenario.id}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <GlassCard
                  hoverable
                  glow={selectedScenario === scenario.id ? 'cyan' : 'none'}
                  className={cn(
                    'cursor-pointer transition-all',
                    selectedScenario === scenario.id && 'border-cyber-cyan/50'
                  )}
                  onClick={() => setSelectedScenario(scenario.id)}
                >
                  <div className="flex items-start gap-4">
                    <div className={cn(
                      'p-3 rounded-xl',
                      scenario.difficulty === 'beginner' ? 'bg-cyber-green/10 text-cyber-green' :
                      scenario.difficulty === 'intermediate' ? 'bg-status-medium/10 text-status-medium' :
                      scenario.difficulty === 'advanced' ? 'bg-status-high/10 text-status-high' :
                      'bg-status-critical/10 text-status-critical'
                    )}>
                      {scenario.icon}
                    </div>
                    <div className="flex-1">
                      <h3 className="font-semibold text-white mb-1">{scenario.name}</h3>
                      <p className="text-sm text-white/60 mb-3">{scenario.description}</p>
                      <div className="flex items-center gap-3">
                        <span className={cn(
                          'px-2 py-0.5 text-xs font-medium rounded-full border',
                          difficultyColors[scenario.difficulty]
                        )}>
                          {scenario.difficulty}
                        </span>
                        <span className="text-xs text-white/40 flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {scenario.duration} min
                        </span>
                      </div>
                    </div>
                  </div>
                </GlassCard>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Recent Simulations */}
        <div className="space-y-4">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Clock className="w-5 h-5 text-cyber-purple" />
            Recent Simulations
          </h2>

          <GlassCard padding="none">
            <div className="divide-y divide-white/5">
              {recentSimulations.map((sim) => (
                <div
                  key={sim.id}
                  className="p-4 hover:bg-white/5 transition-colors cursor-pointer group"
                >
                  <div className="flex items-center justify-between mb-2">
                    <p className="font-medium text-white">{sim.name}</p>
                    <ChevronRight className="w-4 h-4 text-white/40 group-hover:text-white/60 transition-colors" />
                  </div>
                  <div className="flex items-center gap-3">
                    <StatusBadge status={sim.status as 'draft' | 'running' | 'completed'} size="sm" />
                    <span className="text-xs text-white/40">{sim.date}</span>
                  </div>
                  {sim.status === 'running' && (
                    <div className="mt-3">
                      <div className="flex items-center justify-between text-xs mb-1">
                        <span className="text-white/60">Progress</span>
                        <span className="text-cyber-cyan">{sim.progress}%</span>
                      </div>
                      <div className="h-1.5 bg-white/10 rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${sim.progress}%` }}
                          className="h-full bg-gradient-to-r from-cyber-cyan to-cyber-purple rounded-full"
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </GlassCard>

          {/* Quick Stats */}
          <GlassCard>
            <h3 className="text-sm font-medium text-white/60 mb-4">This Month</h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center">
                <p className="text-2xl font-bold text-cyber-cyan">12</p>
                <p className="text-xs text-white/60">Simulations Run</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-cyber-green">78%</p>
                <p className="text-xs text-white/60">Avg Detection</p>
              </div>
            </div>
          </GlassCard>
        </div>
      </div>

      {/* Selected Scenario Actions */}
      {selectedScenario && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
        >
          <GlassCard className="flex items-center gap-4">
            <div className="flex items-center gap-3">
              <CheckCircle className="w-5 h-5 text-cyber-green" />
              <span className="text-white font-medium">
                {scenarios.find(s => s.id === selectedScenario)?.name} selected
              </span>
            </div>
            <div className="flex items-center gap-2">
              <NeonButton variant="ghost" size="sm" onClick={() => setSelectedScenario(null)}>
                Cancel
              </NeonButton>
              <NeonButton variant="cyan" size="sm" icon={<Play className="w-4 h-4" />}>
                Start Simulation
              </NeonButton>
            </div>
          </GlassCard>
        </motion.div>
      )}
    </div>
  )
}
