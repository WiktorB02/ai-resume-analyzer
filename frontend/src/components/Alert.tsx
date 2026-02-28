import React, { useState, useEffect } from 'react'
import { AlertCircle, CheckCircle, Info } from 'lucide-react'

type AlertType = 'success' | 'error' | 'info'

interface AlertProps {
  type: AlertType
  message: string
  onClose?: () => void
  duration?: number
  className?: string
}

export const Alert: React.FC<AlertProps> = ({
  type,
  message,
  onClose,
  duration = 5000,
  className = '',
}) => {
  const [isVisible, setIsVisible] = useState(true)

  useEffect(() => {
    if (duration) {
      const timer = setTimeout(() => {
        setIsVisible(false)
        onClose?.()
      }, duration)
      return () => clearTimeout(timer)
    }
  }, [duration, onClose])

  if (!isVisible) return null

  const bgColor = {
    success: 'bg-green-100 dark:bg-green-900/30 border-green-400 dark:border-green-600',
    error: 'bg-red-100 dark:bg-red-900/30 border-red-400 dark:border-red-600',
    info: 'bg-blue-100 dark:bg-blue-900/30 border-blue-400 dark:border-blue-600',
  }

  const IconComponent = {
    success: CheckCircle,
    error: AlertCircle,
    info: Info,
  }

  const Icon = IconComponent[type]
  const textColor = {
    success: 'text-green-800 dark:text-green-200',
    error: 'text-red-800 dark:text-red-200',
    info: 'text-blue-800 dark:text-blue-200',
  }

  return (
    <div className={`
      border-l-4 p-4 rounded ${bgColor[type]}
      flex items-center gap-3
      ${className}
    `}>
      <Icon className={`h-5 w-5 ${textColor[type]}`} />
      <p className={textColor[type]}>{message}</p>
      <button
        onClick={() => {
          setIsVisible(false)
          onClose?.()
        }}
        className="ml-auto text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200"
      >
        ×
      </button>
    </div>
  )
}
