import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Shield,
  AlertTriangle,
  Search,
  Filter,
  Download,
  RefreshCw,
  ExternalLink,
  ChevronRight,
  TrendingUp,
  TrendingDown,
  Play,
  Loader2,
} from 'lucide-react'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { vulnerabilitiesApi, reportsApi } from '@/services/api'

interface Vulnerability {
  id: string
  cve_id: string
  title: string
  severity: 'critical' | 'high' | 'medium' | 'low'
  cvss_score: number
  status: 'open' | 'in_progress' | 'resolved' | 'accepted'
  affected_asset: string
  discovered_at: string
  description: string
}

interface VulnStats {
  total: number
  by_severity: {
    critical: number
    high: number
    medium: number
    low: number
  }
  by_status: {
    open: number
    in_progress: number
    resolved: number
    accepted: number
  }
}

const severityColors = {
  critical: 'bg-status-critical/10 text-status-critical border-status-critical/30',
  high: 'bg-status-high/10 text-status-high border-status-high/30',
  medium: 'bg-status-medium/10 text-status-medium border-status-medium/30',
  low: 'bg-cyber-green/10 text-cyber-green border-cyber-green/30',
}

const statusColors = {
  open: 'bg-status-critical/10 text-status-critical',
  in_progress: 'bg-status-medium/10 text-status-medium',
  resolved: 'bg-cyber-green/10 text-cyber-green',
  accepted: 'bg-cyber-purple/10 text-cyber-purple',
}

export function VulnerabilitiesPage() {
  const [vulnerabilities, setVulnerabilities] = useState<Vulnerability[]>([])
  const [stats, setStats] = useState<VulnStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [scanning, setScanning] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [severityFilter, setSeverityFilter] = useState<string>('all')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [scanTarget, setScanTarget] = useState('192.168.1.0/24')

  useEffect(() => {
    loadData()
  }, [severityFilter, statusFilter])

  const loadData = async () => {
    setLoading(true)
    try {
      const [vulnsRes, statsRes] = await Promise.all([
        vulnerabilitiesApi.list({
          severity: severityFilter !== 'all' ? severityFilter : undefined,
          status: statusFilter !== 'all' ? statusFilter : undefined,
          limit: 100,
        }),
        vulnerabilitiesApi.getStats(),
      ])
      setVulnerabilities(vulnsRes.data)
      setStats(statsRes.data)
    } catch (error) {
      console.error('Failed to load vulnerabilities:', error)
    } finally {
      setLoading(false)
    }
  }

  const startScan = async () => {
    setScanning(true)
    try {
      await vulnerabilitiesApi.scan(scanTarget, 'full')
      // Refresh data after scan starts
      setTimeout(loadData, 2000)
    } catch (error) {
      console.error('Failed to start scan:', error)
    } finally {
      setScanning(false)
    }
  }

  const exportReport = async () => {
    try {
      await reportsApi.generate('vulnerability_assessment', 'pdf', 'Vulnerability Assessment Report')
    } catch (error) {
      console.error('Failed to generate report:', error)
    }
  }

  const filteredVulns = vulnerabilities.filter(vuln => {
    const matchesSearch = vuln.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         vuln.cve_id.toLowerCase().includes(searchQuery.toLowerCase())
    return matchesSearch
  })

  const displayStats = stats || {
    total: 0,
    by_severity: { critical: 0, high: 0, medium: 0, low: 0 },
    by_status: { open: 0, in_progress: 0, resolved: 0, accepted: 0 },
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Vulnerability Management
          </h1>
          <p className="text-white/60 mt-1">
            Track, prioritize, and remediate security vulnerabilities
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={scanTarget}
              onChange={(e) => setScanTarget(e.target.value)}
              placeholder="Target (IP/CIDR)"
              className="px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white text-sm w-40"
            />
            <NeonButton
              variant="ghost"
              icon={scanning ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
              onClick={startScan}
              disabled={scanning}
            >
              {scanning ? 'Scanning...' : 'Scan Now'}
            </NeonButton>
          </div>
          <NeonButton variant="cyan" icon={<Download className="w-4 h-4" />} onClick={exportReport}>
            Export Report
          </NeonButton>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <GlassCard className="text-center">
          <p className="text-3xl font-bold text-status-critical">{displayStats.by_severity.critical}</p>
          <p className="text-sm text-white/60">Critical</p>
        </GlassCard>
        <GlassCard className="text-center">
          <p className="text-3xl font-bold text-status-high">{displayStats.by_severity.high}</p>
          <p className="text-sm text-white/60">High</p>
        </GlassCard>
        <GlassCard className="text-center">
          <p className="text-3xl font-bold text-status-medium">{displayStats.by_severity.medium}</p>
          <p className="text-sm text-white/60">Medium</p>
        </GlassCard>
        <GlassCard className="text-center">
          <p className="text-3xl font-bold text-cyber-green">{displayStats.by_severity.low}</p>
          <p className="text-sm text-white/60">Low</p>
        </GlassCard>
        <GlassCard className="text-center">
          <p className="text-3xl font-bold text-cyber-cyan">{displayStats.total}</p>
          <p className="text-sm text-white/60">Total</p>
        </GlassCard>
      </div>

      {/* Filters */}
      <GlassCard>
        <div className="flex flex-wrap items-center gap-4">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/40" />
            <input
              type="text"
              placeholder="Search by CVE or title..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className={cn(
                'w-full pl-10 pr-4 py-2 rounded-lg',
                'bg-white/5 border border-white/10',
                'text-white placeholder:text-white/40',
                'focus:outline-none focus:border-cyber-cyan/50'
              )}
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-white/40" />
            <select
              value={severityFilter}
              onChange={(e) => setSeverityFilter(e.target.value)}
              className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-cyber-cyan/50"
            >
              <option value="all">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>

            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-cyber-cyan/50"
            >
              <option value="all">All Status</option>
              <option value="open">Open</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="accepted">Accepted</option>
            </select>

            <NeonButton variant="ghost" icon={<RefreshCw className="w-4 h-4" />} onClick={loadData}>
              Refresh
            </NeonButton>
          </div>
        </div>
      </GlassCard>

      {/* Vulnerability List */}
      <GlassCard padding="none">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 text-cyber-cyan animate-spin" />
          </div>
        ) : filteredVulns.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-white/40">
            <Shield className="w-12 h-12 mb-3 opacity-50" />
            <p>No vulnerabilities found</p>
            <p className="text-sm">Run a scan to discover vulnerabilities</p>
          </div>
        ) : (
          <div className="divide-y divide-white/5">
            {filteredVulns.map((vuln, index) => (
              <motion.div
                key={vuln.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                className="p-4 hover:bg-white/5 transition-colors cursor-pointer group"
              >
                <div className="flex items-start gap-4">
                  <div className={cn(
                    'p-2 rounded-lg',
                    vuln.severity === 'critical' ? 'bg-status-critical/10' :
                    vuln.severity === 'high' ? 'bg-status-high/10' :
                    vuln.severity === 'medium' ? 'bg-status-medium/10' :
                    'bg-cyber-green/10'
                  )}>
                    <AlertTriangle className={cn(
                      'w-5 h-5',
                      vuln.severity === 'critical' ? 'text-status-critical' :
                      vuln.severity === 'high' ? 'text-status-high' :
                      vuln.severity === 'medium' ? 'text-status-medium' :
                      'text-cyber-green'
                    )} />
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 mb-1">
                      <span className="font-mono text-sm text-cyber-cyan">{vuln.cve_id}</span>
                      <span className={cn(
                        'px-2 py-0.5 text-xs font-medium rounded-full border',
                        severityColors[vuln.severity]
                      )}>
                        {vuln.severity.toUpperCase()}
                      </span>
                      <span className={cn(
                        'px-2 py-0.5 text-xs font-medium rounded-full',
                        statusColors[vuln.status]
                      )}>
                        {vuln.status.replace('_', ' ')}
                      </span>
                    </div>
                    <h3 className="font-medium text-white mb-1 truncate">{vuln.title}</h3>
                    <p className="text-sm text-white/60 line-clamp-1">{vuln.description}</p>

                    <div className="flex items-center gap-4 mt-2 text-xs text-white/40">
                      <span className="flex items-center gap-1">
                        <Shield className="w-3 h-3" />
                        CVSS: <span className={cn(
                          'font-bold',
                          vuln.cvss_score >= 9 ? 'text-status-critical' :
                          vuln.cvss_score >= 7 ? 'text-status-high' :
                          vuln.cvss_score >= 4 ? 'text-status-medium' :
                          'text-cyber-green'
                        )}>{vuln.cvss_score}</span>
                      </span>
                      <span>Asset: {vuln.affected_asset}</span>
                      <span>Discovered: {new Date(vuln.discovered_at).toLocaleDateString()}</span>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <a
                      href={`https://nvd.nist.gov/vuln/detail/${vuln.cve_id}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="p-2 rounded-lg hover:bg-white/10 text-white/40 hover:text-white transition-colors"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <ExternalLink className="w-4 h-4" />
                    </a>
                    <ChevronRight className="w-5 h-5 text-white/40 group-hover:text-white transition-colors" />
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </GlassCard>

      {/* Trend Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <TrendingDown className="w-5 h-5 text-cyber-green" />
                Vulnerability Trend
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="h-48 flex items-center justify-center text-white/40">
            <p>Chart visualization coming soon</p>
          </div>
        </GlassCard>

        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-cyber-cyan" />
                Remediation Progress
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-white/60">Critical</span>
                <span className="text-status-critical">
                  {displayStats.by_severity.critical > 0
                    ? Math.round((displayStats.by_status.resolved / displayStats.by_severity.critical) * 100)
                    : 100}%
                </span>
              </div>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div
                  className="h-full bg-status-critical rounded-full"
                  style={{ width: `${displayStats.by_severity.critical > 0 ? Math.round((displayStats.by_status.resolved / displayStats.by_severity.critical) * 100) : 100}%` }}
                />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-white/60">High</span>
                <span className="text-status-high">60%</span>
              </div>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full w-3/5 bg-status-high rounded-full" />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-white/60">Medium</span>
                <span className="text-status-medium">80%</span>
              </div>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full w-4/5 bg-status-medium rounded-full" />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-white/60">Low</span>
                <span className="text-cyber-green">95%</span>
              </div>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full w-[95%] bg-cyber-green rounded-full" />
              </div>
            </div>
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
