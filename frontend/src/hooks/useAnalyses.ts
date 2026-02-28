import { useState, useEffect } from 'react'
import { Analysis } from '@/types'
import { apiClient } from '@/services/api'

interface UseAnalysesResult {
  analyses: Analysis[]
  isLoading: boolean
  error: string | null
  refetch: () => Promise<void>
}

export const useAnalyses = (): UseAnalysesResult => {
  const [analyses, setAnalyses] = useState<Analysis[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchAnalyses = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await apiClient.getAnalyses()
      setAnalyses(response.data || [])
    } catch (err: any) {
      setError(err.message || 'Failed to load analyses')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    fetchAnalyses()
  }, [])

  return {
    analyses,
    isLoading,
    error,
    refetch: fetchAnalyses,
  }
}
