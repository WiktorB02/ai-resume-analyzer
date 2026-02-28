import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Card, Button, Alert } from '@/components'
import {
  StatCardSkeleton,
  AnalysisCardSkeleton,
} from '@/components/SkeletonLoader'
import { StatCard } from '@/components/StatCard'
import { ScoreChart } from '@/components/ScoreChart'
import { ScoreDistributionChart } from '@/components/ScoreDistributionChart'
import { ProgressChart } from '@/components/ProgressChart'
import { NotificationContainer } from '@/components/NotificationContainer'
import { useNotification } from '@/hooks/useNotification'
import { apiClient } from '@/services/api'
import { Analysis } from '@/types'
import {
  Trash2,
  Eye,
  BarChart3,
  TrendingUp,
  Calendar,
  Filter,
} from 'lucide-react'

interface UserStats {
  total_analyses: number
  average_score: number
  total_characters_analyzed: number
  first_analysis_date: string
  latest_analysis_date: string
  analyses_this_month: number
}

interface PaginatedResponse {
  items: Analysis[]
  total: number
  page: number
  limit: number
  pages: number
}

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<UserStats | null>(null)
  const [analyses, setAnalyses] = useState<Analysis[]>([])
  const [paginationData, setPaginationData] = useState({
    page: 1,
    limit: 10,
    total: 0,
    pages: 0,
  })
  const [sortBy, setSortBy] = useState('date_desc')
  const [scoreFilter, setScoreFilter] = useState({ min: 0, max: 100 })
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const { notifications, removeNotification, success, error: errorNotif } =
    useNotification()

  useEffect(() => {
    fetchData()
  }, [])

  useEffect(() => {
    fetchAnalyses(1) // Reset to page 1 when filters change
  }, [sortBy, scoreFilter])

  const fetchData = async () => {
    setIsLoading(true)
    try {
      const [statsResponse, analysesResponse] = await Promise.all([
        apiClient.getUserStats(),
        apiClient.getAnalyses(1, paginationData.limit, sortBy, scoreFilter.min, scoreFilter.max),
      ])

      setStats(statsResponse.data)
      handleAnalysesResponse(analysesResponse.data)
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to load data'
      setError(errorMessage)
      errorNotif(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  const fetchAnalyses = async (page: number) => {
    try {
      const response = await apiClient.getAnalyses(
        page,
        paginationData.limit,
        sortBy,
        scoreFilter.min,
        scoreFilter.max
      )
      handleAnalysesResponse(response.data)
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to load analyses'
      setError(errorMessage)
      errorNotif(errorMessage)
    }
  }

  const handleAnalysesResponse = (data: PaginatedResponse) => {
    setAnalyses(data.items || [])
    setPaginationData({
      page: data.page,
      limit: data.limit,
      total: data.total,
      pages: data.pages,
    })
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this analysis?')) {
      return
    }

    try {
      await apiClient.deleteAnalysis(id)
      setAnalyses(analyses.filter((a) => a.id !== id))
      success('Analysis deleted successfully')
      // Refresh stats
      const statsResponse = await apiClient.getUserStats()
      setStats(statsResponse.data)
    } catch (err) {
      errorNotif('Failed to delete analysis')
    }
  }

  const handleScoreFilterChange = (type: 'min' | 'max', value: number) => {
    setScoreFilter((prev) => ({
      ...prev,
      [type]: value,
    }))
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {Array(4).fill(0).map((_, i) => (
              <StatCardSkeleton key={i} />
            ))}
          </div>
          <div className="space-y-3">
            {Array(5).fill(0).map((_, i) => (
              <AnalysisCardSkeleton key={i} />
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <>
      <NotificationContainer
        notifications={notifications}
        onRemove={removeNotification}
      />
      <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="flex justify-between items-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">Analytics Dashboard</h1>
            <Link to="/upload">
              <Button variant="primary">Analyze New Resume</Button>
            </Link>
          </div>

          {error && <Alert type="error" message={error} className="mb-4" />}

          {/* Stats Cards */}
          {stats && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
              <StatCard
                icon={<BarChart3 />}
                label="Total Analyses"
                value={stats.total_analyses}
                color="blue"
              />
              <StatCard
                icon={<TrendingUp />}
                label="Average Score"
                value={stats.average_score ? `${stats.average_score.toFixed(1)}/100` : 'N/A'}
                color="green"
              />
              <StatCard
                icon={<Calendar />}
                label="This Month"
                value={stats.analyses_this_month}
                color="purple"
              />
              <StatCard
                icon={<Filter />}
                label="Total Characters"
                value={`${(stats.total_characters_analyzed / 1000).toFixed(1)}K`}
                color="orange"
              />
            </div>
          )}

          {/* Score Trend Chart */}
          {analyses.length > 0 && (
            <>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                <Card className="p-6 bg-white dark:bg-gray-800">
                  <ScoreChart analyses={analyses} />
                </Card>
                <Card className="p-6 bg-white dark:bg-gray-800">
                  <ScoreDistributionChart analyses={analyses} />
                </Card>
              </div>
              
              {analyses.length >= 2 && (
                <Card className="mb-6 p-6 bg-white dark:bg-gray-800">
                  <ProgressChart analyses={analyses} />
                </Card>
              )}
            </>
          )}

          {/* Filter and Sort Controls */}
          <Card className="mb-6 p-4 bg-white dark:bg-gray-800">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Sort By
                </label>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
                >
                  <option value="date_desc">Newest First</option>
                  <option value="date_asc">Oldest First</option>
                  <option value="score_desc">Highest Score First</option>
                  <option value="score_asc">Lowest Score First</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Min Score: {scoreFilter.min}
                </label>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={scoreFilter.min}
                  onChange={(e) =>
                    handleScoreFilterChange('min', parseInt(e.target.value))
                  }
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Max Score: {scoreFilter.max}
                </label>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={scoreFilter.max}
                  onChange={(e) =>
                    handleScoreFilterChange('max', parseInt(e.target.value))
                  }
                  className="w-full"
                />
              </div>
            </div>
          </Card>

          {/* Analyses List */}
          {analyses.length === 0 ? (
            <Card className="text-center py-12 bg-white dark:bg-gray-800">
              <p className="text-gray-600 dark:text-gray-300 mb-4">No analyses found</p>
              <Link to="/upload">
                <Button variant="primary">Start Your First Analysis</Button>
              </Link>
            </Card>
          ) : (
            <>
              <div className="grid gap-4 mb-6">
                {analyses.map((analysis) => (
                  <Card key={analysis.id} className="bg-white dark:bg-gray-800">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-4 mb-2">
                          <h3 className="font-semibold text-lg text-gray-900 dark:text-gray-100">
                            Analysis #{analysis.id}
                          </h3>
                          <span
                            className={`
                        px-3 py-1 rounded-full text-sm font-semibold
                        ${
                          analysis.score >= 70
                            ? 'bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-300'
                            : 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-300'
                        }
                      `}
                          >
                            Score: {analysis.score}/100
                          </span>
                        </div>
                        <p className="text-gray-600 dark:text-gray-300 text-sm mb-2 line-clamp-2">
                          {(analysis.resume_preview || analysis.resume_text || '').substring(0, 150)}
                          {(analysis.resume_preview || analysis.resume_text || '').length > 150 ? '...' : ''}
                        </p>
                        <p className="text-gray-500 dark:text-gray-400 text-xs">
                          {new Date(analysis.created_at).toLocaleDateString(undefined, {
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </p>
                      </div>

                      <div className="flex gap-2 ml-4">
                        <Link to={`/analysis/${analysis.id}`}>
                          <Button variant="secondary" size="sm">
                            <Eye className="h-4 w-4" />
                          </Button>
                        </Link>
                        <Button
                          variant="danger"
                          size="sm"
                          onClick={() => handleDelete(analysis.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>

              {/* Pagination Controls */}
              {paginationData.pages > 1 && (
                <div className="flex items-center justify-center gap-2 mt-6">
                  <Button
                    variant="secondary"
                    onClick={() =>
                      fetchAnalyses(Math.max(1, paginationData.page - 1))
                    }
                    disabled={paginationData.page === 1}
                  >
                    Previous
                  </Button>

                  {Array.from({ length: paginationData.pages }).map((_, i) => (
                    <Button
                      key={i + 1}
                      variant={paginationData.page === i + 1 ? 'primary' : 'secondary'}
                      onClick={() => fetchAnalyses(i + 1)}
                      size="sm"
                    >
                      {i + 1}
                    </Button>
                  ))}

                  <Button
                    variant="secondary"
                    onClick={() =>
                      fetchAnalyses(
                        Math.min(paginationData.pages, paginationData.page + 1)
                      )
                    }
                    disabled={paginationData.page === paginationData.pages}
                  >
                    Next
                  </Button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </>
  )
}
