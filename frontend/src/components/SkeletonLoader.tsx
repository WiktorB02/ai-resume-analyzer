/**
 * SkeletonLoader Component
 * Displays a loading skeleton for content placeholders
 */

export const CardSkeleton = () => (
  <div className="bg-gray-100 rounded-lg p-4 animate-pulse">
    <div className="h-4 bg-gray-300 rounded w-3/4 mb-2"></div>
    <div className="h-4 bg-gray-300 rounded w-1/2 mb-3"></div>
    <div className="h-10 bg-gray-300 rounded"></div>
  </div>
)

export const SkeletonLine = ({ width = 'w-full', height = 'h-4' } = {}) => (
  <div className={`bg-gray-300 rounded animate-pulse ${width} ${height}`}></div>
)

export const StatCardSkeleton = () => (
  <div className="bg-white rounded-lg shadow p-6 animate-pulse">
    <div className="h-4 bg-gray-300 rounded w-1/2 mb-3"></div>
    <div className="h-8 bg-gray-300 rounded w-2/3"></div>
  </div>
)

export const AnalysisCardSkeleton = () => (
  <div className="bg-white rounded-lg shadow p-4 animate-pulse">
    <div className="flex items-center justify-between mb-3">
      <div className="h-6 bg-gray-300 rounded w-20"></div>
      <div className="h-6 bg-gray-300 rounded w-16"></div>
    </div>
    <div className="h-4 bg-gray-300 rounded w-full mb-2"></div>
    <div className="h-4 bg-gray-300 rounded w-3/4"></div>
  </div>
)

export const TableSkeleton = ({ rows = 5 } = {}) => (
  <div className="space-y-3">
    {Array(rows).fill(0).map((_, i) => (
      <div key={i} className="flex gap-4 p-3 bg-gray-50 rounded animate-pulse">
        <div className="h-4 bg-gray-300 rounded w-20"></div>
        <div className="h-4 bg-gray-300 rounded w-1/3"></div>
        <div className="h-4 bg-gray-300 rounded w-1/4"></div>
        <div className="h-4 bg-gray-300 rounded w-1/6"></div>
      </div>
    ))}
  </div>
)
