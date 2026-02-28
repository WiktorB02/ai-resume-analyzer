import React, { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { Loader2 } from 'lucide-react'

export const OAuthCallback: React.FC = () => {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { setAuthToken } = useAuth()
  const [error, setError] = useState('')

  useEffect(() => {
    const token = searchParams.get('token')
    const oauthError = searchParams.get('error')

    if (oauthError) {
      setError(oauthError)
      setTimeout(() => {
        navigate('/login?error=' + oauthError)
      }, 2000)
      return
    }

    if (token) {
      // Store the token
      setAuthToken(token)
      
      // Redirect to dashboard
      setTimeout(() => {
        navigate('/dashboard')
      }, 500)
    } else {
      setError('No authentication token received')
      setTimeout(() => {
        navigate('/login?error=oauth_failed')
      }, 2000)
    }
  }, [searchParams, navigate, setAuthToken])

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 to-purple-600 dark:from-blue-900 dark:to-purple-950 flex items-center justify-center">
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 max-w-md w-full mx-4">
        <div className="text-center">
          {error ? (
            <>
              <div className="w-16 h-16 bg-red-100 dark:bg-red-900 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-3xl">❌</span>
              </div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">
                Authentication Failed
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                {error}
              </p>
              <p className="text-sm text-gray-500 dark:text-gray-500">
                Redirecting to login...
              </p>
            </>
          ) : (
            <>
              <Loader2 className="w-16 h-16 text-blue-600 dark:text-blue-400 animate-spin mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">
                Completing Sign In
              </h2>
              <p className="text-gray-600 dark:text-gray-400">
                Please wait while we complete your authentication...
              </p>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
