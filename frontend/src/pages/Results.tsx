import React, { useState, useEffect, useMemo } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Button, Loading, Alert } from '@/components'
import { useAuth } from '@/context/AuthContext'
import { apiClient } from '@/services/api'
import { Analysis } from '@/types'
import { ArrowLeft, CheckCircle, AlertCircle, Lightbulb, Download, Share2, Copy, Crown, Target, ListChecks, Sparkles } from 'lucide-react'

export const Results: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [shareLink, setShareLink] = useState('')
  const [showShareModal, setShowShareModal] = useState(false)
  const [exportLoading, setExportLoading] = useState(false)

  const isPremium = user?.is_premium || false

  useEffect(() => {
    if (id) {
      fetchAnalysis()
    }
  }, [id])

  const fetchAnalysis = async () => {
    setIsLoading(true)
    try {
      const response = await apiClient.getAnalysis(parseInt(id!))
      setAnalysis(response.data)
    } catch (err: any) {
      setError('Failed to load analysis')
    } finally {
      setIsLoading(false)
    }
  }

  const handleExport = async (format: 'json' | 'csv') => {
    if (!isPremium) {
      alert('Export is available on premium plan only. Upgrade to access this feature!')
      navigate('/profile')
      return
    }

    setExportLoading(true)
    try {
      const response = await apiClient.exportAnalysis(parseInt(id!), format)
      const blob = new Blob([response.data], {
        type: format === 'json' ? 'application/json' : 'text/csv',
      })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `analysis-${id}.${format}`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err: any) {
      if (err.response?.status === 402) {
        alert('Export is available on premium plan only')
        navigate('/profile')
      } else {
        alert('Failed to export analysis')
      }
    } finally {
      setExportLoading(false)
    }
  }

  const handleShare = async () => {
    if (!isPremium) {
      alert('Sharing is available on premium plan only. Upgrade to access this feature!')
      navigate('/profile')
      return
    }

    try {
      const response = await apiClient.createShareLink(parseInt(id!), 72)
      setShareLink(response.data.share_url)
      setShowShareModal(true)
    } catch (err: any) {
      if (err.response?.status === 402) {
        alert('Sharing is available on premium plan only')
        navigate('/profile')
      } else {
        alert('Failed to create share link')
      }
    }
  }

  const copyShareLink = () => {
    navigator.clipboard.writeText(shareLink)
    alert('Link copied to clipboard!')
  }

  if (isLoading) {
    return <Loading />
  }

  if (error || !analysis) {
    return (
      <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4">
        <div className="max-w-4xl mx-auto">
          <Button
            variant="secondary"
            onClick={() => navigate('/dashboard')}
            className="mb-4"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Dashboard
          </Button>
          <Alert type="error" message={error || 'Analysis not found'} />
        </div>
      </div>
    )
  }

  const feedback = analysis.feedback
  const scoreBreakdown = feedback.score_breakdown
  const keywordMatch = feedback.keyword_match
  const parsedSections = feedback.parsed_sections
  const actionableTips = feedback.actionable_tips

  const highlightedResume = useMemo(() => {
    const text = analysis.resume_text || ''
    const words = (keywordMatch?.matched || []).filter((word) => word.length >= 3)
    if (!words.length || !text) {
      return [{ text, highlighted: false }]
    }

    const escaped = words.map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
    const regex = new RegExp(`(${escaped.join('|')})`, 'gi')
    const chunks = text.split(regex)

    return chunks.map((chunk) => ({
      text: chunk,
      highlighted: words.some((w) => w.toLowerCase() === chunk.toLowerCase()),
    }))
  }, [analysis.resume_text, keywordMatch])

  const radarPoints = useMemo(() => {
    if (!scoreBreakdown) return ''
    const values = [
      scoreBreakdown.relevance,
      scoreBreakdown.completeness,
      scoreBreakdown.readability,
      scoreBreakdown.overall,
    ]
    const centerX = 120
    const centerY = 120
    const radius = 90
    return values
      .map((value, index) => {
        const angle = (Math.PI * 2 * index) / values.length - Math.PI / 2
        const scaled = (Math.max(0, Math.min(100, value)) / 100) * radius
        const x = centerX + Math.cos(angle) * scaled
        const y = centerY + Math.sin(angle) * scaled
        return `${x},${y}`
      })
      .join(' ')
  }, [scoreBreakdown])

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <Button
            variant="secondary"
            onClick={() => navigate('/dashboard')}
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Dashboard
          </Button>

          <div className="flex gap-2">
            <Button
              variant="secondary"
              onClick={handleShare}
              disabled={!isPremium}
              title={!isPremium ? 'Premium feature' : 'Share analysis'}
            >
              <Share2 className="h-4 w-4 mr-2" />
              Share
              {!isPremium && <Crown className="h-3 w-3 ml-1" />}
            </Button>
            <div className="relative group">
              <Button
                variant="secondary"
                disabled={exportLoading || !isPremium}
                title={!isPremium ? 'Premium feature' : 'Export analysis'}
              >
                <Download className="h-4 w-4 mr-2" />
                Export
                {!isPremium && <Crown className="h-3 w-3 ml-1" />}
              </Button>
              {isPremium && (
                <div className="absolute right-0 mt-2 w-40 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg hidden group-hover:block z-10">
                  <button
                    onClick={() => handleExport('json')}
                    className="w-full px-4 py-2 text-left text-sm hover:bg-gray-100 dark:hover:bg-gray-700 dark:text-gray-200 rounded-t-lg"
                  >
                    Export as JSON
                  </button>
                  <button
                    onClick={() => handleExport('csv')}
                    className="w-full px-4 py-2 text-left text-sm hover:bg-gray-100 dark:hover:bg-gray-700 dark:text-gray-200 rounded-b-lg"
                  >
                    Export as CSV
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Share Modal */}
        {showShareModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <Card className="max-w-lg w-full bg-white dark:bg-gray-800">
              <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-gray-100">Share Analysis</h2>
              <p className="text-gray-600 dark:text-gray-300 mb-4">
                Share this secure link with others. It will expire in 72 hours.
              </p>
              <div className="flex gap-2 mb-4">
                <input
                  type="text"
                  value={shareLink}
                  readOnly
                  className="flex-1 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100"
                />
                <Button variant="primary" onClick={copyShareLink}>
                  <Copy className="h-4 w-4" />
                </Button>
              </div>
              <Button variant="secondary" onClick={() => setShowShareModal(false)} className="w-full">
                Close
              </Button>
            </Card>
          </div>
        )}

        {/* Score Card */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <div className="text-center">
            <p className="text-gray-600 dark:text-gray-400 mb-2">Resume Score</p>
            <div className={`
              text-6xl font-bold mb-2
              ${analysis.score >= 70 ? 'text-green-600 dark:text-green-400' : analysis.score >= 50 ? 'text-yellow-600 dark:text-yellow-400' : 'text-red-600 dark:text-red-400'}
            `}>
              {analysis.score}
            </div>
            <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-4 mb-4">
              <div
                className={`
                  h-4 rounded-full
                  ${analysis.score >= 70 ? 'bg-green-600' : analysis.score >= 50 ? 'bg-yellow-600' : 'bg-red-600'}
                `}
                style={{ width: `${analysis.score}%` }}
              ></div>
            </div>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              {new Date(analysis.created_at).toLocaleDateString()} at {new Date(analysis.created_at).toLocaleTimeString()}
            </p>
          </div>
        </Card>

        {/* Score Breakdown */}
        {scoreBreakdown && (
          <Card className="mb-6 bg-white dark:bg-gray-800">
            <div className="flex items-center gap-2 mb-4">
              <Target className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Score Breakdown</h2>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="space-y-4">
                {[
                  { label: 'Relevance', value: scoreBreakdown.relevance, color: 'bg-blue-600' },
                  { label: 'Completeness', value: scoreBreakdown.completeness, color: 'bg-green-600' },
                  { label: 'Readability', value: scoreBreakdown.readability, color: 'bg-purple-600' },
                  { label: 'Overall', value: scoreBreakdown.overall, color: 'bg-indigo-600' },
                ].map((item) => (
                  <div key={item.label}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-700 dark:text-gray-300">{item.label}</span>
                      <span className="font-semibold text-gray-900 dark:text-gray-100">{item.value.toFixed(1)}</span>
                    </div>
                    <div className="w-full h-3 bg-gray-200 dark:bg-gray-700 rounded-full">
                      <div className={`h-3 rounded-full ${item.color}`} style={{ width: `${Math.max(0, Math.min(100, item.value))}%` }} />
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex items-center justify-center">
                <svg width="240" height="240" viewBox="0 0 240 240" className="text-gray-300 dark:text-gray-600">
                  <circle cx="120" cy="120" r="90" fill="none" stroke="currentColor" strokeWidth="1" />
                  <circle cx="120" cy="120" r="67" fill="none" stroke="currentColor" strokeWidth="1" />
                  <circle cx="120" cy="120" r="45" fill="none" stroke="currentColor" strokeWidth="1" />
                  <circle cx="120" cy="120" r="22" fill="none" stroke="currentColor" strokeWidth="1" />
                  <line x1="120" y1="30" x2="120" y2="210" stroke="currentColor" strokeWidth="1" />
                  <line x1="30" y1="120" x2="210" y2="120" stroke="currentColor" strokeWidth="1" />
                  {radarPoints && (
                    <polygon points={radarPoints} fill="rgba(79,70,229,0.35)" stroke="rgb(79,70,229)" strokeWidth="2" />
                  )}
                  <text x="120" y="18" textAnchor="middle" className="fill-gray-700 dark:fill-gray-200 text-xs">Relevance</text>
                  <text x="222" y="124" textAnchor="end" className="fill-gray-700 dark:fill-gray-200 text-xs">Completeness</text>
                  <text x="120" y="236" textAnchor="middle" className="fill-gray-700 dark:fill-gray-200 text-xs">Readability</text>
                  <text x="18" y="124" textAnchor="start" className="fill-gray-700 dark:fill-gray-200 text-xs">Overall</text>
                </svg>
              </div>
            </div>
          </Card>
        )}

        {/* Keyword Insights */}
        {keywordMatch && (
          <Card className="mb-6 bg-white dark:bg-gray-800">
            <div className="flex items-center gap-2 mb-4">
              <Sparkles className="h-6 w-6 text-pink-600 dark:text-pink-400" />
              <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Keyword Match</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <h3 className="font-semibold text-green-700 dark:text-green-400 mb-2">Matched</h3>
                <div className="flex flex-wrap gap-2">
                  {(keywordMatch.matched || []).slice(0, 20).map((keyword) => (
                    <span key={keyword} className="px-2 py-1 text-xs rounded-full bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-300">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <h3 className="font-semibold text-yellow-700 dark:text-yellow-400 mb-2">Missing</h3>
                <div className="flex flex-wrap gap-2">
                  {(keywordMatch.missing || []).slice(0, 20).map((keyword) => (
                    <span key={keyword} className="px-2 py-1 text-xs rounded-full bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-300">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <h3 className="font-semibold text-blue-700 dark:text-blue-400 mb-2">Suggested</h3>
                <div className="flex flex-wrap gap-2">
                  {(keywordMatch.suggested || []).slice(0, 20).map((keyword) => (
                    <span key={keyword} className="px-2 py-1 text-xs rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-300">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </Card>
        )}

        {/* Parsed Sections */}
        {parsedSections && (
          <Card className="mb-6 bg-white dark:bg-gray-800">
            <div className="flex items-center gap-2 mb-4">
              <ListChecks className="h-6 w-6 text-cyan-600 dark:text-cyan-400" />
              <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Extracted CV Sections</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Personal Info</h3>
                <div className="space-y-1 text-sm text-gray-700 dark:text-gray-300">
                  {Object.keys(parsedSections.personal_info || {}).length > 0 ? (
                    Object.entries(parsedSections.personal_info || {}).map(([key, value]) => (
                      <div key={key}><span className="capitalize font-medium">{key}:</span> {value}</div>
                    ))
                  ) : (
                    <p>No personal info extracted</p>
                  )}
                </div>
              </div>
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Skills</h3>
                <ul className="space-y-1 text-sm text-gray-700 dark:text-gray-300">
                  {(parsedSections.skills || []).slice(0, 10).map((line, idx) => (
                    <li key={idx}>• {line}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Experience</h3>
                <ul className="space-y-1 text-sm text-gray-700 dark:text-gray-300">
                  {(parsedSections.experience || []).slice(0, 10).map((line, idx) => (
                    <li key={idx}>• {line}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Education</h3>
                <ul className="space-y-1 text-sm text-gray-700 dark:text-gray-300">
                  {(parsedSections.education || []).slice(0, 10).map((line, idx) => (
                    <li key={idx}>• {line}</li>
                  ))}
                </ul>
              </div>
            </div>
          </Card>
        )}

        {/* Strengths */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <div className="flex items-center gap-2 mb-4">
            <CheckCircle className="h-6 w-6 text-green-600 dark:text-green-400" />
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Strengths</h2>
          </div>
          <ul className="space-y-2">
            {feedback.strengths && feedback.strengths.length > 0 ? (
              feedback.strengths.map((strength, idx) => (
                <li key={idx} className="flex items-start gap-2 text-gray-700 dark:text-gray-300">
                  <span className="text-green-600 dark:text-green-400 font-bold mt-1">•</span>
                  <span>{strength}</span>
                </li>
              ))
            ) : (
              <p className="text-gray-600 dark:text-gray-400">No strengths identified</p>
            )}
          </ul>
        </Card>

        {/* Weaknesses */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <div className="flex items-center gap-2 mb-4">
            <AlertCircle className="h-6 w-6 text-yellow-600 dark:text-yellow-400" />
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Areas for Improvement</h2>
          </div>
          <ul className="space-y-2">
            {feedback.weaknesses && feedback.weaknesses.length > 0 ? (
              feedback.weaknesses.map((weakness, idx) => (
                <li key={idx} className="flex items-start gap-2 text-gray-700 dark:text-gray-300">
                  <span className="text-yellow-600 dark:text-yellow-400 font-bold mt-1">•</span>
                  <span>{weakness}</span>
                </li>
              ))
            ) : (
              <p className="text-gray-600 dark:text-gray-400">No weaknesses identified</p>
            )}
          </ul>
        </Card>

        {/* Suggestions */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <div className="flex items-center gap-2 mb-4">
            <Lightbulb className="h-6 w-6 text-blue-600 dark:text-blue-400" />
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Suggestions</h2>
          </div>
          <ul className="space-y-2">
            {feedback.suggestions && feedback.suggestions.length > 0 ? (
              feedback.suggestions.map((suggestion, idx) => (
                <li key={idx} className="flex items-start gap-2 text-gray-700 dark:text-gray-300">
                  <span className="text-blue-600 dark:text-blue-400 font-bold mt-1">•</span>
                  <span>{suggestion}</span>
                </li>
              ))
            ) : (
              <p className="text-gray-600 dark:text-gray-400">No suggestions available</p>
            )}
          </ul>
        </Card>

        {/* Actionable Recommendations */}
        {actionableTips && (
          <Card className="mb-6 bg-white dark:bg-gray-800">
            <div className="flex items-center gap-2 mb-4">
              <Lightbulb className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Action Plan</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Missing Sections</h3>
                <ul className="space-y-1 text-gray-700 dark:text-gray-300">
                  {(actionableTips.missing_sections || []).map((item, idx) => (
                    <li key={idx}>• {item}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Missing Skills</h3>
                <ul className="space-y-1 text-gray-700 dark:text-gray-300">
                  {(actionableTips.missing_skills || []).map((item, idx) => (
                    <li key={idx}>• {item}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Impact Improvements</h3>
                <ul className="space-y-1 text-gray-700 dark:text-gray-300">
                  {(actionableTips.impact_recommendations || []).map((item, idx) => (
                    <li key={idx}>• {item}</li>
                  ))}
                </ul>
              </div>
            </div>
            {(feedback.formatting_notes || []).length > 0 && (
              <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                <h3 className="font-semibold mb-2 text-gray-900 dark:text-gray-100">Formatting Notes</h3>
                <ul className="space-y-1 text-sm text-gray-700 dark:text-gray-300">
                  {(feedback.formatting_notes || []).map((item, idx) => (
                    <li key={idx}>• {item}</li>
                  ))}
                </ul>
              </div>
            )}
          </Card>
        )}

        {/* Original Resume */}
        <Card className="bg-white dark:bg-gray-800">
          <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-gray-100">Original Resume (Matched keywords highlighted)</h3>
          <div className="bg-gray-50 dark:bg-gray-900 p-4 rounded border border-gray-200 dark:border-gray-700">
            <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap text-sm">
              {highlightedResume.map((chunk, idx) =>
                chunk.highlighted ? (
                  <mark key={idx} className="bg-yellow-200 dark:bg-yellow-700/70 text-gray-900 dark:text-gray-100 px-0.5 rounded">
                    {chunk.text}
                  </mark>
                ) : (
                  <React.Fragment key={idx}>{chunk.text}</React.Fragment>
                )
              )}
            </p>
          </div>
        </Card>
      </div>
    </div>
  )
}
