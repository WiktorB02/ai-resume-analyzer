# OAuth Setup Guide

This guide will help you configure OAuth authentication for Google, GitHub, and other providers in the AI Resume Analyzer.

## Available OAuth Providers

- ✅ **Google** - Most popular, recommended for general use
- ✅ **GitHub** - Great for developer-focused applications
- ✅ **Facebook** - Wide user base
- ✅ **LinkedIn** - Professional network, ideal for resume applications
- ✅ **Discord** - Gaming and community-focused
- ✅ **Apple** - iOS users preference

## Quick Start: Google OAuth

### 1. Create Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create a new project or select an existing one
3. Click **"Create Credentials"** → **"OAuth client ID"**
4. Choose **"Web application"**
5. Configure:
   - **Name**: AI Resume Analyzer
   - **Authorized JavaScript origins**: 
     - `http://localhost:3001`
     - `http://localhost:8000`
   - **Authorized redirect URIs**:
     - `http://localhost:8000/api/auth/oauth/google/callback`
6. Click **"Create"**
7. Copy the **Client ID** and **Client Secret**

### 2. Configure Backend

Edit `backend/.env`:

```env
# Google OAuth
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here
```

### 3. Restart Backend Server

```powershell
# Stop the server (Ctrl+C) and restart
cd backend
python -m uvicorn app.main:app --reload
```

### 4. Test OAuth Login

1. Navigate to http://localhost:3001/login
2. Click **"Continue with Google"**
3. Sign in with your Google account
4. You'll be redirected back to the app and automatically logged in!

## GitHub OAuth Setup

### 1. Create GitHub OAuth App

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click **"New OAuth App"**
3. Configure:
   - **Application name**: AI Resume Analyzer
   - **Homepage URL**: `http://localhost:3001`
   - **Authorization callback URL**: `http://localhost:8000/api/auth/oauth/github/callback`
4. Click **"Register application"**
5. Copy the **Client ID**
6. Click **"Generate a new client secret"** and copy it

### 2. Configure Backend

Edit `backend/.env`:

```env
# GitHub OAuth
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
```

### 3. Restart & Test

Restart the backend server and test by clicking **"Continue with GitHub"** on the login page.

## Other Providers

### Facebook

1. [Facebook Developers](https://developers.facebook.com/apps)
2. Create app → Add Facebook Login
3. Callback URL: `http://localhost:8000/api/auth/oauth/facebook/callback`

### LinkedIn

1. [LinkedIn Developers](https://www.linkedin.com/developers/apps)
2. Create app → OAuth settings
3. Redirect URL: `http://localhost:8000/api/auth/oauth/linkedin/callback`

### Discord

1. [Discord Developer Portal](https://discord.com/developers/applications)
2. New Application → OAuth2
3. Redirect URI: `http://localhost:8000/api/auth/oauth/discord/callback`

### Apple

1. [Apple Developer Portal](https://developer.apple.com/account/resources/identifiers/list/serviceId)
2. Create Services ID
3. Return URL: `http://localhost:8000/api/auth/oauth/apple/callback`

## Production Configuration

For production deployment, update the redirect URIs to use your production domain:

**Backend `.env`:**
```env
FRONTEND_URL=https://your-domain.com
BACKEND_CORS_ORIGINS=["https://your-domain.com"]

GOOGLE_CLIENT_ID=your-production-client-id
GOOGLE_CLIENT_SECRET=your-production-client-secret
```

**OAuth Provider Settings:**
- Update authorized origins to: `https://your-domain.com`
- Update redirect URIs to: `https://your-api-domain.com/api/auth/oauth/{provider}/callback`

## Security Best Practices

1. ✅ **Never commit `.env` files** to version control
2. ✅ **Use different OAuth credentials** for development and production
3. ✅ **Rotate client secrets** periodically
4. ✅ **Monitor OAuth logs** for suspicious activity
5. ✅ **Enable 2FA** on provider accounts
6. ✅ **Restrict redirect URIs** to only necessary domains

## Troubleshooting

### "OAuth provider not configured"

**Solution**: Make sure you've added the `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` to `backend/.env` and restarted the server.

### "Redirect URI mismatch"

**Solution**: The callback URL in your OAuth app settings must exactly match:
```
http://localhost:8000/api/auth/oauth/{provider}/callback
```

### OAuth button doesn't appear

**Solution**: The frontend automatically detects configured providers. If a button doesn't show, the backend hasn't registered that provider (check logs).

### "CORS error" during OAuth

**Solution**: Ensure `BACKEND_CORS_ORIGINS` in `.env` includes your frontend URL:
```env
BACKEND_CORS_ORIGINS=["http://localhost:3001"]
```

## Architecture Overview

```
┌─────────────┐                ┌──────────────┐                ┌─────────────┐
│   Frontend  │                │   Backend    │                │  OAuth      │
│  (React)    │                │  (FastAPI)   │                │  Provider   │
└──────┬──────┘                └──────┬───────┘                └──────┬──────┘
       │                              │                               │
       │  1. Click "Login with Google"│                               │
       ├─────────────────────────────>│                               │
       │                              │  2. Redirect to Google        │
       │                              ├──────────────────────────────>│
       │                              │                               │
       │  3. User authorizes app      │                               │
       │<──────────────────────────────────────────────────────────────┤
       │                              │                               │
       │                              │  4. Callback with auth code   │
       │                              │<──────────────────────────────┤
       │                              │                               │
       │                              │  5. Exchange code for token   │
       │                              ├──────────────────────────────>│
       │                              │                               │
       │                              │  6. Get user info             │
       │                              │<──────────────────────────────┤
       │                              │                               │
       │  7. Return JWT token         │                               │
       │<─────────────────────────────┤                               │
       │                              │                               │
       │  8. Logged in!               │                               │
       │                              │                               │
```

## Testing OAuth in Development

You can test OAuth without configuring real providers using the mock OAuth server (coming soon) or by setting up development credentials for one provider.

**Recommended**: Start with Google OAuth as it's the easiest to set up and most widely used.

## Need Help?

- Check backend logs: `backend/app.log`
- Enable debug mode: `LOG_LEVEL=DEBUG` in `.env`
- Review FastAPI docs: http://localhost:8000/docs
- Check OAuth provider documentation linked above

---

**Note**: OAuth is fully implemented and ready to use. Simply add credentials to activate!
