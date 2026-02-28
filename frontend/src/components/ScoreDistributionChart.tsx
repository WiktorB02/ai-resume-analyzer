import React from 'react'
import { Analysis } from '@/types'

interface ScoreDistributionChartProps {
  analyses: Analysis[]
  className?: string
}

export const ScoreDistributionChart: React.FC<ScoreDistributionChartProps> = ({ 
  analyses, 
  className = '' 
}) => {
  if (analyses.length === 0) {
    return (
      <div className={`text-center text-gray-500 dark:text-gray-400 ${className}`}>
        No data available
      </div>
    )
  }

  // Calculate distribution
  const excellent = analyses.filter(a => a.score >= 70).length
  const good = analyses.filter(a => a.score >= 50 && a.score < 70).length
  const needsWork = analyses.filter(a => a.score < 50).length
  const total = analyses.length

  const excellentPercent = (excellent / total) * 100
  const goodPercent = (good / total) * 100
  const needsWorkPercent = (needsWork / total) * 100

  // Create donut chart segments
  const radius = 70
  const strokeWidth = 30
  const center = 100
  const circumference = 2 * Math.PI * radius

  const segments = [
    { 
      percent: excellentPercent, 
      color: '#10b981', 
      label: 'Excellent', 
      count: excellent 
    },
    { 
      percent: goodPercent, 
      color: '#eab308', 
      label: 'Good', 
      count: good 
    },
    { 
      percent: needsWorkPercent, 
      color: '#ef4444', 
      label: 'Needs Work', 
      count: needsWork 
    },
  ]

  let currentRotation = -90

  return (
    <div className={`${className}`}>
      <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-gray-100">
        Score Distribution
      </h3>
      
      <div className="flex flex-col md:flex-row items-center justify-around gap-8">
        {/* Donut Chart */}
        <div className="relative">
          <svg width="200" height="200" viewBox="0 0 200 200">
            {segments.map((segment, index) => {
              if (segment.percent === 0) return null
              
              const dashArray = (segment.percent / 100) * circumference
              const dashOffset = circumference - dashArray
              const rotation = currentRotation
              currentRotation += (segment.percent / 100) * 360
              
              return (
                <circle
                  key={index}
                  cx={center}
                  cy={center}
                  r={radius}
                  fill="none"
                  stroke={segment.color}
                  strokeWidth={strokeWidth}
                  strokeDasharray={`${dashArray} ${circumference}`}
                  strokeDashoffset={dashOffset}
                  transform={`rotate(${rotation} ${center} ${center})`}
                  className="transition-all duration-500"
                />
              )
            })}
            {/* Center text */}
            <text
              x={center}
              y={center}
              textAnchor="middle"
              dominantBaseline="middle"
              className="text-2xl font-bold fill-gray-900 dark:fill-gray-100"
            >
              {total}
            </text>
            <text
              x={center}
              y={center + 20}
              textAnchor="middle"
              dominantBaseline="middle"
              className="text-sm fill-gray-600 dark:fill-gray-400"
            >
              Total
            </text>
          </svg>
        </div>

        {/* Legend with stats */}
        <div className="space-y-3">
          {segments.map((segment, index) => (
            <div key={index} className="flex items-center gap-3">
              <div
                className="w-4 h-4 rounded"
                style={{ backgroundColor: segment.color }}
              />
              <div className="flex-1 min-w-[120px]">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                    {segment.label}
                  </span>
                  <span className="text-sm text-gray-600 dark:text-gray-400">
                    {segment.count}
                  </span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 mt-1">
                  <div
                    className="h-2 rounded-full transition-all duration-500"
                    style={{
                      width: `${segment.percent}%`,
                      backgroundColor: segment.color,
                    }}
                  />
                </div>
              </div>
              <span className="text-sm font-semibold text-gray-900 dark:text-gray-100 min-w-[45px] text-right">
                {segment.percent.toFixed(0)}%
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Score ranges */}
      <div className="mt-6 pt-4 border-t border-gray-200 dark:border-gray-700 text-xs text-gray-600 dark:text-gray-400 text-center">
        <span className="font-semibold text-green-600 dark:text-green-400">Excellent:</span> 70-100 | 
        <span className="font-semibold text-yellow-600 dark:text-yellow-400 ml-2">Good:</span> 50-69 | 
        <span className="font-semibold text-red-600 dark:text-red-400 ml-2">Needs Work:</span> 0-49
      </div>
    </div>
  )
}
