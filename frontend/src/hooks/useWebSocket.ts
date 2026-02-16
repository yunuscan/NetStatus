import { useEffect, useRef, useState } from 'react'
import { io, Socket } from 'socket.io-client'
import { WS_URL } from '../config'
import { WebSocketMessage } from '../types'

export const useWebSocket = (onMessage?: (message: WebSocketMessage) => void) => {
  const socketRef = useRef<Socket | null>(null)
  const [isConnected, setIsConnected] = useState(false)

  useEffect(() => {
    // Create WebSocket connection
    socketRef.current = io(WS_URL, {
      transports: ['websocket'],
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: 10
    })

    socketRef.current.on('connect', () => {
      console.log('WebSocket connected')
      setIsConnected(true)
    })

    socketRef.current.on('disconnect', () => {
      console.log('WebSocket disconnected')
      setIsConnected(false)
    })

    socketRef.current.on('message', (data: WebSocketMessage) => {
      console.log('WebSocket message:', data)
      if (onMessage) {
        onMessage(data)
      }
    })

    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect()
      }
    }
  }, [onMessage])

  return { socket: socketRef.current, isConnected }
}
