import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Settings,
  User,
  Shield,
  Bell,
  Key,
  Palette,
  Globe,
  Database,
  Mail,
  Smartphone,
  Lock,
  Eye,
  EyeOff,
  Save,
  RefreshCw,
  Check,
  AlertTriangle,
} from 'lucide-react'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { useAuthStore } from '@/store/authStore'

type SettingsTab = 'profile' | 'security' | 'notifications' | 'api' | 'appearance'

const tabs = [
  { id: 'profile', label: 'Profile', icon: User },
  { id: 'security', label: 'Security', icon: Shield },
  { id: 'notifications', label: 'Notifications', icon: Bell },
  { id: 'api', label: 'API Keys', icon: Key },
  { id: 'appearance', label: 'Appearance', icon: Palette },
]

export function SettingsPage() {
  const [activeTab, setActiveTab] = useState<SettingsTab>('profile')
  const { user } = useAuthStore()
  const [showPassword, setShowPassword] = useState(false)
  const [mfaEnabled, setMfaEnabled] = useState(false)
  const [notifications, setNotifications] = useState({
    email: true,
    push: true,
    threats: true,
    training: false,
    reports: true,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-white">
          Settings
        </h1>
        <p className="text-white/60 mt-1">
          Manage your account settings and preferences
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar */}
        <GlassCard padding="none" className="lg:col-span-1 h-fit">
          <nav className="p-2">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as SettingsTab)}
                className={cn(
                  'w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors text-left',
                  activeTab === tab.id
                    ? 'bg-cyber-cyan/10 text-cyber-cyan'
                    : 'text-white/60 hover:text-white hover:bg-white/5'
                )}
              >
                <tab.icon className="w-5 h-5" />
                <span>{tab.label}</span>
              </button>
            ))}
          </nav>
        </GlassCard>

        {/* Content */}
        <div className="lg:col-span-3 space-y-6">
          {/* Profile Settings */}
          {activeTab === 'profile' && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-6"
            >
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <User className="w-5 h-5 text-cyber-cyan" />
                      Profile Information
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-4">
                  <div className="flex items-center gap-4">
                    <div className="w-20 h-20 rounded-full bg-gradient-to-br from-cyber-cyan to-cyber-purple flex items-center justify-center">
                      <User className="w-10 h-10 text-white" />
                    </div>
                    <div>
                      <NeonButton variant="ghost" size="sm">Change Avatar</NeonButton>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">Full Name</label>
                      <input
                        type="text"
                        defaultValue={user?.full_name || ''}
                        className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">Email</label>
                      <input
                        type="email"
                        defaultValue={user?.email || ''}
                        className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">Role</label>
                      <input
                        type="text"
                        defaultValue={user?.role || 'trainee'}
                        disabled
                        className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white/60 cursor-not-allowed"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">Timezone</label>
                      <select className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50">
                        <option value="UTC">UTC</option>
                        <option value="EST">Eastern Time (EST)</option>
                        <option value="PST">Pacific Time (PST)</option>
                        <option value="IST">India Standard Time (IST)</option>
                      </select>
                    </div>
                  </div>

                  <div className="pt-4 flex justify-end">
                    <NeonButton variant="cyan" icon={<Save className="w-4 h-4" />}>
                      Save Changes
                    </NeonButton>
                  </div>
                </div>
              </GlassCard>
            </motion.div>
          )}

          {/* Security Settings */}
          {activeTab === 'security' && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-6"
            >
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Lock className="w-5 h-5 text-cyber-cyan" />
                      Change Password
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-white/80 mb-2">Current Password</label>
                    <div className="relative">
                      <input
                        type={showPassword ? 'text' : 'password'}
                        className="w-full px-4 py-2 pr-10 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50"
                      />
                      <button
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40"
                      >
                        {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">New Password</label>
                      <input
                        type="password"
                        className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-white/80 mb-2">Confirm Password</label>
                      <input
                        type="password"
                        className="w-full px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white focus:outline-none focus:border-cyber-cyan/50"
                      />
                    </div>
                  </div>
                  <div className="pt-2 flex justify-end">
                    <NeonButton variant="cyan">Update Password</NeonButton>
                  </div>
                </div>
              </GlassCard>

              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Smartphone className="w-5 h-5 text-cyber-purple" />
                      Two-Factor Authentication
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-white">Enable 2FA</p>
                    <p className="text-sm text-white/60">Add an extra layer of security to your account</p>
                  </div>
                  <button
                    onClick={() => setMfaEnabled(!mfaEnabled)}
                    className={cn(
                      'w-12 h-6 rounded-full transition-colors relative',
                      mfaEnabled ? 'bg-cyber-cyan' : 'bg-white/20'
                    )}
                  >
                    <span
                      className={cn(
                        'absolute top-1 w-4 h-4 rounded-full bg-white transition-transform',
                        mfaEnabled ? 'translate-x-7' : 'translate-x-1'
                      )}
                    />
                  </button>
                </div>
              </GlassCard>

              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Globe className="w-5 h-5 text-status-medium" />
                      Active Sessions
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-3">
                  <div className="flex items-center justify-between p-3 rounded-lg bg-white/5">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-cyber-green/10">
                        <Check className="w-4 h-4 text-cyber-green" />
                      </div>
                      <div>
                        <p className="text-white">Current Session</p>
                        <p className="text-xs text-white/60">Chrome on Windows - 127.0.0.1</p>
                      </div>
                    </div>
                    <span className="text-xs text-cyber-green">Active now</span>
                  </div>
                </div>

                <div className="pt-4">
                  <NeonButton variant="danger" size="sm">
                    Revoke All Other Sessions
                  </NeonButton>
                </div>
              </GlassCard>
            </motion.div>
          )}

          {/* Notifications Settings */}
          {activeTab === 'notifications' && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Bell className="w-5 h-5 text-cyber-cyan" />
                      Notification Preferences
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-4">
                  {[
                    { key: 'email', label: 'Email Notifications', desc: 'Receive notifications via email', icon: Mail },
                    { key: 'push', label: 'Push Notifications', desc: 'Receive browser push notifications', icon: Bell },
                    { key: 'threats', label: 'Threat Alerts', desc: 'Get notified about new threats', icon: AlertTriangle },
                    { key: 'training', label: 'Training Reminders', desc: 'Reminders for training modules', icon: User },
                    { key: 'reports', label: 'Report Ready', desc: 'Notify when reports are generated', icon: Database },
                  ].map((item) => (
                    <div key={item.key} className="flex items-center justify-between p-3 rounded-lg bg-white/5">
                      <div className="flex items-center gap-3">
                        <item.icon className="w-5 h-5 text-white/60" />
                        <div>
                          <p className="text-white">{item.label}</p>
                          <p className="text-xs text-white/60">{item.desc}</p>
                        </div>
                      </div>
                      <button
                        onClick={() => setNotifications(prev => ({
                          ...prev,
                          [item.key]: !prev[item.key as keyof typeof notifications]
                        }))}
                        className={cn(
                          'w-12 h-6 rounded-full transition-colors relative',
                          notifications[item.key as keyof typeof notifications] ? 'bg-cyber-cyan' : 'bg-white/20'
                        )}
                      >
                        <span
                          className={cn(
                            'absolute top-1 w-4 h-4 rounded-full bg-white transition-transform',
                            notifications[item.key as keyof typeof notifications] ? 'translate-x-7' : 'translate-x-1'
                          )}
                        />
                      </button>
                    </div>
                  ))}
                </div>
              </GlassCard>
            </motion.div>
          )}

          {/* API Keys Settings */}
          {activeTab === 'api' && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-6"
            >
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Key className="w-5 h-5 text-cyber-cyan" />
                      API Keys
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-4">
                  <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-white">Production API Key</span>
                      <span className="text-xs text-cyber-green px-2 py-0.5 rounded-full bg-cyber-green/10">Active</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <code className="flex-1 px-3 py-2 rounded bg-black/30 text-white/60 font-mono text-sm">
                        sk_live_••••••••••••••••••••••••
                      </code>
                      <NeonButton variant="ghost" size="sm">Copy</NeonButton>
                    </div>
                    <p className="text-xs text-white/40 mt-2">Created: Jan 15, 2024 | Last used: 2 hours ago</p>
                  </div>

                  <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-white">Development API Key</span>
                      <span className="text-xs text-status-medium px-2 py-0.5 rounded-full bg-status-medium/10">Test</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <code className="flex-1 px-3 py-2 rounded bg-black/30 text-white/60 font-mono text-sm">
                        sk_test_••••••••••••••••••••••••
                      </code>
                      <NeonButton variant="ghost" size="sm">Copy</NeonButton>
                    </div>
                    <p className="text-xs text-white/40 mt-2">Created: Jan 10, 2024 | Last used: 5 days ago</p>
                  </div>

                  <NeonButton variant="cyan" icon={<Plus className="w-4 h-4" />}>
                    Generate New API Key
                  </NeonButton>
                </div>
              </GlassCard>
            </motion.div>
          )}

          {/* Appearance Settings */}
          {activeTab === 'appearance' && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Palette className="w-5 h-5 text-cyber-cyan" />
                      Theme Settings
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>

                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-white/80 mb-3">Color Theme</label>
                    <div className="grid grid-cols-3 gap-4">
                      {[
                        { name: 'Cyber', primary: 'cyber-cyan', secondary: 'cyber-purple' },
                        { name: 'Matrix', primary: 'cyber-green', secondary: 'emerald-500' },
                        { name: 'Neon', primary: 'cyber-pink', secondary: 'rose-500' },
                      ].map((theme) => (
                        <button
                          key={theme.name}
                          className={cn(
                            'p-4 rounded-lg border transition-colors',
                            theme.name === 'Cyber'
                              ? 'border-cyber-cyan/50 bg-cyber-cyan/10'
                              : 'border-white/10 bg-white/5 hover:bg-white/10'
                          )}
                        >
                          <div className="flex items-center gap-2 mb-2">
                            <span className={`w-4 h-4 rounded-full bg-${theme.primary}`} />
                            <span className={`w-4 h-4 rounded-full bg-${theme.secondary}`} />
                          </div>
                          <p className="text-sm text-white">{theme.name}</p>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-white/80 mb-3">Interface Density</label>
                    <div className="flex gap-4">
                      {['Compact', 'Default', 'Comfortable'].map((density) => (
                        <button
                          key={density}
                          className={cn(
                            'px-4 py-2 rounded-lg border transition-colors',
                            density === 'Default'
                              ? 'border-cyber-cyan/50 bg-cyber-cyan/10 text-cyber-cyan'
                              : 'border-white/10 text-white/60 hover:text-white hover:bg-white/5'
                          )}
                        >
                          {density}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              </GlassCard>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  )
}

// Need to add Plus icon to imports
import { Plus } from 'lucide-react'
