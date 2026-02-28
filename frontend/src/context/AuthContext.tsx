import { createContext, useContext, useState, ReactNode, useEffect } from 'react'
import { User, AuthContextType } from '@/types'
import { apiClient } from '@/services/api'
import { getToken, setToken, getUser, setUser, clearAuth } from '@/utils/auth'

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUserState] = useState<User | null>(null)
  const [token, setTokenState] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // Initialize from localStorage
  useEffect(() => {
    const storedToken = getToken()
    const storedUser = getUser()
    if (storedToken && storedUser) {
      setTokenState(storedToken)
      setUserState(storedUser)
    }
    setIsLoading(false)
  }, [])

  const refreshUser = async () => {
    const userResponse = await apiClient.getCurrentUser()
    const userData: User = userResponse.data
    setUser(userData)
    setUserState(userData)
  }

  const login = async (email: string, password: string, rememberMe = false) => {
    setIsLoading(true)
    try {
      const response = await apiClient.login(email, password, rememberMe)
      const { access_token } = response.data
      
      if (!access_token) {
        throw new Error('No access token received from server')
      }
      
      setToken(access_token, rememberMe)
      setTokenState(access_token)

      try {
        await refreshUser()
      } catch (userError: any) {
        // If we can't get user info, at least we have the token.
        const basicUser: User = { 
          id: 0, 
          email, 
          created_at: new Date().toISOString() 
        }
        setUser(basicUser)
        setUserState(basicUser)
      }
    } finally {
      setIsLoading(false)
    }
  }

  const register = async (email: string, password: string, fullName?: string) => {
    setIsLoading(true)
    try {
      const response = await apiClient.register(email, password, fullName)
      
      if (!response.data) {
        throw new Error('No response data received from server')
      }
      // Registration successful; explicit login is required.
    } finally {
      setIsLoading(false)
    }
  }

  const logout = () => {
    clearAuth()
    setTokenState(null)
    setUserState(null)
  }

  const setAuthToken = async (newToken: string, rememberMe = true) => {
    setToken(newToken, rememberMe)
    setTokenState(newToken)
    
    // Fetch user data with new token
    try {
      await refreshUser()
    } catch (error) {
      console.error('Failed to fetch user after setting token:', error)
    }
  }

  return (
    <AuthContext.Provider value={{ user, token, isLoading, login, register, refreshUser, logout, setAuthToken }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
