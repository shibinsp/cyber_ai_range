import { Routes, Route, Navigate } from 'react-router-dom'
import { MainLayout } from '@/components/layout/MainLayout'
import { LoginPage } from '@/pages/Login'
import { DashboardPage } from '@/pages/Dashboard'
import { SimulationPage } from '@/pages/Simulation'
import { AIAssistantPage } from '@/pages/AIAssistant'
import { TrainingPage } from '@/pages/Training'
import { VulnerabilitiesPage } from '@/pages/Vulnerabilities'
import { NetworkPage } from '@/pages/Network'
import { ReportsPage } from '@/pages/Reports'
import { SettingsPage } from '@/pages/Settings'
import { useAuthStore } from '@/store/authStore'

// Protected Route wrapper
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

export default function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={<LoginPage />} />

      {/* Protected routes */}
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="simulation" element={<SimulationPage />} />
        <Route path="ai-assistant" element={<AIAssistantPage />} />
        <Route path="training" element={<TrainingPage />} />
        <Route path="vulnerabilities" element={<VulnerabilitiesPage />} />
        <Route path="network" element={<NetworkPage />} />
        <Route path="reports" element={<ReportsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      {/* Catch all */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}
