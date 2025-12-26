import { useState } from 'react'
import {
  Search,
  Bell,
  User,
  ChevronDown,
  Shield,
  Settings,
  LogOut,
  AlertTriangle,
} from 'lucide-react'
import * as DropdownMenu from '@radix-ui/react-dropdown-menu'
import { cn } from '@/utils/cn'
import { useAuthStore } from '@/store/authStore'

interface Notification {
  id: string;
  type: 'alert' | 'info' | 'warning';
  title: string;
  message: string;
  time: string;
  read: boolean;
}

const mockNotifications: Notification[] = [
  {
    id: '1',
    type: 'alert',
    title: 'Critical Threat Detected',
    message: 'Ransomware attack attempt blocked on Server-01',
    time: '2 min ago',
    read: false,
  },
  {
    id: '2',
    type: 'warning',
    title: 'Simulation Complete',
    message: 'Phishing campaign simulation finished with 73% success',
    time: '15 min ago',
    read: false,
  },
  {
    id: '3',
    type: 'info',
    title: 'Training Achievement',
    message: 'You completed the Incident Response module',
    time: '1 hour ago',
    read: true,
  },
]

export function TopBar() {
  const [searchQuery, setSearchQuery] = useState('')
  const [showNotifications, setShowNotifications] = useState(false)
  const { user, logout } = useAuthStore()

  const unreadCount = mockNotifications.filter((n) => !n.read).length

  return (
    <header className="h-16 bg-cyber-bg-secondary/60 backdrop-blur-xl border-b border-white/10 flex items-center justify-between px-6">
      {/* Search */}
      <div className="relative w-96">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-white/40" />
        <input
          type="text"
          placeholder="Search threats, simulations, training..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className={cn(
            'w-full pl-10 pr-4 py-2 rounded-lg',
            'bg-white/5 border border-white/10',
            'text-white placeholder:text-white/40',
            'focus:outline-none focus:border-cyber-cyan/50 focus:bg-white/10',
            'transition-all duration-200'
          )}
        />
        <kbd className="absolute right-3 top-1/2 -translate-y-1/2 px-2 py-0.5 text-xs text-white/40 bg-white/5 rounded border border-white/10">
          ⌘K
        </kbd>
      </div>

      {/* Right side */}
      <div className="flex items-center gap-4">
        {/* Threat Level Indicator */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-status-high/10 border border-status-high/30">
          <AlertTriangle className="w-4 h-4 text-status-high" />
          <span className="text-sm font-medium text-status-high">Elevated</span>
        </div>

        {/* Notifications */}
        <DropdownMenu.Root open={showNotifications} onOpenChange={setShowNotifications}>
          <DropdownMenu.Trigger asChild>
            <button className="relative p-2 rounded-lg hover:bg-white/10 transition-colors">
              <Bell className="w-5 h-5 text-white/60" />
              {unreadCount > 0 && (
                <span className="absolute -top-1 -right-1 w-5 h-5 flex items-center justify-center text-xs font-bold bg-status-critical text-white rounded-full">
                  {unreadCount}
                </span>
              )}
            </button>
          </DropdownMenu.Trigger>

          <DropdownMenu.Portal>
            <DropdownMenu.Content
              className="w-80 p-2 mt-2 bg-cyber-bg-tertiary/95 backdrop-blur-xl border border-white/10 rounded-xl shadow-xl z-50"
              align="end"
            >
              <div className="px-3 py-2 border-b border-white/10">
                <h3 className="font-semibold text-white">Notifications</h3>
              </div>

              <div className="max-h-80 overflow-y-auto">
                {mockNotifications.map((notification) => (
                  <DropdownMenu.Item
                    key={notification.id}
                    className={cn(
                      'flex gap-3 px-3 py-3 rounded-lg cursor-pointer outline-none',
                      'hover:bg-white/5 transition-colors',
                      !notification.read && 'bg-cyber-cyan/5'
                    )}
                  >
                    <div
                      className={cn(
                        'w-2 h-2 rounded-full mt-2',
                        notification.type === 'alert' && 'bg-status-critical',
                        notification.type === 'warning' && 'bg-status-medium',
                        notification.type === 'info' && 'bg-status-info'
                      )}
                    />
                    <div className="flex-1">
                      <p className="text-sm font-medium text-white">
                        {notification.title}
                      </p>
                      <p className="text-xs text-white/60 mt-0.5">
                        {notification.message}
                      </p>
                      <p className="text-xs text-white/40 mt-1">
                        {notification.time}
                      </p>
                    </div>
                  </DropdownMenu.Item>
                ))}
              </div>

              <div className="pt-2 border-t border-white/10">
                <button className="w-full py-2 text-sm text-cyber-cyan hover:text-cyber-cyan/80 transition-colors">
                  View all notifications
                </button>
              </div>
            </DropdownMenu.Content>
          </DropdownMenu.Portal>
        </DropdownMenu.Root>

        {/* User Menu */}
        <DropdownMenu.Root>
          <DropdownMenu.Trigger asChild>
            <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-white/10 transition-colors">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyber-cyan to-cyber-purple flex items-center justify-center">
                <User className="w-4 h-4 text-white" />
              </div>
              <span className="text-sm font-medium text-white">
                {user?.full_name || 'User'}
              </span>
              <ChevronDown className="w-4 h-4 text-white/60" />
            </button>
          </DropdownMenu.Trigger>

          <DropdownMenu.Portal>
            <DropdownMenu.Content
              className="w-56 p-2 mt-2 bg-cyber-bg-tertiary/95 backdrop-blur-xl border border-white/10 rounded-xl shadow-xl z-50"
              align="end"
            >
              <div className="px-3 py-2 border-b border-white/10 mb-2">
                <p className="text-sm font-medium text-white">{user?.full_name}</p>
                <p className="text-xs text-white/60">{user?.email}</p>
              </div>

              <DropdownMenu.Item className="flex items-center gap-2 px-3 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/5 cursor-pointer outline-none">
                <User className="w-4 h-4" />
                <span>Profile</span>
              </DropdownMenu.Item>

              <DropdownMenu.Item className="flex items-center gap-2 px-3 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/5 cursor-pointer outline-none">
                <Shield className="w-4 h-4" />
                <span>Security</span>
              </DropdownMenu.Item>

              <DropdownMenu.Item className="flex items-center gap-2 px-3 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/5 cursor-pointer outline-none">
                <Settings className="w-4 h-4" />
                <span>Settings</span>
              </DropdownMenu.Item>

              <DropdownMenu.Separator className="h-px bg-white/10 my-2" />

              <DropdownMenu.Item
                onClick={() => logout()}
                className="flex items-center gap-2 px-3 py-2 rounded-lg text-status-critical hover:bg-status-critical/10 cursor-pointer outline-none"
              >
                <LogOut className="w-4 h-4" />
                <span>Logout</span>
              </DropdownMenu.Item>
            </DropdownMenu.Content>
          </DropdownMenu.Portal>
        </DropdownMenu.Root>
      </div>
    </header>
  )
}
