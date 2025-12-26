import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  FileText,
  Download,
  Calendar,
  Clock,
  TrendingUp,
  TrendingDown,
  BarChart3,
  PieChart,
  LineChart,
  Plus,
  Filter,
  RefreshCw,
  Mail,
  CheckCircle,
  AlertTriangle,
  Shield,
  Loader2,
  Trash2,
} from 'lucide-react'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { reportsApi } from '@/services/api'

interface Report {
  id: string
  title: string
  report_type: string
  format: string
  status: 'pending' | 'generating' | 'completed' | 'failed'
  progress: number
  created_at: string
  completed_at?: string
  file_size?: number
  error_message?: string
}

interface ReportTemplate {
  id: string
  name: string
  description: string
  report_type: string
  available_formats: string[]
}

const typeColors: Record<string, string> = {
  executive_summary: 'bg-cyber-cyan/10 text-cyber-cyan border-cyber-cyan/30',
  vulnerability_assessment: 'bg-status-high/10 text-status-high border-status-high/30',
  incident_report: 'bg-status-critical/10 text-status-critical border-status-critical/30',
  compliance_report: 'bg-cyber-green/10 text-cyber-green border-cyber-green/30',
  training_progress: 'bg-cyber-purple/10 text-cyber-purple border-cyber-purple/30',
  threat_intelligence: 'bg-status-medium/10 text-status-medium border-status-medium/30',
}

const templateIcons: Record<string, typeof FileText> = {
  executive_summary: FileText,
  vulnerability_assessment: Shield,
  incident_report: AlertTriangle,
  compliance_report: CheckCircle,
  training_progress: TrendingUp,
  threat_intelligence: Shield,
}

export function ReportsPage() {
  const [reports, setReports] = useState<Report[]>([])
  const [templates, setTemplates] = useState<ReportTemplate[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [selectedType, setSelectedType] = useState<string>('all')
  const [showGenerateModal, setShowGenerateModal] = useState(false)
  const [selectedTemplate, setSelectedTemplate] = useState<ReportTemplate | null>(null)
  const [reportTitle, setReportTitle] = useState('')
  const [reportFormat, setReportFormat] = useState('pdf')

  useEffect(() => {
    loadData()
  }, [selectedType])

  const loadData = async () => {
    setLoading(true)
    try {
      const [reportsRes, templatesRes] = await Promise.all([
        reportsApi.list(selectedType !== 'all' ? selectedType : undefined),
        reportsApi.getTemplates(),
      ])
      setReports(reportsRes.data)
      setTemplates(templatesRes.data)
    } catch (error) {
      console.error('Failed to load reports:', error)
    } finally {
      setLoading(false)
    }
  }

  const generateReport = async () => {
    if (!selectedTemplate || !reportTitle.trim()) return

    setGenerating(true)
    try {
      await reportsApi.generate(
        selectedTemplate.report_type,
        reportFormat,
        reportTitle
      )
      setShowGenerateModal(false)
      setReportTitle('')
      setSelectedTemplate(null)
      // Refresh list
      loadData()
    } catch (error) {
      console.error('Failed to generate report:', error)
    } finally {
      setGenerating(false)
    }
  }

  const downloadReport = async (reportId: string) => {
    try {
      const response = await reportsApi.download(reportId)
      const blob = new Blob([response.data])
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `report-${reportId}.pdf`
      a.click()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Failed to download report:', error)
    }
  }

  const deleteReport = async (reportId: string) => {
    try {
      await reportsApi.delete(reportId)
      loadData()
    } catch (error) {
      console.error('Failed to delete report:', error)
    }
  }

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'N/A'
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  const reportTypes = ['all', 'executive_summary', 'vulnerability_assessment', 'incident_report', 'compliance_report', 'training_progress', 'threat_intelligence']

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Reports & Analytics
          </h1>
          <p className="text-white/60 mt-1">
            Generate, schedule, and analyze security reports
          </p>
        </div>
        <div className="flex items-center gap-3">
          <NeonButton
            variant="ghost"
            icon={<RefreshCw className="w-4 h-4" />}
            onClick={loadData}
          >
            Refresh
          </NeonButton>
          <NeonButton
            variant="cyan"
            icon={<Plus className="w-4 h-4" />}
            onClick={() => setShowGenerateModal(true)}
          >
            Generate Report
          </NeonButton>
        </div>
      </div>

      {/* Analytics Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <GlassCard>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-cyber-green/10">
              <TrendingDown className="w-5 h-5 text-cyber-green" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">-23%</p>
              <p className="text-xs text-white/60">Incidents vs Last Month</p>
            </div>
          </div>
        </GlassCard>
        <GlassCard>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-cyber-cyan/10">
              <Shield className="w-5 h-5 text-cyber-cyan" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">94.5%</p>
              <p className="text-xs text-white/60">Security Score</p>
            </div>
          </div>
        </GlassCard>
        <GlassCard>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-cyber-purple/10">
              <CheckCircle className="w-5 h-5 text-cyber-purple" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">98%</p>
              <p className="text-xs text-white/60">Compliance Rate</p>
            </div>
          </div>
        </GlassCard>
        <GlassCard>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-status-medium/10">
              <TrendingUp className="w-5 h-5 text-status-medium" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">+15%</p>
              <p className="text-xs text-white/60">Training Completion</p>
            </div>
          </div>
        </GlassCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Report Templates */}
        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <FileText className="w-5 h-5 text-cyber-cyan" />
                Report Templates
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="w-6 h-6 text-cyber-cyan animate-spin" />
            </div>
          ) : (
            <div className="space-y-3">
              {templates.map((template) => {
                const Icon = templateIcons[template.report_type] || FileText
                return (
                  <div
                    key={template.id}
                    className="p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors cursor-pointer group"
                    onClick={() => {
                      setSelectedTemplate(template)
                      setReportTitle(`${template.name} - ${new Date().toLocaleDateString()}`)
                      setReportFormat(template.available_formats[0] || 'pdf')
                      setShowGenerateModal(true)
                    }}
                  >
                    <div className="flex items-start gap-3">
                      <Icon className="w-5 h-5 text-cyber-cyan mt-0.5" />
                      <div className="flex-1">
                        <p className="font-medium text-white group-hover:text-cyber-cyan transition-colors">
                          {template.name}
                        </p>
                        <p className="text-xs text-white/60 mt-1">
                          {template.description}
                        </p>
                        <div className="flex gap-1 mt-2">
                          {template.available_formats.map((fmt) => (
                            <span key={fmt} className="px-1.5 py-0.5 text-xs bg-white/5 rounded uppercase">
                              {fmt}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </GlassCard>

        {/* Recent Reports */}
        <div className="lg:col-span-2 space-y-4">
          {/* Filters */}
          <div className="flex items-center gap-2 flex-wrap">
            <Filter className="w-4 h-4 text-white/40" />
            {reportTypes.map((type) => (
              <button
                key={type}
                onClick={() => setSelectedType(type)}
                className={cn(
                  'px-3 py-1.5 rounded-lg text-sm transition-colors',
                  selectedType === type
                    ? 'bg-cyber-cyan/10 text-cyber-cyan border border-cyber-cyan/30'
                    : 'text-white/60 hover:text-white hover:bg-white/5'
                )}
              >
                {type === 'all' ? 'All' : type.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
              </button>
            ))}
          </div>

          <GlassCard padding="none">
            {loading ? (
              <div className="flex items-center justify-center py-12">
                <Loader2 className="w-8 h-8 text-cyber-cyan animate-spin" />
              </div>
            ) : reports.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-white/40">
                <FileText className="w-12 h-12 mb-3 opacity-50" />
                <p>No reports found</p>
                <p className="text-sm">Generate a new report to get started</p>
              </div>
            ) : (
              <div className="divide-y divide-white/5">
                {reports.map((report, index) => (
                  <motion.div
                    key={report.id}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="p-4 hover:bg-white/5 transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className={cn(
                          'p-2 rounded-lg',
                          report.status === 'completed' ? 'bg-cyber-green/10' :
                          report.status === 'generating' ? 'bg-status-medium/10' :
                          report.status === 'failed' ? 'bg-status-critical/10' :
                          'bg-cyber-purple/10'
                        )}>
                          {report.status === 'generating' ? (
                            <Loader2 className="w-5 h-5 text-status-medium animate-spin" />
                          ) : (
                            <FileText className={cn(
                              'w-5 h-5',
                              report.status === 'completed' ? 'text-cyber-green' :
                              report.status === 'failed' ? 'text-status-critical' :
                              'text-cyber-purple'
                            )} />
                          )}
                        </div>
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <p className="font-medium text-white">{report.title}</p>
                            <span className={cn(
                              'px-2 py-0.5 text-xs rounded-full border',
                              typeColors[report.report_type] || 'bg-white/5 text-white/60'
                            )}>
                              {report.report_type.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
                            </span>
                          </div>
                          <div className="flex items-center gap-3 text-xs text-white/40">
                            {report.status === 'completed' && report.completed_at && (
                              <>
                                <span className="flex items-center gap-1">
                                  <Clock className="w-3 h-3" />
                                  {new Date(report.completed_at).toLocaleString()}
                                </span>
                                <span>{formatFileSize(report.file_size)}</span>
                                <span className="uppercase">{report.format}</span>
                              </>
                            )}
                            {report.status === 'generating' && (
                              <span className="flex items-center gap-1 text-status-medium">
                                <Loader2 className="w-3 h-3 animate-spin" />
                                Generating... {report.progress}%
                              </span>
                            )}
                            {report.status === 'pending' && (
                              <span className="flex items-center gap-1 text-cyber-purple">
                                <Calendar className="w-3 h-3" />
                                Pending
                              </span>
                            )}
                            {report.status === 'failed' && (
                              <span className="flex items-center gap-1 text-status-critical">
                                <AlertTriangle className="w-3 h-3" />
                                {report.error_message || 'Failed'}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {report.status === 'completed' && (
                          <button
                            onClick={() => downloadReport(report.id)}
                            className="p-2 rounded-lg hover:bg-white/10 text-white/40 hover:text-cyber-cyan transition-colors"
                          >
                            <Download className="w-4 h-4" />
                          </button>
                        )}
                        <button
                          onClick={() => deleteReport(report.id)}
                          className="p-2 rounded-lg hover:bg-white/10 text-white/40 hover:text-status-critical transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                    {report.status === 'generating' && (
                      <div className="mt-3">
                        <div className="h-1 bg-white/10 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-status-medium rounded-full transition-all"
                            style={{ width: `${report.progress}%` }}
                          />
                        </div>
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>
            )}
          </GlassCard>
        </div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <LineChart className="w-5 h-5 text-cyber-cyan" />
                Threat Trend
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="h-48 flex items-center justify-center border border-dashed border-white/20 rounded-lg">
            <p className="text-white/40 text-sm">Line chart visualization</p>
          </div>
        </GlassCard>

        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <PieChart className="w-5 h-5 text-cyber-purple" />
                Incident Distribution
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="h-48 flex items-center justify-center border border-dashed border-white/20 rounded-lg">
            <p className="text-white/40 text-sm">Pie chart visualization</p>
          </div>
        </GlassCard>

        <GlassCard>
          <GlassCardHeader>
            <GlassCardTitle>
              <div className="flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-cyber-green" />
                Remediation Status
              </div>
            </GlassCardTitle>
          </GlassCardHeader>
          <div className="h-48 flex items-center justify-center border border-dashed border-white/20 rounded-lg">
            <p className="text-white/40 text-sm">Bar chart visualization</p>
          </div>
        </GlassCard>
      </div>

      {/* Generate Report Modal */}
      {showGenerateModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowGenerateModal(false)}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-surface-dark border border-white/10 rounded-xl p-6 max-w-md w-full mx-4"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-xl font-bold text-white mb-4">Generate Report</h3>

            <div className="space-y-4">
              {!selectedTemplate ? (
                <div>
                  <label className="text-sm text-white/60 mb-2 block">Select Template</label>
                  <div className="space-y-2 max-h-60 overflow-y-auto">
                    {templates.map((template) => (
                      <div
                        key={template.id}
                        className="p-3 rounded-lg bg-white/5 hover:bg-white/10 cursor-pointer transition-colors"
                        onClick={() => {
                          setSelectedTemplate(template)
                          setReportTitle(`${template.name} - ${new Date().toLocaleDateString()}`)
                          setReportFormat(template.available_formats[0] || 'pdf')
                        }}
                      >
                        <p className="font-medium text-white">{template.name}</p>
                        <p className="text-xs text-white/60">{template.description}</p>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <>
                  <div className="p-3 rounded-lg bg-cyber-cyan/10 border border-cyber-cyan/30">
                    <p className="font-medium text-cyber-cyan">{selectedTemplate.name}</p>
                    <p className="text-xs text-white/60">{selectedTemplate.description}</p>
                  </div>

                  <div>
                    <label className="text-sm text-white/60 mb-2 block">Report Title</label>
                    <input
                      type="text"
                      value={reportTitle}
                      onChange={(e) => setReportTitle(e.target.value)}
                      placeholder="Enter report title..."
                      className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white placeholder:text-white/40 focus:outline-none focus:border-cyber-cyan/50"
                    />
                  </div>

                  <div>
                    <label className="text-sm text-white/60 mb-2 block">Format</label>
                    <div className="flex gap-2">
                      {selectedTemplate.available_formats.map((fmt) => (
                        <button
                          key={fmt}
                          onClick={() => setReportFormat(fmt)}
                          className={cn(
                            'px-4 py-2 rounded-lg text-sm uppercase transition-colors',
                            reportFormat === fmt
                              ? 'bg-cyber-cyan/10 text-cyber-cyan border border-cyber-cyan/30'
                              : 'bg-white/5 text-white/60 hover:bg-white/10'
                          )}
                        >
                          {fmt}
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </div>

            <div className="mt-6 flex justify-end gap-3">
              {selectedTemplate && (
                <NeonButton variant="ghost" onClick={() => setSelectedTemplate(null)}>
                  Back
                </NeonButton>
              )}
              <NeonButton variant="ghost" onClick={() => setShowGenerateModal(false)}>
                Cancel
              </NeonButton>
              {selectedTemplate && (
                <NeonButton
                  variant="cyan"
                  onClick={generateReport}
                  disabled={generating || !reportTitle.trim()}
                >
                  {generating ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Generate'}
                </NeonButton>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </div>
  )
}
