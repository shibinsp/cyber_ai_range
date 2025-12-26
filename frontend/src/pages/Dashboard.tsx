import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  Shield,
  ShieldAlert,
  Activity,
  Cpu,
  GraduationCap,
  Bug,
  TrendingUp,
  Clock,
  AlertTriangle,
  Zap,
  Globe,
} from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { StatsCard } from '@/components/common/StatsCard'
import { SeverityBadge } from '@/components/common/SeverityBadge'
import { dashboardApi } from '@/services/api'
import type { DashboardMetrics, ActivityItem, AIInsight } from '@/types'

// Mock data for initial demo
const mockMetrics: DashboardMetrics = {
  active_threats: 23,
  blocked_attacks: 1847,
  system_health: 94.5,
  ai_detection_rate: 97.2,
  training_completion: 68,
  vulnerability_score: 82,
  total_assets: 156,
  critical_vulnerabilities: 7,
}

const mockActivity: ActivityItem[] = [
  { id: '1', type: 'threat', title: 'Ransomware Attempt Blocked', description: 'Cryptolocker variant detected on workstation WS-045', severity: 'critical', timestamp: new Date().toISOString() },
  { id: '2', type: 'simulation', title: 'Phishing Simulation Complete', description: 'Campaign "Q4-Security-Test" finished with 73% click rate', severity: 'medium', timestamp: new Date(Date.now() - 300000).toISOString() },
  { id: '3', type: 'training', title: 'Training Milestone', description: 'John Smith completed "Incident Response Fundamentals"', severity: 'info', timestamp: new Date(Date.now() - 900000).toISOString() },
  { id: '4', type: 'vulnerability', title: 'Critical CVE Detected', description: 'CVE-2024-1234 found on 3 production servers', severity: 'high', timestamp: new Date(Date.now() - 1800000).toISOString() },
  { id: '5', type: 'threat', title: 'DDoS Attack Mitigated', description: 'Layer 7 attack blocked by WAF - 50k req/s peak', severity: 'high', timestamp: new Date(Date.now() - 3600000).toISOString() },
]

const mockInsights: AIInsight[] = [
  {
    id: '1',
    type: 'alert',
    priority: 'critical',
    title: 'Unusual Authentication Pattern',
    description: 'AI detected 47 failed login attempts from IP 192.168.1.100. Consider implementing IP-based blocking.',
    action: 'Review and block',
    created_at: new Date().toISOString(),
  },
  {
    id: '2',
    type: 'recommendation',
    priority: 'high',
    title: 'Security Patch Available',
    description: 'Critical vulnerability CVE-2024-1234 has a patch. 3 servers affected.',
    action: 'Apply patch',
    created_at: new Date().toISOString(),
  },
  {
    id: '3',
    type: 'prediction',
    priority: 'medium',
    title: 'Phishing Risk Elevated',
    description: 'Based on threat intel, phishing attacks targeting your industry are expected to increase.',
    action: 'Schedule training',
    created_at: new Date().toISOString(),
  },
]

export function DashboardPage() {
  const [currentTime, setCurrentTime] = useState(new Date())

  // Fetch metrics
  const { data: metrics, isLoading: metricsLoading } = useQuery({
    queryKey: ['dashboard-metrics'],
    queryFn: async () => {
      try {
        const response = await dashboardApi.getMetrics()
        return response.data
      } catch {
        return mockMetrics
      }
    },
    refetchInterval: 30000, // Refresh every 30 seconds
  })

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  const displayMetrics = metrics || mockMetrics

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Security Dashboard
          </h1>
          <p className="text-white/60 mt-1">
            Real-time threat monitoring and security analytics
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="text-right">
            <p className="text-sm text-white/60">System Time</p>
            <p className="text-lg font-mono text-cyber-cyan">
              {currentTime.toLocaleTimeString()}
            </p>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard
          title="Active Threats"
          value={displayMetrics.active_threats}
          change={-12}
          changeLabel="vs yesterday"
          icon={ShieldAlert}
          color="pink"
          loading={metricsLoading}
        />
        <StatsCard
          title="Attacks Blocked"
          value={displayMetrics.blocked_attacks}
          change={8}
          changeLabel="this week"
          icon={Shield}
          color="green"
          loading={metricsLoading}
        />
        <StatsCard
          title="AI Detection Rate"
          value={`${displayMetrics.ai_detection_rate}%`}
          change={2.3}
          changeLabel="improvement"
          icon={Cpu}
          color="cyan"
          loading={metricsLoading}
        />
        <StatsCard
          title="Training Progress"
          value={`${displayMetrics.training_completion}%`}
          change={5}
          changeLabel="this month"
          icon={GraduationCap}
          color="purple"
          loading={metricsLoading}
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Activity Feed */}
        <GlassCard className="lg:col-span-2" padding="none">
          <GlassCardHeader className="p-4 border-b border-white/10">
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <Activity className="w-5 h-5 text-cyber-cyan" />
                Live Activity Feed
              </div>
            </GlassCardTitle>
            <span className="text-xs text-white/40">Updated in real-time</span>
          </GlassCardHeader>

          <div className="divide-y divide-white/5">
            {mockActivity.map((item, index) => (
              <motion.div
                key={item.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="p-4 hover:bg-white/5 transition-colors cursor-pointer"
              >
                <div className="flex items-start gap-4">
                  <div className={`p-2 rounded-lg ${
                    item.type === 'threat' ? 'bg-status-critical/10' :
                    item.type === 'simulation' ? 'bg-cyber-purple/10' :
                    item.type === 'training' ? 'bg-cyber-green/10' :
                    'bg-status-high/10'
                  }`}>
                    {item.type === 'threat' ? <AlertTriangle className="w-4 h-4 text-status-critical" /> :
                     item.type === 'simulation' ? <Zap className="w-4 h-4 text-cyber-purple" /> :
                     item.type === 'training' ? <GraduationCap className="w-4 h-4 text-cyber-green" /> :
                     <Bug className="w-4 h-4 text-status-high" />}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <p className="font-medium text-white truncate">{item.title}</p>
                      {item.severity && (
                        <SeverityBadge severity={item.severity as 'critical' | 'high' | 'medium' | 'low' | 'info'} size="sm" />
                      )}
                    </div>
                    <p className="text-sm text-white/60 truncate">{item.description}</p>
                    <div className="flex items-center gap-1 mt-2 text-xs text-white/40">
                      <Clock className="w-3 h-3" />
                      {new Date(item.timestamp).toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>

        {/* AI Insights */}
        <GlassCard padding="none">
          <GlassCardHeader className="p-4 border-b border-white/10">
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <Cpu className="w-5 h-5 text-cyber-purple" />
                AI Insights
              </div>
            </GlassCardTitle>
          </GlassCardHeader>

          <div className="p-4 space-y-4">
            {mockInsights.map((insight, index) => (
              <motion.div
                key={insight.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`p-3 rounded-lg border ${
                  insight.priority === 'critical' ? 'bg-status-critical/5 border-status-critical/30' :
                  insight.priority === 'high' ? 'bg-status-high/5 border-status-high/30' :
                  'bg-cyber-cyan/5 border-cyber-cyan/30'
                }`}
              >
                <div className="flex items-start gap-2 mb-2">
                  <SeverityBadge
                    severity={insight.priority === 'critical' ? 'critical' : insight.priority === 'high' ? 'high' : 'medium'}
                    size="sm"
                    pulse={insight.priority === 'critical'}
                  />
                  <span className="text-xs text-white/40 capitalize">{insight.type}</span>
                </div>
                <p className="font-medium text-white text-sm mb-1">{insight.title}</p>
                <p className="text-xs text-white/60 mb-3">{insight.description}</p>
                {insight.action && (
                  <button className="text-xs font-medium text-cyber-cyan hover:text-cyber-cyan/80 transition-colors">
                    {insight.action} →
                  </button>
                )}
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* Bottom Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <GlassCard hoverable glow="green">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-cyber-green/10">
              <TrendingUp className="w-6 h-6 text-cyber-green" />
            </div>
            <div>
              <p className="text-sm text-white/60">System Health</p>
              <p className="text-2xl font-bold text-white">{displayMetrics.system_health}%</p>
            </div>
          </div>
        </GlassCard>

        <GlassCard hoverable glow="cyan">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-cyber-cyan/10">
              <Globe className="w-6 h-6 text-cyber-cyan" />
            </div>
            <div>
              <p className="text-sm text-white/60">Total Assets</p>
              <p className="text-2xl font-bold text-white">{displayMetrics.total_assets}</p>
            </div>
          </div>
        </GlassCard>

        <GlassCard hoverable glow="pink">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-status-critical/10">
              <Bug className="w-6 h-6 text-status-critical" />
            </div>
            <div>
              <p className="text-sm text-white/60">Critical Vulnerabilities</p>
              <p className="text-2xl font-bold text-white">{displayMetrics.critical_vulnerabilities}</p>
            </div>
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
