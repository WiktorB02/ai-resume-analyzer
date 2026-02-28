export interface User {
  id: number
  email: string
  created_at: string
  is_premium?: boolean
  subscription_plan?: string
  full_name?: string
  avatar_url?: string
  oauth_provider?: string
  email_verified?: boolean
  is_active?: boolean
}

export interface Analysis {
  id: number
  user_id: number
  resume_text?: string
  resume_preview?: string
  score: number
  feedback: Feedback
  created_at: string
}

export interface Feedback {
  strengths: string[]
  weaknesses: string[]
  suggestions: string[]
  score_breakdown?: {
    relevance: number
    completeness: number
    readability: number
    overall: number
  }
  parsed_sections?: {
    personal_info: Record<string, string>
    education: string[]
    experience: string[]
    skills: string[]
  }
  keyword_match?: {
    matched: string[]
    missing: string[]
    suggested: string[]
  }
  actionable_tips?: {
    missing_sections: string[]
    missing_skills: string[]
    impact_recommendations: string[]
  }
  formatting_notes?: string[]
}

export interface AuthResponse {
  access_token: string
  token_type: string
}

export interface Subscription {
  plan: string
  status: string
  is_premium: boolean
  current_period_end: string | null
}

export interface UserStats {
  total_analyses: number
  average_score: number | null
  total_characters_analyzed: number
  first_analysis_date: string | null
  latest_analysis_date: string | null
  analyses_this_month: number
  score_distribution: {
    needs_work: number
    average: number
    good: number
    excellent: number
  }
}

export interface AuthContextType {
  user: User | null
  token: string | null
  isLoading: boolean
  login: (email: string, password: string, rememberMe?: boolean) => Promise<void>
  register: (email: string, password: string, fullName?: string) => Promise<void>
  refreshUser: () => Promise<void>
  logout: () => void
  setAuthToken: (token: string, rememberMe?: boolean) => Promise<void>
}
