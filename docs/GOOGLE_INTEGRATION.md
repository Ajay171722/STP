# Sign in with Google

## What it does
- **Sign in with Google**: use your Google account to sign in. Your tasks are tied to that account.
- After sign-in, a session cookie keeps you signed in. You can **Sign out** from the nav.
- If Google is not configured, the app still works with a default local user (no sign-in).

Optional: Calendar and Classroom APIs remain available for future use (same backend routes); the UI focuses on sign-in.

## Setup (one-time)

1. **Google Cloud Console**
   - Go to [Google Cloud Console](https://console.cloud.google.com/) → create or select a project.
   - **APIs & Services** → **Enable**:
     - Google Calendar API  
     - Google Classroom API  
   - **Credentials** → **Create credentials** → **OAuth 2.0 Client ID**.
   - Application type: **Web application**.
   - Authorized JavaScript origins: `http://localhost:3000`, your production URL.
   - Authorized redirect URIs: `http://localhost:3000/google/callback` (and production if needed).
   - Copy **Client ID** and **Client secret**.

2. **Backend `.env`** (in `backend/`):
   ```
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:3000/google/callback
   ```

3. **Frontend**: the app will open Google sign-in in a popup or redirect; after approval, you’re linked and Calendar + Classroom data can load.

## API endpoints (backend)
- `GET /api/google/auth-url` – URL to start Google sign-in.
- `POST /api/google/callback` – body `{ "code": "..." }` – signs you in, sets session cookie, returns user.
- `GET /api/google/status` – `{ enabled, signed_in, user }`.
- `GET /api/google/me` – current user (from session or default).
- `POST /api/google/signout` – clear session cookie.
- `GET /api/google/calendar/events` – (optional) Calendar events.
- `GET /api/google/classroom/items` – (optional) Classroom coursework.
- `POST /api/google/disconnect` – unlink Google account.

Tasks, reminders, and analytics use the current user from the session (or default user if not signed in).
