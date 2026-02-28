import axios, { AxiosInstance, AxiosError } from 'axios'
import { getToken, clearAuth } from '@/utils/auth'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

class APIClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Add token to requests
    this.client.interceptors.request.use((config) => {
      const token = getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // Handle errors
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        const requestUrl = error.config?.url || ''
        const isAuthRequest = requestUrl.includes('/api/auth/login') || requestUrl.includes('/api/auth/register')

        if (error.response?.status === 401 && !isAuthRequest) {
          clearAuth()
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Auth endpoints
  register(email: string, password: string, fullName?: string) {
    return this.client.post('/api/auth/register', { email, password, full_name: fullName || undefined })
  }

  login(email: string, password: string, rememberMe = false) {
    return this.client.post('/api/auth/login', { email, password, remember_me: rememberMe })
  }

  getCurrentUser() {
    return this.client.get('/api/auth/me')
  }

  getUserStats() {
    return this.client.get('/api/auth/stats')
  }

  updateUser(data: { email?: string; current_password?: string; new_password?: string }) {
    return this.client.put('/api/auth/me', data)
  }

  deleteAccount() {
    return this.client.delete('/api/auth/me')
  }

  getOAuthProviders() {
    return this.client.get('/api/auth/oauth/providers')
  }

  // OAuth login - returns the URL to redirect to
  getOAuthLoginUrl(provider: string) {
    return `${API_BASE_URL}/api/auth/oauth/${provider}`
  }

  // Analysis endpoints
  analyzeResume(resumeText: string, jobDescription?: string) {
    return this.client.post('/api/resume/analyze', {
      resume_text: resumeText,
      job_description: jobDescription || undefined,
    })
  }

  analyzeResumeFile(file: File, jobDescription?: string) {
    const formData = new FormData()
    formData.append('file', file)
    if (jobDescription?.trim()) {
      formData.append('job_description', jobDescription.trim())
    }
    return this.client.post('/api/resume/analyze-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  }

  getAnalyses(page = 1, limit = 10, sortBy = 'date_desc', minScore?: number, maxScore?: number) {
    const params: Record<string, any> = { page, limit, sort_by: sortBy }
    if (minScore !== undefined) params.min_score = minScore
    if (maxScore !== undefined) params.max_score = maxScore
    return this.client.get('/api/resume/analyses', { params })
  }

  getAnalysis(id: number) {
    return this.client.get(`/api/resume/analyses/${id}`)
  }

  deleteAnalysis(id: number) {
    return this.client.delete(`/api/resume/analyses/${id}`)
  }

  exportAnalysis(id: number, format: 'json' | 'csv') {
    return this.client.get(`/api/resume/analyses/${id}/export`, {
      params: { format },
      responseType: 'blob',
    })
  }

  createShareLink(id: number, expiresHours = 72) {
    return this.client.post(`/api/resume/analyses/${id}/share`, null, {
      params: { expires_hours: expiresHours },
    })
  }

  getSharedAnalysis(shareToken: string) {
    return this.client.get(`/api/resume/shared/${shareToken}`)
  }

  // Billing endpoints
  getSubscription() {
    return this.client.get('/api/billing/subscription')
  }

  createCheckoutSession() {
    return this.client.post('/api/billing/checkout-session')
  }

  devActivatePremium(enabled: boolean) {
    return this.client.post('/api/billing/dev/activate-premium', { enabled })
  }


}

export const apiClient = new APIClient()
