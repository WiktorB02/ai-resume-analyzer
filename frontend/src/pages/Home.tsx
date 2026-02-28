import React from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { Button } from '@/components'
import { FileText, CheckCircle, Zap } from 'lucide-react'

export const Home: React.FC = () => {
  const navigate = useNavigate()
  const { user } = useAuth()

  const handleGetStarted = () => {
    if (user) {
      navigate('/upload')
    } else {
      navigate('/register')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-blue-800 dark:from-blue-900 dark:to-blue-950">
      {/* Hero Section */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center text-white">
          <div className="flex justify-center mb-6">
            <FileText className="h-20 w-20" />
          </div>
          <h1 className="text-5xl sm:text-6xl font-bold mb-6">
            AI Resume Analyzer
          </h1>
          <p className="text-xl sm:text-2xl text-blue-100 dark:text-blue-200 mb-8 max-w-2xl mx-auto">
            Get instant, AI-powered feedback on your resume. Improve your chances of landing your dream job.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
            <Button
              variant="primary"
              onClick={handleGetStarted}
              className="px-8 py-3 text-lg"
            >
              Get Started
            </Button>
            {!user && (
              <Button
                variant="outline"
                onClick={() => navigate('/login')}
                className="px-8 py-3 text-lg"
              >
                Sign In
              </Button>
            )}
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="bg-white dark:bg-gray-900 py-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-4xl font-bold text-center mb-12 text-gray-900 dark:text-gray-100">
            Why Use AI Resume Analyzer?
          </h2>

          <div className="grid md:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="text-center">
              <div className="flex justify-center mb-4">
                <Zap className="h-12 w-12 text-yellow-500 dark:text-yellow-400" />
              </div>
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-gray-100">
                Instant Feedback
              </h3>
              <p className="text-gray-600 dark:text-gray-300">
                Get immediate, actionable feedback on your resume within seconds using advanced AI.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="text-center">
              <div className="flex justify-center mb-4">
                <CheckCircle className="h-12 w-12 text-green-500 dark:text-green-400" />
              </div>
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-gray-100">
                Comprehensive Analysis
              </h3>
              <p className="text-gray-600 dark:text-gray-300">
                Receive detailed insights on strengths, areas for improvement, and actionable suggestions.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="text-center">
              <div className="flex justify-center mb-4">
                <FileText className="h-12 w-12 text-blue-500 dark:text-blue-400" />
              </div>
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-gray-100">
                Track Progress
              </h3>
              <p className="text-gray-600 dark:text-gray-300">
                Keep all your analyses and track your resume improvement over time.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="bg-blue-900 dark:bg-blue-950 py-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to Improve Your Resume?
          </h2>
          <p className="text-blue-100 dark:text-blue-200 text-lg mb-8">
            Join thousands of professionals who have improved their resumes with our AI analyzer.
          </p>
          <Button
            variant="primary"
            onClick={handleGetStarted}
            className="px-8 py-3 text-lg"
          >
            Start Your Free Analysis
          </Button>
        </div>
      </div>

      {/* Footer */}
      <div className="bg-gray-900 dark:bg-black text-gray-400 dark:text-gray-500 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p>© 2024 AI Resume Analyzer. All rights reserved.</p>
        </div>
      </div>
    </div>
  )
}
