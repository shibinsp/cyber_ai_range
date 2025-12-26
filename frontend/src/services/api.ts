import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/store/authStore'

const API_URL = import.meta.env.VITE_API_URL || '/api/v1'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = useAuthStore.getState().accessToken
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    // If 401 and not already retrying, try to refresh token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      const refreshToken = useAuthStore.getState().refreshToken
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          })

          const { access_token, refresh_token } = response.data
          useAuthStore.getState().setAuth(
            { access_token, refresh_token, token_type: 'bearer', expires_in: 1800 },
            useAuthStore.getState().user!
          )

          originalRequest.headers.Authorization = `Bearer ${access_token}`
          return api(originalRequest)
        } catch (refreshError) {
          // Refresh failed, logout user
          useAuthStore.getState().logout()
          window.location.href = '/login'
        }
      }
    }

    return Promise.reject(error)
  }
)

// Auth API
export const authApi = {
  login: async (email: string, password: string) => {
    const formData = new FormData()
    formData.append('username', email)
    formData.append('password', password)
    return api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
  },

  register: async (email: string, password: string, confirmPassword: string, fullName: string) => {
    return api.post('/auth/register', {
      email,
      password,
      confirm_password: confirmPassword,
      full_name: fullName,
    })
  },

  logout: async () => api.post('/auth/logout'),

  getMe: async () => api.get('/auth/me'),
}

// Dashboard API
export const dashboardApi = {
  getMetrics: async () => api.get('/dashboard/metrics'),
  getThreats: async () => api.get('/dashboard/threats'),
  getActivity: async (limit = 20) => api.get(`/dashboard/activity?limit=${limit}`),
  getInsights: async () => api.get('/dashboard/insights'),
}

// Threats API
export const threatsApi = {
  list: async (params?: { page?: number; page_size?: number; severity?: string; status?: string }) =>
    api.get('/threats', { params }),
  get: async (id: string) => api.get(`/threats/${id}`),
  create: async (data: unknown) => api.post('/threats', data),
  update: async (id: string, data: unknown) => api.patch(`/threats/${id}`, data),
  delete: async (id: string) => api.delete(`/threats/${id}`),
  getStats: async () => api.get('/threats/stats'),
}

// Simulations API
export const simulationsApi = {
  list: async (params?: { page?: number; page_size?: number; status?: string }) =>
    api.get('/simulations', { params }),
  get: async (id: string) => api.get(`/simulations/${id}`),
  create: async (data: unknown) => api.post('/simulations', data),
  start: async (id: string) => api.post(`/simulations/${id}/start`),
  stop: async (id: string) => api.post(`/simulations/${id}/stop`),
  getResults: async (id: string) => api.get(`/simulations/${id}/results`),
  getScenarios: async () => api.get('/simulations/scenarios'),
  delete: async (id: string) => api.delete(`/simulations/${id}`),
}

// AI API
export const aiApi = {
  chat: async (message: string, sessionId?: string, contextType?: string) =>
    api.post('/ai/chat', { message, session_id: sessionId, context_type: contextType }),
  analyzeThreat: async (data: unknown) => api.post('/ai/analyze/threat', data),
  analyzeCode: async (code: string, language?: string) =>
    api.post('/ai/analyze/code', { code, language }),
  generateScenario: async (scenarioType: string, complexity: string) =>
    api.post('/ai/generate-scenario', { scenario_type: scenarioType, complexity }),
  getSessions: async () => api.get('/ai/sessions'),
}

// Labs API
export const labsApi = {
  getTypes: async () => api.get('/labs/types'),
  create: async (labType: string, customConfig?: unknown) =>
    api.post('/labs/create', { lab_type: labType, custom_config: customConfig }),
  list: async () => api.get('/labs/'),
  get: async (sessionId: string) => api.get(`/labs/${sessionId}`),
  execute: async (sessionId: string, machineName: string, command: string) =>
    api.post(`/labs/${sessionId}/execute`, { machine_name: machineName, command }),
  getHint: async (sessionId: string, objectiveId: string) =>
    api.post(`/labs/${sessionId}/hint/${objectiveId}`),
  reset: async (sessionId: string) => api.post(`/labs/${sessionId}/reset`),
  stop: async (sessionId: string) => api.post(`/labs/${sessionId}/stop`),
  delete: async (sessionId: string) => api.delete(`/labs/${sessionId}`),
}

// Assets/Network API
export const assetsApi = {
  scan: async (target: string, scanType: string = 'port_scan', ports?: number[]) =>
    api.post('/assets/scan', { target, scan_type: scanType, ports }),
  getScan: async (scanId: string) => api.get(`/assets/scan/${scanId}`),
  getAllScans: async () => api.get('/assets/scans'),
  cancelScan: async (scanId: string) => api.post(`/assets/scan/${scanId}/cancel`),
  deleteScan: async (scanId: string) => api.delete(`/assets/scan/${scanId}`),
  quickScan: async (target: string) => api.post('/assets/quick-scan', { target }),
  getDiscovered: async (limit: number = 100) => api.get(`/assets/discovered?limit=${limit}`),
  getStats: async () => api.get('/assets/stats'),
}

// Vulnerabilities API
export const vulnerabilitiesApi = {
  scan: async (target: string, scanType: string = 'full') =>
    api.post('/vulnerabilities/scan', { target, scan_type: scanType }),
  getScan: async (scanId: string) => api.get(`/vulnerabilities/scan/${scanId}`),
  getAllScans: async () => api.get('/vulnerabilities/scans'),
  cancelScan: async (scanId: string) => api.post(`/vulnerabilities/scan/${scanId}/cancel`),
  list: async (params?: { severity?: string; status?: string; asset?: string; limit?: number }) =>
    api.get('/vulnerabilities/', { params }),
  get: async (vulnId: string) => api.get(`/vulnerabilities/${vulnId}`),
  updateStatus: async (vulnId: string, status: string, notes?: string) =>
    api.patch(`/vulnerabilities/${vulnId}/status`, { status, notes }),
  getStats: async () => api.get('/vulnerabilities/stats'),
  searchCVE: async (query: string) => api.post('/vulnerabilities/cve/search', { query }),
  getBySeverity: async (severity: string, limit: number = 50) =>
    api.get(`/vulnerabilities/severity/${severity}?limit=${limit}`),
  getByAsset: async (assetName: string, limit: number = 50) =>
    api.get(`/vulnerabilities/asset/${assetName}?limit=${limit}`),
}

// Training & CTF API
export const trainingApi = {
  // CTF
  getChallenges: async (category?: string, difficulty?: string) =>
    api.get('/training/ctf/challenges', { params: { category, difficulty } }),
  getChallenge: async (challengeId: string) =>
    api.get(`/training/ctf/challenges/${challengeId}`),
  submitFlag: async (challengeId: string, flag: string) =>
    api.post(`/training/ctf/challenges/${challengeId}/submit`, { flag }),
  unlockHint: async (challengeId: string, hintId: string) =>
    api.post(`/training/ctf/challenges/${challengeId}/hint`, { hint_id: hintId }),
  getLeaderboard: async (limit: number = 50) =>
    api.get(`/training/ctf/leaderboard?limit=${limit}`),
  getCTFStats: async () => api.get('/training/ctf/stats'),
  getUserCTFStats: async () => api.get('/training/ctf/user-stats'),

  // Attack Simulations
  getScenarios: async () => api.get('/training/simulations/scenarios'),
  getScenario: async (scenarioId: string) =>
    api.get(`/training/simulations/scenarios/${scenarioId}`),
  startSimulation: async (scenarioId: string, options?: unknown) =>
    api.post('/training/simulations/start', { scenario_id: scenarioId, options }),
  getUserSimulations: async () => api.get('/training/simulations/'),
  getSimulation: async (simulationId: string) =>
    api.get(`/training/simulations/${simulationId}`),
  stopSimulation: async (simulationId: string) =>
    api.post(`/training/simulations/${simulationId}/stop`),
  pauseSimulation: async (simulationId: string) =>
    api.post(`/training/simulations/${simulationId}/pause`),
  resumeSimulation: async (simulationId: string) =>
    api.post(`/training/simulations/${simulationId}/resume`),
}

// Reports API
export const reportsApi = {
  getTemplates: async () => api.get('/reports/templates'),
  generate: async (reportType: string, format: string, title: string, parameters?: unknown) =>
    api.post('/reports/generate', { report_type: reportType, format, title, parameters }),
  list: async (reportType?: string, limit: number = 50) =>
    api.get('/reports/', { params: { report_type: reportType, limit } }),
  get: async (reportId: string) => api.get(`/reports/${reportId}`),
  getStatus: async (reportId: string) => api.get(`/reports/${reportId}/status`),
  download: async (reportId: string) =>
    api.get(`/reports/${reportId}/download`, { responseType: 'blob' }),
  delete: async (reportId: string) => api.delete(`/reports/${reportId}`),
}

// Alerts API
export const alertsApi = {
  create: async (data: {
    title: string
    description: string
    severity: string
    category: string
    source_ip?: string
    target_ip?: string
    affected_asset?: string
    tags?: string[]
  }) => api.post('/alerts/', data),
  list: async (params?: { severity?: string; status?: string; category?: string; limit?: number }) =>
    api.get('/alerts/', { params }),
  get: async (alertId: string) => api.get(`/alerts/${alertId}`),
  updateStatus: async (alertId: string, status: string, note?: string) =>
    api.patch(`/alerts/${alertId}/status`, { status, note }),
  addNote: async (alertId: string, note: string) =>
    api.post(`/alerts/${alertId}/notes`, { note }),
  getStats: async () => api.get('/alerts/stats'),
  generateSamples: async () => api.post('/alerts/generate-samples'),

  // Alert Rules
  getRules: async () => api.get('/alerts/rules'),
  createRule: async (data: {
    name: string
    description: string
    severity: string
    category: string
    conditions: unknown
    actions?: string[]
  }) => api.post('/alerts/rules', data),
  deleteRule: async (ruleId: string) => api.delete(`/alerts/rules/${ruleId}`),

  // Threat Intelligence
  getIOCs: async (params?: { ioc_type?: string; threat_level?: string; limit?: number }) =>
    api.get('/alerts/threat-intel/iocs', { params }),
  addIOC: async (data: {
    type: string
    value: string
    threat_level: string
    categories: string[]
    description?: string
    tags?: string[]
    confidence?: number
  }) => api.post('/alerts/threat-intel/iocs', data),
  checkIOC: async (value: string) =>
    api.post('/alerts/threat-intel/check', { value }),
  bulkCheckIOCs: async (values: string[]) =>
    api.post('/alerts/threat-intel/bulk-check', { values }),
  getThreatActors: async (motivation?: string, originCountry?: string) =>
    api.get('/alerts/threat-intel/actors', { params: { motivation, origin_country: originCountry } }),
  getThreatActor: async (actorId: string) =>
    api.get(`/alerts/threat-intel/actors/${actorId}`),
  getThreatIntelStats: async () => api.get('/alerts/threat-intel/stats'),
  syncFeed: async (feedName: string) =>
    api.post(`/alerts/threat-intel/feeds/${feedName}/sync`),
  getFeedStatus: async () => api.get('/alerts/threat-intel/feeds'),
}
