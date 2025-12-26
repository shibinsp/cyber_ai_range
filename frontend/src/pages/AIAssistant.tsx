import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Send,
  Bot,
  User,
  Sparkles,
  Code,
  Shield,
  FileSearch,
  Loader2,
  Plus,
  MessageSquare,
} from 'lucide-react'
import { GlassCard } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { aiApi } from '@/services/api'

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const quickActions = [
  { icon: Shield, label: 'Analyze Threat', prompt: 'Analyze the following threat indicators: ' },
  { icon: Code, label: 'Review Code', prompt: 'Review this code for security vulnerabilities:\n```\n' },
  { icon: FileSearch, label: 'Explain CVE', prompt: 'Explain CVE-' },
  { icon: Sparkles, label: 'Generate Scenario', prompt: 'Generate a realistic attack scenario for ' },
]

export function AIAssistantPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: `Hello! I'm your AI Security Assistant powered by Claude. I can help you with:

• **Threat Analysis** - Analyze IOCs, malware samples, and suspicious activity
• **Vulnerability Assessment** - Explain CVEs and recommend remediation
• **Code Security** - Review code for security issues
• **Attack Scenarios** - Generate realistic attack simulations
• **Incident Response** - Guide you through security incidents

How can I assist you today?`,
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await aiApi.chat(input, sessionId || undefined)
      const data = response.data

      setSessionId(data.session_id)

      const assistantMessage: Message = {
        id: data.id,
        role: 'assistant',
        content: data.content,
        timestamp: new Date(data.created_at),
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      // Mock response for demo
      const mockResponse: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: `I understand you're asking about "${input}".

As a security AI assistant, I can provide detailed analysis. Here's my assessment:

**Analysis Summary:**
- This appears to be a security-related query
- I recommend reviewing your security policies
- Consider implementing additional monitoring

**Recommended Actions:**
1. Review system logs for related activity
2. Update threat intelligence feeds
3. Ensure all patches are current

Would you like me to elaborate on any of these points?`,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, mockResponse])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const handleQuickAction = (prompt: string) => {
    setInput(prompt)
  }

  const startNewChat = () => {
    setMessages([{
      id: '1',
      role: 'assistant',
      content: 'Starting a new conversation. How can I help you?',
      timestamp: new Date(),
    }])
    setSessionId(null)
  }

  return (
    <div className="h-[calc(100vh-8rem)] flex gap-6">
      {/* Sidebar */}
      <div className="w-64 flex-shrink-0 space-y-4">
        <NeonButton
          variant="cyan"
          className="w-full justify-center"
          icon={<Plus className="w-4 h-4" />}
          onClick={startNewChat}
        >
          New Chat
        </NeonButton>

        <GlassCard padding="sm">
          <h3 className="text-sm font-medium text-white/60 mb-3">Quick Actions</h3>
          <div className="space-y-2">
            {quickActions.map((action, index) => (
              <button
                key={index}
                onClick={() => handleQuickAction(action.prompt)}
                className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left text-sm text-white/80 hover:bg-white/5 hover:text-white transition-colors"
              >
                <action.icon className="w-4 h-4 text-cyber-cyan" />
                {action.label}
              </button>
            ))}
          </div>
        </GlassCard>

        <GlassCard padding="sm">
          <h3 className="text-sm font-medium text-white/60 mb-3">Recent Chats</h3>
          <div className="space-y-2">
            {['Threat Analysis - APT29', 'CVE-2024-1234 Review', 'Code Security Audit'].map((chat, index) => (
              <button
                key={index}
                className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left text-sm text-white/60 hover:bg-white/5 hover:text-white transition-colors"
              >
                <MessageSquare className="w-4 h-4" />
                <span className="truncate">{chat}</span>
              </button>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* Chat Area */}
      <div className="flex-1 flex flex-col">
        <GlassCard className="flex-1 flex flex-col" padding="none">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            <AnimatePresence>
              {messages.map((message) => (
                <motion.div
                  key={message.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className={cn(
                    'flex gap-3',
                    message.role === 'user' && 'flex-row-reverse'
                  )}
                >
                  {/* Avatar */}
                  <div
                    className={cn(
                      'w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0',
                      message.role === 'assistant'
                        ? 'bg-gradient-to-br from-cyber-cyan/20 to-cyber-purple/20 border border-cyber-cyan/30'
                        : 'bg-gradient-to-br from-cyber-purple/20 to-cyber-pink/20 border border-cyber-purple/30'
                    )}
                  >
                    {message.role === 'assistant' ? (
                      <Bot className="w-4 h-4 text-cyber-cyan" />
                    ) : (
                      <User className="w-4 h-4 text-cyber-purple" />
                    )}
                  </div>

                  {/* Message Content */}
                  <div
                    className={cn(
                      'max-w-[80%] rounded-xl px-4 py-3',
                      message.role === 'assistant'
                        ? 'bg-white/5 border border-white/10'
                        : 'bg-cyber-purple/10 border border-cyber-purple/30'
                    )}
                  >
                    <div className="prose prose-invert prose-sm max-w-none">
                      {message.content.split('\n').map((line, i) => (
                        <p key={i} className="mb-2 last:mb-0 text-white/90 text-sm">
                          {line}
                        </p>
                      ))}
                    </div>
                    <p className="text-xs text-white/40 mt-2">
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>

            {loading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-3"
              >
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyber-cyan/20 to-cyber-purple/20 border border-cyber-cyan/30 flex items-center justify-center">
                  <Bot className="w-4 h-4 text-cyber-cyan" />
                </div>
                <div className="bg-white/5 border border-white/10 rounded-xl px-4 py-3">
                  <div className="flex items-center gap-2 text-white/60">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span className="text-sm">Analyzing...</span>
                  </div>
                </div>
              </motion.div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="p-4 border-t border-white/10">
            <div className="flex gap-3">
              <div className="flex-1 relative">
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ask about threats, vulnerabilities, or security analysis..."
                  rows={1}
                  className={cn(
                    'w-full px-4 py-3 rounded-xl resize-none',
                    'bg-white/5 border border-white/10',
                    'text-white placeholder:text-white/40',
                    'focus:outline-none focus:border-cyber-cyan/50',
                    'transition-all duration-200'
                  )}
                  style={{ minHeight: '48px', maxHeight: '200px' }}
                />
              </div>
              <NeonButton
                variant="cyan"
                onClick={sendMessage}
                disabled={!input.trim() || loading}
                icon={loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              >
                Send
              </NeonButton>
            </div>
            <p className="text-xs text-white/40 mt-2 text-center">
              Powered by Claude AI • Responses are for informational purposes only
            </p>
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
