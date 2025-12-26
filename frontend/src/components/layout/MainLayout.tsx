import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'

export function MainLayout() {
  return (
    <div className="min-h-screen bg-cyber-bg-primary cyber-grid">
      {/* Sidebar */}
      <Sidebar />

      {/* Main content area */}
      <div className="ml-[260px] min-h-screen flex flex-col">
        {/* Top bar */}
        <TopBar />

        {/* Page content */}
        <main className="flex-1 p-6 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
