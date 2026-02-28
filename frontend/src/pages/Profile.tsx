import React, { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { Card, Button, Input, Alert, Loading } from '@/components'
import { apiClient } from '@/services/api'
import { Subscription } from '@/types'
import { LogOut, User, Mail, Lock, Crown, Check, AlertCircle, Trash2, ShieldCheck } from 'lucide-react'

export const Profile: React.FC = () => {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { user, logout, refreshUser } = useAuth()

  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  // Account update form
  const [email, setEmail] = useState('')
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmNewPassword, setConfirmNewPassword] = useState('')
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
    const [deleteConfirmText, setDeleteConfirmText] = useState('')
    const [isDeleting, setIsDeleting] = useState(false)
  const [isUpdating, setIsUpdating] = useState(false)

  useEffect(() => {
    if (user) {
      setEmail(user.email)
    }
    fetchSubscription()

    // Check for billing success/cancel
    const billingStatus = searchParams.get('billing')
    if (billingStatus === 'success') {
      setSuccess('Premium subscription activated successfully!')
      setTimeout(() => refreshUser(), 1000)
    } else if (billingStatus === 'cancel') {
      setError('Checkout was cancelled')
    }
  }, [user, searchParams])

  const fetchSubscription = async () => {
    setIsLoading(true)
    try {
      const response = await apiClient.getSubscription()
      setSubscription(response.data)
    } catch (err: any) {
      console.error('Failed to fetch subscription:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleUpdateAccount = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')

    // Validate email change
    if (email !== user?.email && !email.includes('@')) {
      setError('Invalid email address')
      return
    }

    // Validate password change
    if (newPassword) {
      if (newPassword.length < 8) {
        setError('New password must be at least 8 characters')
        return
      }
      if (newPassword !== confirmNewPassword) {
        setError('New passwords do not match')
        return
      }
      if (!currentPassword) {
        setError('Current password is required to change password')
        return
      }
      if (!/\d/.test(newPassword) || !/[a-zA-Z]/.test(newPassword)) {
        setError('Password must contain at least one letter and one digit')
        return
      }
    }

    setIsUpdating(true)
    try {
      const updateData: any = {}
      if (email !== user?.email) {
        updateData.email = email
      }
      if (currentPassword) {
        updateData.current_password = currentPassword
      }
      if (newPassword) {
        updateData.new_password = newPassword
      }

      await apiClient.updateUser(updateData)
      await refreshUser()

      setSuccess('Account updated successfully!')
      setCurrentPassword('')
      setNewPassword('')
      setConfirmNewPassword('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update account')
    } finally {
      setIsUpdating(false)
    }
  }

  const handleUpgradeToPremium = async () => {
    try {
      const response = await apiClient.createCheckoutSession()
      window.location.href = response.data.checkout_url
    } catch (err: any) {
      if (err.response?.status === 503) {
        setError('Stripe billing is not configured. Using dev mode instead.')
        // Fallback to dev activation
        try {
          await apiClient.devActivatePremium(true)
          await fetchSubscription()
          await refreshUser()
          setSuccess('Premium activated (development mode)!')
        } catch (devErr) {
          setError('Failed to activate premium')
        }
      } else {
        setError('Failed to create checkout session')
      }
    }
  }

  const handleDeleteAccount = async () => {
    if (deleteConfirmText !== 'DELETE') {
      setError('Please type DELETE to confirm account deletion')
      return
    }

    setIsDeleting(true)
    try {
      await apiClient.deleteAccount()
      logout()
      navigate('/login?deleted=true')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete account')
    } finally {
      setIsDeleting(false)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  if (isLoading) {
    return <Loading />
  }

  const isPremium = user?.is_premium || subscription?.is_premium || false

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8 text-gray-900 dark:text-gray-100">Account Settings</h1>

        {error && <Alert type="error" message={error} className="mb-4" />}
        {success && <Alert type="success" message={success} className="mb-4" />}

        {/* Subscription Status */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100">Subscription</h2>
            {isPremium && (
              <div className="flex items-center gap-2 px-3 py-1 bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-300 rounded-full">
                <Crown className="h-4 w-4" />
                <span className="text-sm font-semibold">Premium</span>
              </div>
            )}
          </div>

          {isPremium ? (
            <div className="space-y-4">
              <div className="bg-gradient-to-r from-yellow-50 to-orange-50 dark:from-yellow-900/20 dark:to-orange-900/20 p-6 rounded-lg border border-yellow-200 dark:border-yellow-800">
                <div className="flex items-start gap-3 mb-4">
                  <Crown className="h-6 w-6 text-yellow-600 dark:text-yellow-400 flex-shrink-0 mt-1" />
                  <div>
                    <h3 className="font-semibold text-lg mb-2 text-gray-900 dark:text-gray-100">Premium Features Active</h3>
                    <ul className="space-y-2 text-sm text-gray-700 dark:text-gray-300">
                      <li className="flex items-center gap-2">
                        <Check className="h-4 w-4 text-green-600" />
                        Unlimited resume analyses
                      </li>
                      <li className="flex items-center gap-2">
                        <Check className="h-4 w-4 text-green-600" />
                        Full analysis history access
                      </li>
                      <li className="flex items-center gap-2">
                        <Check className="h-4 w-4 text-green-600" />
                        Export analyses (JSON & CSV)
                      </li>
                      <li className="flex items-center gap-2">
                        <Check className="h-4 w-4 text-green-600" />
                        Share analyses with secure links
                      </li>
                      <li className="flex items-center gap-2">
                        <Check className="h-4 w-4 text-green-600" />
                        Advanced filtering & sorting
                      </li>
                    </ul>
                  </div>
                </div>
                <p className="text-xs text-gray-600 dark:text-gray-400">
                  Plan: {subscription?.plan || 'Premium'} • Status: {subscription?.status || 'Active'}
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="bg-blue-50 dark:bg-blue-900/20 p-6 rounded-lg border border-blue-200 dark:border-blue-800">
                <h3 className="font-semibold text-lg mb-3 text-gray-900 dark:text-gray-100">Upgrade to Premium</h3>
                <p className="text-gray-700 dark:text-gray-300 mb-4">
                  Unlock all features and get the most out of your resume analysis
                </p>
                <ul className="space-y-2 mb-6 text-sm text-gray-700 dark:text-gray-300">
                  <li className="flex items-center gap-2">
                    <Check className="h-4 w-4 text-blue-600" />
                    Unlimited analyses (free: limited to 5 recent)
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="h-4 w-4 text-blue-600" />
                    Export & share your analyses
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="h-4 w-4 text-blue-600" />
                    Advanced sorting & filtering
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="h-4 w-4 text-blue-600" />
                    Full analysis history
                  </li>
                </ul>
                <Button variant="primary" onClick={handleUpgradeToPremium}>
                  <Crown className="h-4 w-4 mr-2" />
                  Upgrade to Premium
                </Button>
              </div>
              <p className="text-xs text-gray-500 dark:text-gray-400">
                Current plan: Free • Status: Active
              </p>
            </div>
          )}
        </Card>

        {/* Account Information & Update */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <h2 className="text-2xl font-semibold mb-6 text-gray-900 dark:text-gray-100">Account Information</h2>

          <form onSubmit={handleUpdateAccount} className="space-y-6">
            {/* Email */}
            <div>
              <div className="flex items-center gap-2 mb-2">
                <Mail className="h-5 w-5 text-gray-600 dark:text-gray-400" />
                <label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  Email Address
                </label>
              </div>
              <Input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="your@email.com"
                required
              />
            </div>

            {/* Change Password Section */}
            <div className="border-t border-gray-200 dark:border-gray-700 pt-6">
              <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-gray-100">Change Password</h3>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Current Password
                  </label>
                  <Input
                    type="password"
                    value={currentPassword}
                    onChange={(e) => setCurrentPassword(e.target.value)}
                    placeholder="Enter current password"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    New Password
                  </label>
                  <Input
                    type="password"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Enter new password (min 8 characters)"
                  />
                  {newPassword && newPassword.length > 0 && (
                    <p className={`text-xs mt-1 ${
                      newPassword.length >= 8 && /\d/.test(newPassword) && /[a-zA-Z]/.test(newPassword)
                        ? 'text-green-600 dark:text-green-400'
                        : 'text-red-600 dark:text-red-400'
                    }`}>
                      {newPassword.length >= 8 ? '✓' : '✗'} At least 8 characters • 
                      {/[a-zA-Z]/.test(newPassword) ? ' ✓' : ' ✗'} Contains letter • 
                      {/\d/.test(newPassword) ? ' ✓' : ' ✗'} Contains digit
                    </p>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Confirm New Password
                  </label>
                  <Input
                    type="password"
                    value={confirmNewPassword}
                    onChange={(e) => setConfirmNewPassword(e.target.value)}
                    placeholder="Confirm new password"
                  />
                  {confirmNewPassword && (
                    <p className={`text-xs mt-1 ${
                      newPassword === confirmNewPassword
                        ? 'text-green-600 dark:text-green-400'
                        : 'text-red-600 dark:text-red-400'
                    }`}>
                      {newPassword === confirmNewPassword ? '✓ Passwords match' : '✗ Passwords do not match'}
                    </p>
                  )}
                </div>
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                type="submit"
                variant="primary"
                disabled={isUpdating}
              >
                {isUpdating ? 'Updating...' : 'Update Account'}
              </Button>
              <Button
                type="button"
                variant="secondary"
                onClick={() => navigate('/dashboard')}
              >
                Cancel
              </Button>
            </div>
          </form>
        </Card>

        {/* Account Details */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <h2 className="text-2xl font-semibold mb-6 text-gray-900 dark:text-gray-100">Account Details</h2>

          <div className="space-y-4 text-sm">
            <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
              <span className="text-gray-600 dark:text-gray-400">Account ID</span>
              <span className="font-medium text-gray-900 dark:text-gray-100">{user?.id}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
              <span className="text-gray-600 dark:text-gray-400">Email</span>
              <span className="font-medium text-gray-900 dark:text-gray-100">{user?.email}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
              <span className="text-gray-600 dark:text-gray-400">Member Since</span>
              <span className="font-medium text-gray-900 dark:text-gray-100">
                {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'Unknown'}
              </span>
            </div>
            <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
              <span className="text-gray-600 dark:text-gray-400">Subscription</span>
              <span className="font-medium text-gray-900 dark:text-gray-100">{isPremium ? 'Premium' : 'Free'}</span>
            </div>
            {user?.oauth_provider && (
              <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
                <span className="text-gray-600 dark:text-gray-400">Login Method</span>
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-blue-600 dark:text-blue-400" />
                  <span className="font-medium text-gray-900 dark:text-gray-100 capitalize">{user.oauth_provider}</span>
                </div>
              </div>
            )}
            {user?.email_verified && (
              <div className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-700">
                <span className="text-gray-600 dark:text-gray-400">Email Verified</span>
                <span className="flex items-center gap-1 font-medium text-green-600 dark:text-green-400">
                  <Check className="h-4 w-4" />
                  Verified
                </span>
              </div>
            )}
          </div>
        </Card>

        {/* Privacy & Security */}
        <Card className="mb-6 bg-white dark:bg-gray-800">
          <h2 className="text-2xl font-semibold mb-6 text-gray-900 dark:text-gray-100">Privacy & Security</h2>

          <div className="space-y-4">
            <div className="pb-4 border-b border-gray-200 dark:border-gray-700">
              <div className="flex items-start gap-3">
                <AlertCircle className="h-5 w-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
                <div>
                  <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-1">Data Encryption</h3>
                  <p className="text-gray-600 dark:text-gray-300 text-sm">
                    All your data is encrypted in transit and at rest. Your resume content is securely stored with industry-standard encryption.
                  </p>
                </div>
              </div>
            </div>

            <div className="pb-4 border-b border-gray-200 dark:border-gray-700">
              <div className="flex items-start gap-3">
                <Lock className="h-5 w-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
                <div>
                  <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-1">Data Privacy</h3>
                  <p className="text-gray-600 dark:text-gray-300 text-sm">
                    Your resume data is private and only accessible to you. We never share your information with third parties.
                  </p>
                </div>
              </div>
            </div>

            <div>
              <div className="flex items-start gap-3">
                <User className="h-5 w-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
                <div>
                  <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-1">Account Control</h3>
                  <p className="text-gray-600 dark:text-gray-300 text-sm">
                    You have full control over your data. Delete your analyses anytime from the dashboard.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </Card>

        {/* Danger Zone */}
        <Card className="border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/10">
          <h2 className="text-2xl font-semibold mb-6 text-red-900 dark:text-red-300">Danger Zone</h2>

          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-red-900 dark:text-red-300 mb-2">Logout</h3>
              <p className="text-red-700 dark:text-red-400 text-sm mb-3">
                End your current session and return to the login page.
              </p>
              <Button
                variant="danger"
                onClick={handleLogout}
                className="w-full sm:w-auto"
              >
                <LogOut className="h-4 w-4 mr-2" />
                Logout
              </Button>
            </div>

            <div className="pt-4 border-t border-red-300 dark:border-red-700">
              <h3 className="font-semibold text-red-900 dark:text-red-300 mb-2">Delete Account</h3>
              <p className="text-red-700 dark:text-red-400 text-sm mb-3">
                Permanently delete your account and all associated data. This action cannot be undone.
              </p>

              {!showDeleteConfirm ? (
                <Button
                  variant="danger"
                  onClick={() => setShowDeleteConfirm(true)}
                  className="w-full sm:w-auto"
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete Account
                </Button>
              ) : (
                <div className="space-y-3">
                  <div className="bg-red-100 dark:bg-red-900/30 border border-red-300 dark:border-red-700 rounded-lg p-4">
                    <p className="text-sm text-red-900 dark:text-red-300 font-semibold mb-2">⚠️ This will permanently delete:</p>
                    <ul className="text-xs text-red-800 dark:text-red-400 space-y-1 list-disc list-inside">
                      <li>Your account and profile</li>
                      <li>All resume analyses</li>
                      <li>Subscription data</li>
                      <li>Stored CV files</li>
                      <li>All settings and preferences</li>
                    </ul>
                  </div>

                  <p className="text-sm text-red-700 dark:text-red-400">Type <strong>DELETE</strong> to confirm:</p>
                  <Input
                    type="text"
                    value={deleteConfirmText}
                    onChange={(e) => setDeleteConfirmText(e.target.value)}
                    placeholder="Type DELETE to confirm"
                    className="max-w-xs"
                  />

                  <div className="flex gap-2">
                    <Button
                      variant="danger"
                      onClick={handleDeleteAccount}
                      disabled={isDeleting || deleteConfirmText !== 'DELETE'}
                      className="w-full sm:w-auto"
                    >
                      {isDeleting ? 'Deleting...' : 'Confirm Delete Account'}
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={() => {
                        setShowDeleteConfirm(false)
                        setDeleteConfirmText('')
                      }}
                      disabled={isDeleting}
                    >
                      Cancel
                    </Button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}
