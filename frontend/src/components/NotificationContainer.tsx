/**
 * NotificationContainer Component
 * Displays toast notifications
 */

import React from 'react'
import { CheckCircle, AlertCircle, Info, AlertTriangle, X } from 'lucide-react'
import { Notification, NotificationType } from '@/hooks/useNotification'

interface NotificationContainerProps {
  notifications: Notification[]
  onRemove: (id: string) => void
}

const getIcon = (type: NotificationType) => {
  switch (type) {
    case 'success':
      return <CheckCircle className="w-5 h-5 flex-shrink-0" />
    case 'error':
      return <AlertCircle className="w-5 h-5 flex-shrink-0" />
    case 'warning':
      return <AlertTriangle className="w-5 h-5 flex-shrink-0" />
    case 'info':
    default:
      return <Info className="w-5 h-5 flex-shrink-0" />
  }
}

const getColors = (type: NotificationType) => {
  switch (type) {
    case 'success':
      return 'bg-green-50 border-green-200 text-green-800'
    case 'error':
      return 'bg-red-50 border-red-200 text-red-800'
    case 'warning':
      return 'bg-yellow-50 border-yellow-200 text-yellow-800'
    case 'info':
    default:
      return 'bg-blue-50 border-blue-200 text-blue-800'
  }
}

const getIconColor = (type: NotificationType) => {
  switch (type) {
    case 'success':
      return 'text-green-400'
    case 'error':
      return 'text-red-400'
    case 'warning':
      return 'text-yellow-400'
    case 'info':
    default:
      return 'text-blue-400'
  }
}

const NotificationItem: React.FC<{
  notification: Notification
  onRemove: (id: string) => void
}> = ({ notification, onRemove }) => {
  return (
    <div
      className={`flex items-start gap-3 border rounded-lg p-4 ${getColors(
        notification.type
      )}`}
    >
      <div className={`flex-shrink-0 ${getIconColor(notification.type)}`}>
        {getIcon(notification.type)}
      </div>
      <div className="flex-1">
        <p className="text-sm font-medium">{notification.message}</p>
      </div>
      <button
        onClick={() => onRemove(notification.id)}
        className="flex-shrink-0 text-current hover:opacity-70 transition-opacity"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  )
}

export const NotificationContainer: React.FC<NotificationContainerProps> = ({
  notifications,
  onRemove,
}) => {
  if (notifications.length === 0) return null

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm">
      {notifications.map((notification) => (
        <NotificationItem
          key={notification.id}
          notification={notification}
          onRemove={onRemove}
        />
      ))}
    </div>
  )
}
