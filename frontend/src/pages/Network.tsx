import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Network,
  Server,
  Monitor,
  Smartphone,
  Cloud,
  Database,
  Router,
  Shield,
  AlertTriangle,
  CheckCircle,
  Search,
  Filter,
  Plus,
  RefreshCw,
  Wifi,
  Globe,
  Play,
  Loader2,
  XCircle,
} from 'lucide-react'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { assetsApi } from '@/services/api'

interface Asset {
  id: string
  hostname: string
  ip_address: string
  mac_address?: string
  os?: string
  status: 'online' | 'offline' | 'unknown'
  open_ports: number[]
  services: string[]
  vulnerabilities: number
  last_seen: string
  asset_type?: string
}

interface ScanResult {
  id: string
  scan_type: string
  target: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  progress: number
  started_at: string
  hosts_found: number
}

interface AssetStats {
  total_assets: number
  by_status: {
    online: number
    offline: number
    unknown: number
  }
  total_open_ports: number
  total_services: number
}

const assetIcons: Record<string, typeof Server> = {
  server: Server,
  workstation: Monitor,
  network_device: Router,
  cloud: Cloud,
  database: Database,
  iot: Smartphone,
  unknown: Globe,
}

export function NetworkPage() {
  const [assets, setAssets] = useState<Asset[]>([])
  const [scans, setScans] = useState<ScanResult[]>([])
  const [stats, setStats] = useState<AssetStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [scanning, setScanning] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [typeFilter, setTypeFilter] = useState<string>('all')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [selectedAsset, setSelectedAsset] = useState<Asset | null>(null)
  const [scanTarget, setScanTarget] = useState('192.168.1.0/24')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const [assetsRes, scansRes, statsRes] = await Promise.all([
        assetsApi.getDiscovered(100),
        assetsApi.getAllScans(),
        assetsApi.getStats(),
      ])
      setAssets(assetsRes.data)
      setScans(scansRes.data)
      setStats(statsRes.data)
    } catch (error) {
      console.error('Failed to load network data:', error)
    } finally {
      setLoading(false)
    }
  }

  const startScan = async () => {
    setScanning(true)
    try {
      await assetsApi.scan(scanTarget, 'port_scan')
      // Refresh data after scan starts
      setTimeout(loadData, 2000)
    } catch (error) {
      console.error('Failed to start scan:', error)
    } finally {
      setScanning(false)
    }
  }

  const quickScan = async () => {
    setScanning(true)
    try {
      await assetsApi.quickScan(scanTarget)
      setTimeout(loadData, 1000)
    } catch (error) {
      console.error('Failed to quick scan:', error)
    } finally {
      setScanning(false)
    }
  }

  const getAssetType = (asset: Asset): string => {
    if (asset.asset_type) return asset.asset_type
    // Heuristic-based type detection
    const services = asset.services.map(s => s.toLowerCase())
    if (services.some(s => s.includes('ssh') || s.includes('http'))) return 'server'
    if (services.some(s => s.includes('rdp') || s.includes('smb'))) return 'workstation'
    if (services.some(s => s.includes('mysql') || s.includes('postgres'))) return 'database'
    if (services.some(s => s.includes('snmp') || s.includes('telnet'))) return 'network_device'
    return 'unknown'
  }

  const filteredAssets = assets.filter(asset => {
    const matchesSearch = asset.hostname.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         asset.ip_address.toLowerCase().includes(searchQuery.toLowerCase())
    const assetType = getAssetType(asset)
    const matchesType = typeFilter === 'all' || assetType === typeFilter
    const matchesStatus = statusFilter === 'all' || asset.status === statusFilter
    return matchesSearch && matchesType && matchesStatus
  })

  const displayStats = stats || {
    total_assets: 0,
    by_status: { online: 0, offline: 0, unknown: 0 },
    total_open_ports: 0,
    total_services: 0,
  }

  // Group assets by subnet for network zones
  const networkZones = assets.reduce((acc, asset) => {
    const subnet = asset.ip_address.split('.').slice(0, 3).join('.') + '.0/24'
    if (!acc[subnet]) {
      acc[subnet] = { assets: 0, vulnerable: 0 }
    }
    acc[subnet].assets++
    if (asset.vulnerabilities > 0) acc[subnet].vulnerable++
    return acc
  }, {} as Record<string, { assets: number; vulnerable: number }>)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Network Topology
          </h1>
          <p className="text-white/60 mt-1">
            Monitor and manage network assets and infrastructure
          </p>
        </div>
        <div className="flex items-center gap-3">
          <input
            type="text"
            value={scanTarget}
            onChange={(e) => setScanTarget(e.target.value)}
            placeholder="Target (IP/CIDR)"
            className="px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white text-sm w-40"
          />
          <NeonButton
            variant="ghost"
            icon={scanning ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
            onClick={startScan}
            disabled={scanning}
          >
            {scanning ? 'Scanning...' : 'Discover Assets'}
          </NeonButton>
          <NeonButton variant="cyan" icon={<Play className="w-4 h-4" />} onClick={quickScan} disabled={scanning}>
            Quick Scan
          </NeonButton>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <GlassCard className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Globe className="w-5 h-5 text-cyber-cyan" />
          </div>
          <p className="text-2xl font-bold text-white">{displayStats.total_assets}</p>
          <p className="text-xs text-white/60">Total Assets</p>
        </GlassCard>
        <GlassCard className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <CheckCircle className="w-5 h-5 text-cyber-green" />
          </div>
          <p className="text-2xl font-bold text-cyber-green">{displayStats.by_status.online}</p>
          <p className="text-xs text-white/60">Online</p>
        </GlassCard>
        <GlassCard className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <XCircle className="w-5 h-5 text-white/40" />
          </div>
          <p className="text-2xl font-bold text-white/60">{displayStats.by_status.offline}</p>
          <p className="text-xs text-white/60">Offline</p>
        </GlassCard>
        <GlassCard className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Wifi className="w-5 h-5 text-cyber-purple" />
          </div>
          <p className="text-2xl font-bold text-cyber-purple">{displayStats.total_open_ports}</p>
          <p className="text-xs text-white/60">Open Ports</p>
        </GlassCard>
        <GlassCard className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Shield className="w-5 h-5 text-status-critical" />
          </div>
          <p className="text-2xl font-bold text-status-critical">
            {assets.filter(a => a.vulnerabilities > 0).length}
          </p>
          <p className="text-xs text-white/60">Vulnerable</p>
        </GlassCard>
      </div>

      {/* Active Scans */}
      {scans.filter(s => s.status === 'running').length > 0 && (
        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <Loader2 className="w-5 h-5 text-cyber-cyan animate-spin" />
                Active Scans
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="space-y-3">
            {scans.filter(s => s.status === 'running').map((scan) => (
              <div key={scan.id} className="p-3 rounded-lg bg-white/5">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-white font-medium">{scan.target}</span>
                  <span className="text-xs text-cyber-cyan">{scan.scan_type}</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-cyber-cyan rounded-full transition-all"
                      style={{ width: `${scan.progress}%` }}
                    />
                  </div>
                  <span className="text-xs text-white/60">{scan.progress}%</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Network Zones */}
        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <Network className="w-5 h-5 text-cyber-purple" />
                Network Zones
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="w-6 h-6 text-cyber-cyan animate-spin" />
            </div>
          ) : Object.keys(networkZones).length === 0 ? (
            <div className="text-center py-8 text-white/40">
              <Network className="w-8 h-8 mx-auto mb-2 opacity-50" />
              <p className="text-sm">No networks discovered</p>
              <p className="text-xs">Run a scan to discover assets</p>
            </div>
          ) : (
            <div className="space-y-3">
              {Object.entries(networkZones).map(([subnet, data]) => (
                <div
                  key={subnet}
                  className="p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors cursor-pointer"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-white">{subnet}</span>
                    <span className={cn(
                      'w-2 h-2 rounded-full',
                      data.vulnerable > 0 ? 'bg-status-critical' : 'bg-cyber-green'
                    )} />
                  </div>
                  <div className="flex items-center justify-between text-xs text-white/60">
                    <span className="font-mono">{data.assets} assets</span>
                    {data.vulnerable > 0 && (
                      <span className="text-status-critical">{data.vulnerable} vulnerable</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </GlassCard>

        {/* Asset List */}
        <div className="lg:col-span-2 space-y-4">
          {/* Filters */}
          <GlassCard>
            <div className="flex flex-wrap items-center gap-4">
              <div className="relative flex-1 min-w-[200px]">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/40" />
                <input
                  type="text"
                  placeholder="Search assets..."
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
                  value={typeFilter}
                  onChange={(e) => setTypeFilter(e.target.value)}
                  className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-sm focus:outline-none"
                >
                  <option value="all">All Types</option>
                  <option value="server">Servers</option>
                  <option value="workstation">Workstations</option>
                  <option value="network_device">Network Devices</option>
                  <option value="cloud">Cloud</option>
                  <option value="database">Databases</option>
                  <option value="iot">IoT</option>
                </select>

                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-sm focus:outline-none"
                >
                  <option value="all">All Status</option>
                  <option value="online">Online</option>
                  <option value="offline">Offline</option>
                  <option value="unknown">Unknown</option>
                </select>

                <NeonButton variant="ghost" icon={<RefreshCw className="w-4 h-4" />} onClick={loadData}>
                  Refresh
                </NeonButton>
              </div>
            </div>
          </GlassCard>

          {/* Assets Grid */}
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="w-8 h-8 text-cyber-cyan animate-spin" />
            </div>
          ) : filteredAssets.length === 0 ? (
            <GlassCard>
              <div className="flex flex-col items-center justify-center py-12 text-white/40">
                <Globe className="w-12 h-12 mb-3 opacity-50" />
                <p>No assets found</p>
                <p className="text-sm">Run a network scan to discover assets</p>
              </div>
            </GlassCard>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {filteredAssets.map((asset, index) => {
                const assetType = getAssetType(asset)
                const Icon = assetIcons[assetType] || Globe
                return (
                  <motion.div
                    key={asset.id}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: index * 0.05 }}
                  >
                    <GlassCard
                      hoverable
                      className="cursor-pointer"
                      onClick={() => setSelectedAsset(asset)}
                    >
                      <div className="flex items-start gap-3">
                        <div className={cn(
                          'p-2 rounded-lg',
                          asset.status === 'online' ? 'bg-cyber-green/10' :
                          asset.status === 'offline' ? 'bg-white/10' :
                          'bg-status-medium/10'
                        )}>
                          <Icon className={cn(
                            'w-5 h-5',
                            asset.status === 'online' ? 'text-cyber-green' :
                            asset.status === 'offline' ? 'text-white/40' :
                            'text-status-medium'
                          )} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 mb-1">
                            <h4 className="font-medium text-white truncate">{asset.hostname || 'Unknown'}</h4>
                            <span className={cn(
                              'w-2 h-2 rounded-full',
                              asset.status === 'online' ? 'bg-cyber-green' :
                              asset.status === 'offline' ? 'bg-white/40' :
                              'bg-status-medium'
                            )} />
                          </div>
                          <p className="text-sm font-mono text-white/60">{asset.ip_address}</p>
                          <div className="flex items-center gap-3 mt-2 text-xs text-white/40">
                            <span>{asset.os || 'Unknown OS'}</span>
                            <span>{asset.open_ports.length} ports</span>
                            {asset.vulnerabilities > 0 && (
                              <span className="text-status-critical">
                                {asset.vulnerabilities} vulns
                              </span>
                            )}
                          </div>
                          {asset.services.length > 0 && (
                            <div className="flex flex-wrap gap-1 mt-2">
                              {asset.services.slice(0, 3).map((service, i) => (
                                <span key={i} className="px-1.5 py-0.5 text-xs bg-white/5 rounded text-white/60">
                                  {service}
                                </span>
                              ))}
                              {asset.services.length > 3 && (
                                <span className="px-1.5 py-0.5 text-xs bg-white/5 rounded text-white/60">
                                  +{asset.services.length - 3}
                                </span>
                              )}
                            </div>
                          )}
                        </div>
                      </div>
                    </GlassCard>
                  </motion.div>
                )
              })}
            </div>
          )}
        </div>
      </div>

      {/* Network Map Placeholder */}
      <GlassCard>
        <GlassCardHeader>
          <GlassCardTitle>
            <div className="flex items-center gap-2">
              <Network className="w-5 h-5 text-cyber-cyan" />
              Network Topology Map
            </div>
          </GlassCardTitle>
        </GlassCardHeader>
        <div className="h-64 flex items-center justify-center border border-dashed border-white/20 rounded-lg">
          <div className="text-center text-white/40">
            <Network className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p>Interactive network topology visualization</p>
            <p className="text-sm">Coming soon</p>
          </div>
        </div>
      </GlassCard>

      {/* Asset Detail Modal */}
      {selectedAsset && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setSelectedAsset(null)}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-surface-dark border border-white/10 rounded-xl p-6 max-w-lg w-full mx-4"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-xl font-bold text-white mb-4">{selectedAsset.hostname || selectedAsset.ip_address}</h3>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span className="text-white/60">IP Address</span>
                <span className="text-white font-mono">{selectedAsset.ip_address}</span>
              </div>
              {selectedAsset.mac_address && (
                <div className="flex justify-between">
                  <span className="text-white/60">MAC Address</span>
                  <span className="text-white font-mono">{selectedAsset.mac_address}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span className="text-white/60">Operating System</span>
                <span className="text-white">{selectedAsset.os || 'Unknown'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-white/60">Status</span>
                <span className={cn(
                  'px-2 py-0.5 rounded-full text-xs',
                  selectedAsset.status === 'online' ? 'bg-cyber-green/10 text-cyber-green' :
                  selectedAsset.status === 'offline' ? 'bg-white/10 text-white/60' :
                  'bg-status-medium/10 text-status-medium'
                )}>
                  {selectedAsset.status}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-white/60">Last Seen</span>
                <span className="text-white">{new Date(selectedAsset.last_seen).toLocaleString()}</span>
              </div>
              <div>
                <span className="text-white/60 block mb-2">Open Ports ({selectedAsset.open_ports.length})</span>
                <div className="flex flex-wrap gap-1">
                  {selectedAsset.open_ports.map((port) => (
                    <span key={port} className="px-2 py-0.5 text-xs bg-cyber-cyan/10 text-cyber-cyan rounded">
                      {port}
                    </span>
                  ))}
                </div>
              </div>
              {selectedAsset.services.length > 0 && (
                <div>
                  <span className="text-white/60 block mb-2">Services ({selectedAsset.services.length})</span>
                  <div className="flex flex-wrap gap-1">
                    {selectedAsset.services.map((service, i) => (
                      <span key={i} className="px-2 py-0.5 text-xs bg-white/5 text-white/80 rounded">
                        {service}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
            <div className="mt-6 flex justify-end">
              <NeonButton variant="ghost" onClick={() => setSelectedAsset(null)}>Close</NeonButton>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  )
}
