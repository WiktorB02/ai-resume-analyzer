import React from 'react'
import { Link } from 'react-router-dom'
import { FileText, LogOut, Menu, X } from 'lucide-react'
import { useAuth } from '@/context/AuthContext'
import { ThemeToggle } from '@/components/ThemeToggle'
import { useState } from 'react'

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth()
  const [isOpen, setIsOpen] = useState(false)

  return (
    <nav className="bg-blue-600 dark:bg-blue-800 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center gap-2 font-bold text-xl hover:text-blue-100 dark:hover:text-blue-200 transition-colors">
              <FileText className="h-6 w-6" />
              Resume Analyzer
            </Link>
          </div>

          {/* Desktop menu */}
          <div className="hidden md:flex items-center gap-4">
            <ThemeToggle />
            {user ? (
              <>
                <span className="text-sm text-blue-100 dark:text-blue-200">{user.email}</span>
                <Link to="/profile" className="hover:bg-blue-700 dark:hover:bg-blue-900 px-3 py-2 rounded transition-colors">
                  Profile
                </Link>
                <Link to="/dashboard" className="hover:bg-blue-700 dark:hover:bg-blue-900 px-3 py-2 rounded transition-colors">
                  Dashboard
                </Link>
                <button
                  onClick={() => {
                    logout()
                    window.location.href = '/login'
                  }}
                  className="flex items-center gap-2 hover:bg-blue-700 dark:hover:bg-blue-900 px-3 py-2 rounded transition-colors"
                >
                  <LogOut className="h-4 w-4" />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="hover:bg-blue-700 dark:hover:bg-blue-900 px-3 py-2 rounded transition-colors">
                  Login
                </Link>
                <Link to="/register" className="hover:bg-blue-700 dark:hover:bg-blue-900 px-3 py-2 rounded transition-colors">
                  Register
                </Link>
              </>
            )}
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden flex items-center gap-2">
            <ThemeToggle />
            <button
              onClick={() => setIsOpen(!isOpen)}
              className="inline-flex items-center justify-center p-2 rounded-md hover:bg-blue-700 dark:hover:bg-blue-900 transition-colors"
            >
              {isOpen ? (
                <X className="h-6 w-6" />
              ) : (
                <Menu className="h-6 w-6" />
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile menu */}
      {isOpen && (
        <div className="md:hidden bg-blue-700 dark:bg-blue-900">
          <div className="px-2 pt-2 pb-3 space-y-1">
            {user ? (
              <>
                <div className="px-3 py-2 text-sm text-blue-100 dark:text-blue-200">{user.email}</div>
                <Link to="/profile" className="block hover:bg-blue-600 dark:hover:bg-blue-800 px-3 py-2 rounded transition-colors" onClick={() => setIsOpen(false)}>
                  Profile
                </Link>
                <Link to="/dashboard" className="block hover:bg-blue-600 dark:hover:bg-blue-800 px-3 py-2 rounded transition-colors" onClick={() => setIsOpen(false)}>
                  Dashboard
                </Link>
                <button
                  onClick={() => {
                    logout()
                    setIsOpen(false)
                    window.location.href = '/login'
                  }}
                  className="w-full text-left flex items-center gap-2 hover:bg-blue-600 dark:hover:bg-blue-800 px-3 py-2 rounded transition-colors"
                >
                  <LogOut className="h-4 w-4" />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="block hover:bg-blue-600 dark:hover:bg-blue-800 px-3 py-2 rounded transition-colors" onClick={() => setIsOpen(false)}>
                  Login
                </Link>
                <Link to="/register" className="block hover:bg-blue-600 dark:hover:bg-blue-800 px-3 py-2 rounded transition-colors" onClick={() => setIsOpen(false)}>
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </nav>
  )
}
