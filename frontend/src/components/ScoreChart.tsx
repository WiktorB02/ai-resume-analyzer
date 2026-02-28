import React from 'react'
import { Analysis } from '@/types'

interface ScoreChartProps {
  analyses: Analysis[]
  className?: string
}

export const ScoreChart: React.FC<ScoreChartProps> = ({ analyses, className = '' }) => {
  if (analyses.length === 0) {
    return <div className={`text-center text-gray-500 dark:text-gray-400 ${className}`}>No data available</div>
  }

  // Sort by date and get last 10
  const sortedAnalyses = [...analyses]
    .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime())
    .slice(-10)

  const maxScore = 100
  const chartHeight = 200

  return (
    <div className={`${className}`}>
      <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-gray-100">
        Score Trend
      </h3>
      <div className="relative" style={{ height: chartHeight + 40 }}>
        {/* Y-axis labels */}
        <div className="absolute left-0 top-0 bottom-10 flex flex-col justify-between text-xs text-gray-500 dark:text-gray-400">
          <span>100</span>
          <span>75</span>
          <span>50</span>
          <span>25</span>
          <span>0</span>
        </div>

        {/* Chart area */}
        <div className="absolute left-12 right-0 top-0 bottom-10">
          {/* Grid lines */}
          <div className="absolute inset-0 flex flex-col justify-between">
            {[0, 1, 2, 3, 4].map((i) => (
              <div key={i} className="border-t border-gray-200 dark:border-gray-700" />
            ))}
          </div>

          {/* Bars */}
          <div className="absolute inset-0 flex items-end justify-around gap-1">
            {sortedAnalyses.map((analysis) => {
              const heightPercent = (analysis.score / maxScore) * 100
              const color = analysis.score >= 70 ? 'bg-green-500' : analysis.score >= 50 ? 'bg-yellow-500' : 'bg-red-500'
              
              return (
                <div
                  key={analysis.id}
                  className="flex-1 relative group"
                  style={{ maxWidth: '60px' }}
                >
                  <div
                    className={`${color} rounded-t transition-all duration-300 hover:opacity-80 cursor-pointer`}
                    style={{ height: `${heightPercent}%` }}
                    title={`Analysis #${analysis.id}: ${analysis.score}/100`}
                  >
                    <span className="absolute -top-6 left-1/2 transform -translate-x-1/2 text-xs font-semibold opacity-0 group-hover:opacity-100 transition-opacity text-gray-900 dark:text-gray-100">
                      {analysis.score}
                    </span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* X-axis labels */}
        <div className="absolute left-12 right-0 bottom-0 flex justify-around text-xs text-gray-500 dark:text-gray-400">
          {sortedAnalyses.map((analysis, index) => (
            <span key={analysis.id} className="flex-1 text-center" style={{ maxWidth: '60px' }}>
              #{index + 1}
            </span>
          ))}
        </div>
      </div>

      {/* Legend */}
      <div className="mt-4 flex justify-center gap-4 text-xs">
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-green-500 rounded" />
          <span className="text-gray-600 dark:text-gray-400">Excellent (70+)</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-yellow-500 rounded" />
          <span className="text-gray-600 dark:text-gray-400">Good (50-69)</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-red-500 rounded" />
          <span className="text-gray-600 dark:text-gray-400">Needs Work (&lt;50)</span>
        </div>
      </div>
    </div>
  )
}
