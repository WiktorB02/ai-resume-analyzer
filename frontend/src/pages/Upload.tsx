import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Button, Alert, Loading, FileUpload } from '@/components'
import { apiClient } from '@/services/api'
import { FileText, Type } from 'lucide-react'

type UploadMode = 'file' | 'text'

export const Upload: React.FC = () => {
  const [mode, setMode] = useState<UploadMode>('file')
  const [resumeText, setResumeText] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [loadingStage, setLoadingStage] = useState('Parsing your resume...')
  const navigate = useNavigate()

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
    setError('')
    setSuccess('')
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')

    if (mode === 'text') {
      if (resumeText.trim().length < 50) {
        setError('Resume text must be at least 50 characters long')
        return
      }

      if (resumeText.trim().length > 50000) {
        setError('Resume text must not exceed 50,000 characters')
        return
      }
    } else {
      if (!selectedFile) {
        setError('Please select a file to upload')
        return
      }
    }

    setIsLoading(true)
    setLoadingStage('Parsing your resume...')

    const stageTimer = window.setTimeout(() => {
      setLoadingStage('Analyzing relevance and skills...')
    }, 1200)

    const finalStageTimer = window.setTimeout(() => {
      setLoadingStage('Generating actionable recommendations...')
    }, 2600)

    try {
      if (mode === 'text') {
        await apiClient.analyzeResume(resumeText, jobDescription)
      } else {
        await apiClient.analyzeResumeFile(selectedFile!, jobDescription)
      }
      setSuccess('Resume analyzed successfully!')
      setTimeout(() => {
        navigate('/dashboard')
      }, 1500)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Analysis failed')
    } finally {
      window.clearTimeout(stageTimer)
      window.clearTimeout(finalStageTimer)
      setIsLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-100 dark:bg-gray-900 flex items-center justify-center">
        <Card className="text-center bg-white dark:bg-gray-800">
          <Loading />
          <p className="text-gray-600 dark:text-gray-300 mt-4">
            {loadingStage}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
            This may take a few moments
          </p>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <Card className="bg-white dark:bg-gray-800">
          <h1 className="text-3xl font-bold mb-6 text-gray-900 dark:text-gray-100">
            Analyze Resume
          </h1>

          {error && <Alert type="error" message={error} className="mb-4" />}
          {success && <Alert type="success" message={success} className="mb-4" />}

          {/* Mode Tabs */}
          <div className="flex gap-2 mb-6 border-b border-gray-200 dark:border-gray-700">
            <button
              onClick={() => setMode('file')}
              className={`flex items-center gap-2 px-4 py-2 font-medium transition-colors border-b-2 ${
                mode === 'file'
                  ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                  : 'border-transparent text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
              }`}
            >
              <FileText className="h-5 w-5" />
              Upload File
            </button>
            <button
              onClick={() => setMode('text')}
              className={`flex items-center gap-2 px-4 py-2 font-medium transition-colors border-b-2 ${
                mode === 'text'
                  ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                  : 'border-transparent text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
              }`}
            >
              <Type className="h-5 w-5" />
              Paste Text
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'file' ? (
              <FileUpload
                onFileSelect={handleFileSelect}
                accept=".pdf,.docx,.txt"
                maxSize={10}
                previewText="Drag & drop your resume file or click to browse"
              />
            ) : (
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Resume Text
                </label>
                <textarea
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  placeholder="Paste your resume text here..."
                  rows={12}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-gray-100"
                  required
                />
                <p className={`text-sm mt-2 ${
                  resumeText.length > 50000 
                    ? 'text-red-600 dark:text-red-400 font-semibold' 
                    : resumeText.length < 50 
                      ? 'text-gray-500 dark:text-gray-400' 
                      : 'text-green-600 dark:text-green-400'
                }`}>
                  {resumeText.length} / 50,000 characters
                  {resumeText.length > 50000 && ' (Too long!)'}
                  {resumeText.length < 50 && ' (Minimum 50)'}
                </p>
              </div>
            )}

            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Job Description (Optional, recommended)
              </label>
              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the target job description to get relevance scoring and missing keyword insights..."
                rows={5}
                className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-gray-100"
              />
              <p className="text-xs mt-2 text-gray-500 dark:text-gray-400">
                Adding job description improves keyword matching and role-specific recommendations.
              </p>
            </div>

            <Button
              type="submit"
              variant="primary"
              size="lg"
              className="w-full"
              disabled={
                (mode === 'text' && (resumeText.trim().length < 50 || resumeText.trim().length > 50000)) ||
                (mode === 'file' && !selectedFile)
              }
            >
              Analyze Resume
            </Button>
          </form>

          <div className="mt-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200 dark:border-blue-800">
            <h3 className="font-semibold text-blue-900 dark:text-blue-100 mb-2">
              Tips for best results:
            </h3>
            <ul className="text-sm text-blue-800 dark:text-blue-200 space-y-1">
              <li>• Upload PDF, DOCX, or TXT files (max 10MB)</li>
              <li>• Include complete work experience and education</li>
              <li>• Add relevant skills and achievements</li>
              <li>• Ensure text is readable and well-formatted</li>
              <li>• Text input: 50-50,000 characters</li>
            </ul>
          </div>
        </Card>
      </div>
    </div>
  )
}
