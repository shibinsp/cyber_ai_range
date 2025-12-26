/**
 * WebSocket Service for Real-time Updates
 */

type MessageHandler = (data: unknown) => void
type ConnectionHandler = () => void

interface WebSocketMessage {
  type: string
  channel?: string
  data?: unknown
  timestamp?: string
  [key: string]: unknown
}

class WebSocketService {
  private socket: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private messageHandlers: Map<string, Set<MessageHandler>> = new Map()
  private connectionHandlers: {
    onConnect: Set<ConnectionHandler>
    onDisconnect: Set<ConnectionHandler>
    onError: Set<ConnectionHandler>
  } = {
    onConnect: new Set(),
    onDisconnect: new Set(),
    onError: new Set(),
  }
  private pingInterval: ReturnType<typeof setInterval> | null = null
  private subscribedChannels: Set<string> = new Set()

  private getWsUrl(): string {
    const apiUrl = import.meta.env.VITE_API_URL || '/api/v1'
    // Convert http(s) to ws(s)
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const baseUrl = apiUrl.startsWith('http')
      ? apiUrl.replace(/^https?:/, wsProtocol)
      : `${wsProtocol}//${window.location.host}${apiUrl}`
    return baseUrl
  }

  connect(channels: string[] = ['dashboard']): void {
    if (this.socket?.readyState === WebSocket.OPEN) {
      // Already connected, just subscribe to new channels
      channels.forEach(channel => this.subscribe(channel))
      return
    }

    const token = localStorage.getItem('access_token') || ''
    const channelParam = channels.join(',')
    const wsUrl = `${this.getWsUrl()}/ws?token=${token}&channels=${channelParam}`

    try {
      this.socket = new WebSocket(wsUrl)
      this.subscribedChannels = new Set(channels)

      this.socket.onopen = () => {
        console.log('[WebSocket] Connected')
        this.reconnectAttempts = 0
        this.startPingInterval()
        this.connectionHandlers.onConnect.forEach(handler => handler())
      }

      this.socket.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data)
          this.handleMessage(message)
        } catch (error) {
          console.error('[WebSocket] Failed to parse message:', error)
        }
      }

      this.socket.onclose = (event) => {
        console.log('[WebSocket] Disconnected:', event.code, event.reason)
        this.stopPingInterval()
        this.connectionHandlers.onDisconnect.forEach(handler => handler())
        this.attemptReconnect()
      }

      this.socket.onerror = (error) => {
        console.error('[WebSocket] Error:', error)
        this.connectionHandlers.onError.forEach(handler => handler())
      }
    } catch (error) {
      console.error('[WebSocket] Connection failed:', error)
    }
  }

  disconnect(): void {
    this.stopPingInterval()
    if (this.socket) {
      this.socket.close()
      this.socket = null
    }
    this.subscribedChannels.clear()
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1)
      console.log(`[WebSocket] Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`)
      setTimeout(() => {
        this.connect(Array.from(this.subscribedChannels))
      }, delay)
    } else {
      console.error('[WebSocket] Max reconnection attempts reached')
    }
  }

  private startPingInterval(): void {
    this.pingInterval = setInterval(() => {
      this.send({ action: 'ping' })
    }, 30000) // Ping every 30 seconds
  }

  private stopPingInterval(): void {
    if (this.pingInterval) {
      clearInterval(this.pingInterval)
      this.pingInterval = null
    }
  }

  private handleMessage(message: WebSocketMessage): void {
    const { type, channel } = message

    // Handle specific message types
    if (type === 'pong') {
      return // Ping response, no action needed
    }

    // Notify type-specific handlers
    const typeHandlers = this.messageHandlers.get(type)
    if (typeHandlers) {
      typeHandlers.forEach(handler => handler(message.data))
    }

    // Notify channel-specific handlers
    if (channel) {
      const channelHandlers = this.messageHandlers.get(`channel:${channel}`)
      if (channelHandlers) {
        channelHandlers.forEach(handler => handler(message))
      }
    }

    // Notify global handlers
    const allHandlers = this.messageHandlers.get('*')
    if (allHandlers) {
      allHandlers.forEach(handler => handler(message))
    }
  }

  send(data: object): void {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(data))
    }
  }

  subscribe(channel: string): void {
    if (!this.subscribedChannels.has(channel)) {
      this.subscribedChannels.add(channel)
      this.send({ action: 'subscribe', channel })
    }
  }

  unsubscribe(channel: string): void {
    if (this.subscribedChannels.has(channel)) {
      this.subscribedChannels.delete(channel)
      this.send({ action: 'unsubscribe', channel })
    }
  }

  // Event handlers for specific message types
  on(type: string, handler: MessageHandler): () => void {
    if (!this.messageHandlers.has(type)) {
      this.messageHandlers.set(type, new Set())
    }
    this.messageHandlers.get(type)!.add(handler)

    // Return unsubscribe function
    return () => {
      this.messageHandlers.get(type)?.delete(handler)
    }
  }

  // Event handlers for channels
  onChannel(channel: string, handler: MessageHandler): () => void {
    return this.on(`channel:${channel}`, handler)
  }

  // Connection event handlers
  onConnect(handler: ConnectionHandler): () => void {
    this.connectionHandlers.onConnect.add(handler)
    return () => this.connectionHandlers.onConnect.delete(handler)
  }

  onDisconnect(handler: ConnectionHandler): () => void {
    this.connectionHandlers.onDisconnect.add(handler)
    return () => this.connectionHandlers.onDisconnect.delete(handler)
  }

  onError(handler: ConnectionHandler): () => void {
    this.connectionHandlers.onError.add(handler)
    return () => this.connectionHandlers.onError.delete(handler)
  }

  // Convenience methods for specific event types
  onAlert(handler: (alert: unknown) => void): () => void {
    return this.on('new_alert', handler)
  }

  onScanProgress(handler: (data: { scan_id: string; progress: number; status: string }) => void): () => void {
    return this.on('scan_progress', handler)
  }

  onSimulationUpdate(handler: (data: { simulation_id: string; status: string; step?: unknown }) => void): () => void {
    return this.on('simulation_update', handler)
  }

  onMetricsUpdate(handler: (metrics: unknown) => void): () => void {
    return this.on('metrics_update', handler)
  }

  onThreat(handler: (threat: unknown) => void): () => void {
    return this.on('new_threat', handler)
  }

  onLabUpdate(handler: (data: { lab_id: string; status: string; output?: string }) => void): () => void {
    return this.on('lab_update', handler)
  }

  onCTFUpdate(handler: (data: unknown) => void): () => void {
    return this.on('ctf_solve', handler)
  }

  isConnected(): boolean {
    return this.socket?.readyState === WebSocket.OPEN
  }

  getSubscribedChannels(): string[] {
    return Array.from(this.subscribedChannels)
  }
}

// Export singleton instance
export const wsService = new WebSocketService()

// React hook for using WebSocket
import { useEffect, useState } from 'react'

export function useWebSocket(channels: string[] = ['dashboard']) {
  const [isConnected, setIsConnected] = useState(false)

  useEffect(() => {
    // Connect when hook is mounted
    wsService.connect(channels)

    const unsubConnect = wsService.onConnect(() => setIsConnected(true))
    const unsubDisconnect = wsService.onDisconnect(() => setIsConnected(false))

    return () => {
      unsubConnect()
      unsubDisconnect()
    }
  }, [channels.join(',')])

  return {
    isConnected,
    subscribe: (channel: string) => wsService.subscribe(channel),
    unsubscribe: (channel: string) => wsService.unsubscribe(channel),
    on: (type: string, handler: MessageHandler) => wsService.on(type, handler),
    onChannel: (channel: string, handler: MessageHandler) => wsService.onChannel(channel, handler),
    send: (data: object) => wsService.send(data),
  }
}

export function useWebSocketEvent<T>(eventType: string, handler: (data: T) => void) {
  useEffect(() => {
    const unsubscribe = wsService.on(eventType, handler as MessageHandler)
    return unsubscribe
  }, [eventType, handler])
}

export function useWebSocketChannel(channel: string, handler: MessageHandler) {
  useEffect(() => {
    wsService.subscribe(channel)
    const unsubscribe = wsService.onChannel(channel, handler)

    return () => {
      unsubscribe()
      wsService.unsubscribe(channel)
    }
  }, [channel, handler])
}
