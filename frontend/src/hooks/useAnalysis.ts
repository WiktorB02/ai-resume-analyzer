import { useState, useEffect } from 'react'
import { Analysis } from '@/types'
import { apiClient } from '@/services/api'

interface UseAnalysisResult {
  analysis: Analysis | null
  isLoading: boolean
  error: string | null
  refetch: () => Promise<void>
}

export const useAnalysis = (id: number | null): UseAnalysisResult => {
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [isLoading, setIsLoading] = useState(!!id)
  const [error, setError] = useState<string | null>(null)

  const fetchAnalysis = async () => {
    if (!id) {
      setIsLoading(false)
      return
    }

    setIsLoading(true)
    setError(null)
    try {
      const response = await apiClient.getAnalysis(id)
      setAnalysis(response.data)
    } catch (err: any) {
      setError(err.message || 'Failed to load analysis')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    fetchAnalysis()
  }, [id])

  return {
    analysis,
    isLoading,
    error,
    refetch: fetchAnalysis,
  }
}
