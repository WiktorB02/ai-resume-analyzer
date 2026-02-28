/**
 * useNotification Hook
 * Simple toast notification system
 */

import { useState, useCallback } from 'react'

export type NotificationType = 'success' | 'error' | 'info' | 'warning'

export interface Notification {
  id: string
  type: NotificationType
  message: string
  duration?: number
}

export const useNotification = () => {
  const [notifications, setNotifications] = useState<Notification[]>([])

  const addNotification = useCallback(
    (message: string, type: NotificationType = 'info', duration = 4000) => {
      const id = `${Date.now()}-${Math.random()}`
      const notification: Notification = { id, type, message, duration }

      setNotifications((prev) => [...prev, notification])

      if (duration > 0) {
        setTimeout(() => {
          removeNotification(id)
        }, duration)
      }

      return id
    },
    []
  )

  const removeNotification = useCallback((id: string) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id))
  }, [])

  const success = useCallback(
    (message: string, duration = 4000) => addNotification(message, 'success', duration),
    [addNotification]
  )

  const error = useCallback(
    (message: string, duration = 5000) => addNotification(message, 'error', duration),
    [addNotification]
  )

  const info = useCallback(
    (message: string, duration = 3000) => addNotification(message, 'info', duration),
    [addNotification]
  )

  const warning = useCallback(
    (message: string, duration = 4000) => addNotification(message, 'warning', duration),
    [addNotification]
  )

  return {
    notifications,
    addNotification,
    removeNotification,
    success,
    error,
    info,
    warning,
  }
}
