import React from 'react'
import { Analysis } from '@/types'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

interface ProgressChartProps {
  analyses: Analysis[]
  className?: string
}

export const ProgressChart: React.FC<ProgressChartProps> = ({ analyses, className = '' }) => {
  if (analyses.length === 0) {
    return (
      <div className={`text-center text-gray-500 dark:text-gray-400 ${className}`}>
        No data available
      </div>
    )
  }

  // Sort by date
  const sortedAnalyses = [...analyses].sort(
    (a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
  )

  // Calculate statistics
  const firstScore = sortedAnalyses[0].score
  const lastScore = sortedAnalyses[sortedAnalyses.length - 1].score
  const averageScore = sortedAnalyses.reduce((sum, a) => sum + a.score, 0) / sortedAnalyses.length
  const improvement = lastScore - firstScore
  const improvementPercent = firstScore > 0 ? ((improvement / firstScore) * 100) : 0

  const maxScore = Math.max(...sortedAnalyses.map(a => a.score))
  const minScore = Math.min(...sortedAnalyses.map(a => a.score))

  // Create SVG path for the line chart
  const width = 600
  const height = 200
  const padding = 40

  const chartWidth = width - padding * 2
  const chartHeight = height - padding * 2

  const points = sortedAnalyses.map((analysis, index) => {
    const x = padding + (index / (sortedAnalyses.length - 1)) * chartWidth
    const y = padding + (1 - (analysis.score - minScore) / (maxScore - minScore)) * chartHeight
    return { x, y, score: analysis.score }
  })

  const pathData = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')

  // Create gradient path for area under the line
  const areaPathData = 
    `M ${padding} ${height - padding} ` +
    points.map(p => `L ${p.x} ${p.y}`).join(' ') +
    ` L ${width - padding} ${height - padding} Z`

  const getTrendIcon = () => {
    if (improvement > 5) return <TrendingUp className="h-5 w-5 text-green-500" />
    if (improvement < -5) return <TrendingDown className="h-5 w-5 text-red-500" />
    return <Minus className="h-5 w-5 text-gray-500" />
  }

  const getTrendColor = () => {
    if (improvement > 5) return 'text-green-600 dark:text-green-400'
    if (improvement < -5) return 'text-red-600 dark:text-red-400'
    return 'text-gray-600 dark:text-gray-400'
  }

  return (
    <div className={`${className}`}>
      <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-gray-100">
        Progress Over Time
      </h3>

      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-blue-50 dark:bg-blue-900/20 p-3 rounded-lg border border-blue-200 dark:border-blue-800">
          <div className="text-xs text-blue-600 dark:text-blue-400 font-medium">First Score</div>
          <div className="text-2xl font-bold text-blue-700 dark:text-blue-300">{firstScore}</div>
        </div>
        <div className="bg-green-50 dark:bg-green-900/20 p-3 rounded-lg border border-green-200 dark:border-green-800">
          <div className="text-xs text-green-600 dark:text-green-400 font-medium">Latest Score</div>
          <div className="text-2xl font-bold text-green-700 dark:text-green-300">{lastScore}</div>
        </div>
        <div className="bg-purple-50 dark:bg-purple-900/20 p-3 rounded-lg border border-purple-200 dark:border-purple-800">
          <div className="text-xs text-purple-600 dark:text-purple-400 font-medium">Average</div>
          <div className="text-2xl font-bold text-purple-700 dark:text-purple-300">
            {averageScore.toFixed(1)}
          </div>
        </div>
        <div className="bg-orange-50 dark:bg-orange-900/20 p-3 rounded-lg border border-orange-200 dark:border-orange-800">
          <div className="text-xs text-orange-600 dark:text-orange-400 font-medium">Improvement</div>
          <div className={`text-2xl font-bold flex items-center gap-1 ${getTrendColor()}`}>
            {getTrendIcon()}
            {improvement > 0 ? '+' : ''}{improvement}
          </div>
        </div>
      </div>

      {/* Line Chart */}
      <div className="bg-gray-50 dark:bg-gray-800/50 p-4 rounded-lg">
        <svg 
          width="100%" 
          height={height} 
          viewBox={`0 0 ${width} ${height}`}
          className="overflow-visible"
        >
          <defs>
            <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.3" />
              <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.05" />
            </linearGradient>
          </defs>

          {/* Grid lines */}
          {[0, 25, 50, 75, 100].map((value) => {
            const y = padding + (1 - value / 100) * chartHeight
            return (
              <g key={value}>
                <line
                  x1={padding}
                  y1={y}
                  x2={width - padding}
                  y2={y}
                  stroke="currentColor"
                  className="text-gray-300 dark:text-gray-600"
                  strokeWidth="1"
                  strokeDasharray="4 4"
                />
                <text
                  x={padding - 10}
                  y={y}
                  textAnchor="end"
                  dominantBaseline="middle"
                  className="text-xs fill-gray-600 dark:fill-gray-400"
                >
                  {value}
                </text>
              </g>
            )
          })}

          {/* Area under line */}
          <path
            d={areaPathData}
            fill="url(#areaGradient)"
          />

          {/* Line */}
          <path
            d={pathData}
            fill="none"
            stroke="#3b82f6"
            strokeWidth="3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />

          {/* Points */}
          {points.map((point, index) => (
            <g key={index}>
              <circle
                cx={point.x}
                cy={point.y}
                r="5"
                fill="#3b82f6"
                stroke="white"
                strokeWidth="2"
                className="cursor-pointer hover:r-7 transition-all"
              />
              <title>Analysis #{index + 1}: {point.score}/100</title>
            </g>
          ))}

          {/* X-axis labels */}
          {sortedAnalyses.map((analysis, index) => {
            const point = points[index]
            const date = new Date(analysis.created_at)
            const label = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
            
            return (
              <text
                key={index}
                x={point.x}
                y={height - padding + 20}
                textAnchor="middle"
                className="text-xs fill-gray-600 dark:fill-gray-400"
              >
                {label}
              </text>
            )
          })}
        </svg>
      </div>

      {/* Improvement insight */}
      {sortedAnalyses.length >= 2 && (
        <div className={`mt-4 p-3 rounded-lg border ${
          improvement > 0 
            ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800' 
            : improvement < 0
            ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800'
            : 'bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700'
        }`}>
          <div className="flex items-center gap-2">
            {getTrendIcon()}
            <span className={`text-sm font-medium ${getTrendColor()}`}>
              {improvement > 0 && `Great progress! Your score improved by ${improvement} points (${improvementPercent.toFixed(1)}%).`}
              {improvement < 0 && `Your score decreased by ${Math.abs(improvement)} points. Keep practicing!`}
              {improvement === 0 && `Your score remained stable at ${lastScore} points.`}
            </span>
          </div>
        </div>
      )}
    </div>
  )
}
