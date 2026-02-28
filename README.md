# AI Resume Analyzer

Version: **v0.1.0**

✨ **Professional full-stack AI Resume Analyzer** with innovative features including drag-and-drop file upload, dark mode, score visualizations, export capabilities, and premium billing integration.

## 🚀 Key Features

### Authentication & Security
- **Email/Password Authentication**: Traditional login with bcrypt password hashing
- **OAuth Integration**: Support for 6 OAuth providers (Google, Facebook, Apple, LinkedIn, GitHub, Discord)
- **JWT Tokens**: Secure authentication with configurable expiry and remember-me sessions
- **Login Brute-Force Protection**: Temporary lockout after repeated failed login attempts
- **Upload Rate Limiting**: Daily upload limits with premium bypass (10 uploads/day for free users)
- **File Encryption**: CV files encrypted at rest with per-user encryption keys
- **Account Management**: Delete account with cascading data cleanup

### Analysis & Upload
- **File Upload Support**: PDF, DOCX, and TXT formats
- **Drag-and-Drop Interface**: Modern, intuitive file upload experience
- **Text Paste Option**: Direct resume text input with character counter
- **AI-Powered Analysis**: GPT-4 integration for comprehensive resume evaluation
- **Job Description Matching**: Optional JD input for relevance scoring and keyword gap analysis
- **Structured CV Parsing**: Extracted sections for personal info, education, experience, and skills
- **Multi-Factor Scoring**: Relevance, completeness, readability, and overall weighted score
- **Keyword Insights**: Matched, missing, and suggested keywords for ATS optimization
- **Real-time Validation**: Instant feedback on file size and format

### Dashboard & Visualization
- **Score Trend Chart**: Bar chart showing score progression across analyses
- **Score Distribution Chart**: Donut chart with percentage breakdown (Excellent/Good/Needs Work)
- **Progress Over Time**: Line chart with trend analysis and improvement metrics
- **Statistics Cards**: Total analyses, average score, monthly activity, total characters
- **Advanced Filtering**: Sort by date/score, filter by score range
- **Pagination**: Efficient browsing of analysis history
- **Interactive Charts**: Hover effects, tooltips, and color-coded data visualization
- **Search & Filter**: Find specific analyses quickly

### User Experience
- **Dark Mode**: Full dark/light theme support with toggle
- **Responsive Design**: Optimized for mobile, tablet, and desktop
- **Loading States**: Skeleton loaders and progress indicators
- **Error Handling**: User-friendly error messages
- **Notifications**: Toast notifications for actions and feedback

### Premium Features
- **Export Analysis**: Download results as JSON or CSV
- **Share Links**: Generate secure, expiring share links
- **Full History**: Access complete analysis history
- **Priority Support**: Enhanced features for premium users

## Repository Structure

```text
ai-resume-analyzer/
├─ backend/
│  ├─ app/
│  │  ├─ core/          # Config, security, authentication
│  │  ├─ models/        # Database models
│  │  ├─ schemas/       # Pydantic schemas
│  │  ├─ routers/       # API endpoints
│  │  ├─ services/      # Business logic (AI service)
│  │  └─ utils/         # File processing utilities
│  ├─ main.py           # Application entry point
│  ├─ requirements.txt  # Python dependencies
│  └─ .env.example      # Environment template
├─ frontend/
│  ├─ src/
│  │  ├─ components/    # Reusable UI components
│  │  ├─ pages/         # Page components
│  │  ├─ hooks/         # Custom React hooks
│  │  ├─ services/      # API client
│  │  ├─ store/         # State management (Zustand)
│  │  └─ utils/         # Helper functions
│  ├─ App.tsx
│  ├─ main.tsx
│  └─ package.json
├─ .gitignore
└─ README.md
```

---

## 1) Clone Repository

```bash
git clone <YOUR_REPO_URL>
cd ai-resume-analyzer
```

---

## 2) Backend Setup (FastAPI)

### 2.1 Create Virtual Environment

```bash
cd backend
python -m venv .venv
```

**Activate:**

Windows (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

### 2.2 Install Dependencies

```bash
pip install -r requirements.txt
```

**Key Backend Dependencies:**
- `fastapi` - Modern web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM
- `openai` - AI integration
- `PyPDF2` - PDF text extraction
- `python-docx` - DOCX parsing
- `python-jose` - JWT tokens
- `passlib` - Password hashing
- `authlib` - OAuth client library
- `httpx` - Async HTTP client
- `cryptography` - File encryption

### 2.3 Configure Environment

Copy `.env.example` to `.env` in `backend/`:

```bash
cp .env.example .env
```

**Required Environment Variables:**

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_resume_analyzer

# Security
SECRET_KEY=your-secret-key-min-32-characters-long
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4

# CORS
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:5173
FRONTEND_URL=http://localhost:3000

# Stripe (Optional - for premium features)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRICE_ID_PREMIUM=price_...

# OAuth Providers (Optional - for social login)
# Google OAuth (https://console.cloud.google.com/apis/credentials)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=

# Facebook OAuth (https://developers.facebook.com/apps)
FACEBOOK_CLIENT_ID=
FACEBOOK_CLIENT_SECRET=

# Apple OAuth (https://developer.apple.com/account/resources/identifiers/list/serviceId)
APPLE_CLIENT_ID=
APPLE_CLIENT_SECRET=

# LinkedIn OAuth (https://www.linkedin.com/developers/apps)
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=

# GitHub OAuth (https://github.com/settings/developers)
GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=

# Discord OAuth (https://discord.com/developers/applications)
DISCORD_CLIENT_ID=
DISCORD_CLIENT_SECRET=

# Backend URL for OAuth callbacks
BACKEND_URL=http://localhost:8000
```

### 2.4 OAuth Setup (Optional)

Enable social login with Google, GitHub, Facebook, LinkedIn, Discord, or Apple.

**Quick Google OAuth Setup:**

1. Get credentials from [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Add to `backend/.env`:
   ```env
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret
   ```
3. Set redirect URI in Google Console: `http://localhost:8000/api/auth/oauth/google/callback`
4. Restart backend server

**📖 Complete OAuth Setup Guide**: See [OAUTH_SETUP.md](OAUTH_SETUP.md) for detailed instructions for all 6 providers including Google, GitHub, Facebook, LinkedIn, Discord, and Apple.

The app automatically detects configured OAuth providers and displays login buttons on the login/register pages.

4. Generate Client Secret (requires private key)

> **Note:** OAuth providers are optional. The app works with email/password authentication without OAuth configuration.

### 2.5 PostgreSQL Setup

**Create Database:**

```sql
CREATE DATABASE ai_resume_analyzer;
```

**Update `DATABASE_URL` in `.env`:**

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_resume_analyzer
```

> **Note:** SQLite works for development, but PostgreSQL is recommended for production.

### 2.6 Run Backend

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Backend URLs:**
- API Base: `http://127.0.0.1:8000`
- Interactive Docs: `http://127.0.0.1:8000/api/docs`
- ReDoc: `http://127.0.0.1:8000/api/redoc`
- Health Check: `http://127.0.0.1:8000/health`

---

## 3) Frontend Setup (React + TypeScript + Tailwind)

### 3.1 Installation

Open a new terminal:

```bash
cd frontend
npm install
```

**Key Frontend Dependencies:**
- `react` & `react-dom` - UI library
- `react-router-dom` - Routing
- `axios` - HTTP client
- `lucide-react` - Icon library
- `zustand` - State management
- `tailwindcss` - Styling
- `vite` - Build tool

### 3.2 Environment Configuration

Create `.env.development` in `frontend/`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 3.3 Run Frontend

```bash
npm run dev
```

**Frontend URL:** `http://localhost:3000` or `http://localhost:5173`

---

## 4) Using the Application

### New User Flow

1. **Register**: Create account at `/register`
2. **Login**: Sign in at `/login`
3. **Upload Resume**:
   - **File Upload**: Drag & drop PDF/DOCX/TXT (max 10MB)
   - **Text Paste**: Copy/paste resume text (50-50,000 chars)
   - **Optional JD**: Add target job description for relevance + missing keyword insights
4. **View Analysis**: Review score, strengths, weaknesses, suggestions
5. **Deep Insights**: Review score breakdown charts, parsed sections, and actionable tips
6. **Dashboard**: Track progress with charts and statistics

### Features Tour

#### File Upload (Enhanced)
- Drag-and-drop interface
- Real-time file validation
- Support for PDF, DOCX, TXT
- Visual file preview
- Size and format checking
- Encrypted CV file storage at rest (per-user key derivation)

#### AI Analysis (Enhanced)
- Section extraction: personal info, education, experience, skills
- Relevance scoring against job description
- Completeness and readability scoring
- Keyword matching: matched / missing / suggested
- Actionable recommendations with missing skills/sections
- Highlighted matched keywords in result view

#### Dashboard
- **Score Trend Chart**: Visualize improvement over time
- **Statistics Cards**: Quick overview of activity
- **Advanced Filters**: Sort by date/score, filter by range
- **Analysis List**: Complete history with pagination

#### Dark Mode
- Toggle in navbar (sun/moon icon)
- Persists across sessions
- Full app dark mode support
- Optimized for readability

#### Premium Features
- Export analysis (JSON/CSV)
- Generate share links (72hr expiry)
- Full analysis history
- Advanced statistics

---

## 5) API Endpoints

### Authentication
- `POST /api/auth/register` - Create account (`email`, `password`, optional `full_name`)
- `POST /api/auth/login` - Get access token (`email`, `password`, optional `remember_me`)
- `POST /api/auth/login/form` - OAuth2 password flow for Swagger/docs
- `GET /api/auth/me` - Current user info
- `PUT /api/auth/me` - Update account settings
- `DELETE /api/auth/me` - Delete account
- `GET /api/auth/stats` - User statistics
- `GET /api/auth/oauth/providers` - List configured OAuth providers
- `GET /api/auth/oauth/{provider}` - Initiate OAuth login
- `GET /api/auth/oauth/{provider}/callback` - OAuth callback handler

### Analysis
- `POST /api/resume/analyze` - Analyze text (supports optional `job_description`)
- `POST /api/resume/analyze-file` - Analyze file upload (supports optional `job_description` form field)
- `GET /api/resume/analyses` - List analyses (paginated)
- `GET /api/resume/analyses/{id}` - Get specific analysis
- `DELETE /api/resume/analyses/{id}` - Delete analysis
- `GET /api/resume/analyses/{id}/export` - Export (Premium)
- `POST /api/resume/analyses/{id}/share` - Create share link (Premium)
- `GET /api/resume/shared/{token}` - Access shared analysis

### Billing (Premium)
- `GET /api/billing/subscription` - Subscription status
- `POST /api/billing/checkout-session` - Start checkout
- `POST /api/billing/webhook` - Stripe webhook

---

## 6) NEW Features & Improvements

### ✅ Login & Registration Audit (Latest)
- Backend registration validation for normalized email, password policy, and optional full name
- Backend login hardening with inactive-account checks and brute-force lockout
- Remember-me support with longer JWT expiry and frontend persistent session option
- OAuth-only account guardrails with clear error messaging on password login attempts
- Frontend form UX improvements: strength indicator, inline validation, disabled submit until valid, loading states
- Dark-mode-safe form controls and helper/error text styling

### Manual Auth Test Checklist
1. Register with valid data (expect success and redirect hint to login)
2. Register with duplicate email (expect `Email already registered`)
3. Register with weak password (expect validation errors)
4. Login with valid credentials (expect token + dashboard redirect)
5. Login with invalid credentials repeatedly (expect temporary lockout after max attempts)
6. Login with remember-me enabled (session persists across tab restart)
7. Login with OAuth-only account using password (expect clear provider-specific error)
8. Logout and verify protected routes redirect to login
9. Delete account and confirm login no longer works

### ✅ Backend Enhancements
- **File Upload Support**: PDF, DOCX, TXT parsing
- **Export Endpoints**: JSON and CSV export
- **Share Links**: Secure JWT-based sharing
- **Better Error Handling**: Detailed error responses
- **File Validation**: Size and format checks

### ✅ Frontend Innovations
- **Drag-and-Drop Upload**: Modern file upload UX
- **Dark Mode**: Complete theme system
- **Score Visualizations**: Interactive charts
- **Enhanced Dashboard**: Charts, filters, statistics
- **Export/Share UI**: Premium feature integration
- **Responsive Design**: Mobile-first approach
- **Loading States**: Skeleton loaders
- **Better Notifications**: Toast system

### ✅ User Experience
- **Intuitive Navigation**: Clear user flows
- **Visual Feedback**: Loading, success, error states
- **Accessibility**: Semantic HTML, ARIA labels
- **Performance**: Optimized renders, lazy loading
- **Error Handling**: User-friendly error messages

---

## 7) Development Commands

### Backend

```bash
# Run with auto-reload
uvicorn main:app --reload

# Check Python syntax
python -m compileall app

# Run tests (if available)
pytest

# Create migration (if using Alembic)
alembic revision --autogenerate -m "description"
```

### Frontend

```bash
# Development server
npm run dev

# Production build
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

---

## 8) Deployment

### Backend (Example: Railway/Render/Fly.io)

1. Set environment variables
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations (if any)
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Frontend (Example: Vercel/Netlify)

1. Build: `npm run build`
2. Deploy `dist/` folder
3. Set `VITE_API_BASE_URL` to production API

---

## 9) Premium/Stripe Configuration (Optional)

For premium billing features:

```env
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRICE_ID_PREMIUM=price_...
```

**Stripe Endpoints:**
- Checkout: `/api/billing/checkout-session`
- Webhook: `/api/billing/webhook`
- Subscription Status: `/api/billing/subscription`

*For local testing without Stripe, premium features can be manually activated in the database.*

---

## 10) Security Best Practices

✅ **Implemented:**
- JWT authentication
- Password hashing (bcrypt)
- CORS configuration
- Environment variable secrets
- SQL injection protection (SQLAlchemy ORM)
- File upload validation
- Rate limiting ready

🔒 **Before Production:**
- Enable HTTPS
- Configure rate limiting
- Set secure SECRET_KEY
- Review CORS origins
- Enable Stripe webhook signatures
- Configure CSP headers

---

## 11) Troubleshooting

### Backend Issues

**Database Connection Error:**
```bash
# Check PostgreSQL is running
pg_isready

# Verify DATABASE_URL in .env
```

**OpenAI API Error:**
```bash
# Verify API key
echo $OPENAI_API_KEY

# Check account has credits
```

**File Upload Errors:**
```bash
# Install missing dependencies
pip install PyPDF2 python-docx aiofiles
```

### Frontend Issues

**Zustand Not Found:**
```bash
npm install zustand
```

**Build Errors:**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**CORS Errors:**
- Check `BACKEND_CORS_ORIGINS` in backend `.env`
- Verify `VITE_API_BASE_URL` in frontend

---

## 12) Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

---

## 13) License

[Choose: MIT / Apache-2.0 / GPL-3.0]

---

## 14) Technology Stack

### Backend
- **Framework**: FastAPI 0.109+
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Authentication**: JWT (python-jose)
- **AI**: OpenAI GPT-4
- **File Processing**: PyPDF2, python-docx
- **Payment**: Stripe

### Frontend
- **Framework**: React 18+
- **Language**: TypeScript
- **Styling**: Tailwind CSS 3+
- **State Management**: Zustand
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Build Tool**: Vite 5+

---

## 15) Authentication & User Flows

### Registration Flow

**Endpoint**: `POST /api/auth/register`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "full_name": "John Doe"  // Optional
}
```

**Password Requirements:**
- Minimum 8 characters
- Maximum 72 bytes (bcrypt limit)
- Must contain at least one digit (0-9)
- Must contain at least one letter (a-z, A-Z)

**Validation & Security:**
- Email normalization (lowercase, trimmed)
- Duplicate email detection
- Password hashed with bcrypt (10 rounds)
- Account created with `is_active=True` and `email_verified=False`

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2026-02-28T18:13:47.687823",
  "is_premium": false,
  "subscription_plan": "free",
  "is_active": true,
  "email_verified": false,
  "avatar_url": null,
  "oauth_provider": null
}
```

### Login Flow

**Endpoint**: `POST /api/auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "remember_me": false  // Optional, default false
}
```

**Request/Response Headers:**
- **Authorization**: `Bearer <access_token>` (for protected endpoints)
- **Content-Type**: `application/json`

**Token Expiry:**
- Default: 30 minutes
- With `remember_me=true`: 7 days
- Configurable via `REMEMBER_ME_EXPIRE_DAYS` and `ACCESS_TOKEN_EXPIRE_MINUTES` in `.env`

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Security Features

1. **Brute-Force Attack Protection**
   - Max 5 failed login attempts per email/IP combination
   - 10-minute lockout period after threshold reached
   - Attempt counter resets on successful login
   - Configurable via `LOGIN_MAX_ATTEMPTS` and `LOGIN_LOCKOUT_MINUTES`

2. **Account Status Check**
   - Inactive accounts (is_active=False) are rejected with 403 Forbidden
   - OAuth-only accounts cannot use password login
   - Clear error messages for security

3. **Email Normalization**
   - All emails converted to lowercase and trimmed
   - Duplicate email detection on registration and login

4. **Session Management**
   - Front-end uses dual storage strategy:
     - **sessionStorage**: Temporary sessions (30 min)
     - **localStorage**: Remember-me sessions (7 days)
   - Tokens automatically cleared on logout

5. **CORS Protection**
   - Restricted to configured origins (default: localhost:3000, localhost:8080)
   - Credentials allowed

### OAuth Provider Integration

**Supported Providers**: Google, Facebook, Apple, LinkedIn, GitHub, Discord

**OAuth Endpoints:**
```
GET /api/auth/oauth/{provider}/authorize - Redirect to OAuth provider
GET /api/auth/oauth/{provider}/callback  - Handle OAuth callback
```

**OAuth-Only Accounts:**
- Can be created via OAuth login
- Have `oauth_provider` field set (e.g., "google")
- Have `oauth_id` for provider-specific user ID
- Cannot use password-based login (returns 401 with provider info)
- Can use password reset to enable password login (future feature)

### Test Results

#### Successful Flows ✓
- [x] User registration with valid email and password
- [x] User login with correct credentials
- [x] JWT token generation and validation
- [x] Token expiry and refresh (remember-me flag working)
- [x] Account deactivation and reactivation

#### Error Handling ✓
- [x] Invalid email format rejection (422)
- [x] Weak password rejection (422)
- [x] Duplicate email registration rejection (400)
- [x] Incorrect password login rejection (401)
- [x] Non-existent user login rejection (401)
- [x] Rate limiting after 5 failed attempts (429)
- [x] OAuth-only account password login rejection (401)
- [x] Inactive account access rejection (403)

#### Security Features ✓
- [x] Bcrypt password hashing verified
- [x] Rate limiting triggered correctly
- [x] Brute-force lockout enforced
- [x] Email case normalization working
- [x] JWT token structure valid (HS256, exp claim)
- [x] Remember-me session extension (7 days vs 30 min)

#### Frontend Integration ✓
- [x] Registration form with password strength indicator
- [x] Full-name field (optional) support
- [x] Password confirmation validation
- [x] Form disabled until valid
- [x] Loading states during API calls
- [x] Error messages displayed correctly
- [x] Success redirects to login page
- [x] Dark mode support on auth pages
- [x] Mobile responsive design

---

## 16) Environment Configuration

### Backend .env Template

```env
# Database
DATABASE_URL=sqlite:///./test.db  # For development
# DATABASE_URL=postgresql://user:password@localhost:5432/dbname  # For production

# Security
SECRET_KEY=your-secret-key-generate-with-python-secrets-token_urlsafe
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REMEMBER_ME_EXPIRE_DAYS=7

# Login Security
LOGIN_MAX_ATTEMPTS=5          # Max failed attempts before lockout
LOGIN_LOCKOUT_MINUTES=10      # Lockout duration

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4
OPENAI_TIMEOUT=60

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000

# Stripe (Optional)
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=
STRIPE_PRICE_ID_PREMIUM=

# OAuth (Optional)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
FACEBOOK_CLIENT_ID=
FACEBOOK_CLIENT_SECRET=
APPLE_CLIENT_ID=
APPLE_CLIENT_SECRET=
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=
GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=
DISCORD_CLIENT_ID=
DISCORD_CLIENT_SECRET=
```

---

## 17) Running the Application

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1
# Activate (Mac/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run development server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API Docs: `http://localhost:8000/api/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at: `http://localhost:3001` (or next available port)

### Testing Authentication

1. **Register**: Navigate to http://localhost:3001/register
2. **Login**: Go to http://localhost:3001/login
3. **Protected Routes**: Access /dashboard after login
4. **Logout**: Check that token is cleared and redirect to login
5. **Dark Mode**: Toggle theme and verify auth pages adapt

---

## 15) Roadmap

### Upcoming Features
- [ ] Resume comparison tool
- [ ] ATS compatibility scoring
- [ ] Industry-specific analysis
- [ ] Resume templates
- [ ] Keyword extraction and highlighting
- [ ] Multi-language support
- [ ] Team collaboration features
- [ ] Resume version history
- [ ] Interview tips integration
- [ ] Job matching recommendations

---

## 16) Support

- **Documentation**: This README
- **API Docs**: `http://localhost:8000/api/docs`
- **Issues**: GitHub Issues
- **Email**: [your-email@example.com]

---

**Built with ❤️ using FastAPI, React, and OpenAI**
