import { useState, useEffect } from 'react'
import { api } from '../api'
import './Google.css'

export default function Google() {
  const [status, setStatus] = useState({ enabled: false, signed_in: false, user: null })
  const [error, setError] = useState(null)

  useEffect(() => {
    api.google.status().then(setStatus).catch(() => setStatus({ enabled: false, signed_in: false, user: null }))
  }, [])

  const handleConnect = () => {
    setError(null)
    api.google.authUrl()
      .then(({ auth_url }) => { if (auth_url) window.location.href = auth_url; else setError('Not configured') })
      .catch((e) => setError(e.message))
  }

  const handleSignOut = () => {
    api.google.signout().then(() => setStatus((s) => ({ ...s, signed_in: false, user: null })))
  }

  if (!status.enabled) {
    return (
      <div className="google-page">
        <h1>Sign in with Google</h1>
        <p className="muted">Add <code>GOOGLE_CLIENT_ID</code> and <code>GOOGLE_CLIENT_SECRET</code> to the backend <code>.env</code> to enable sign-in.</p>
      </div>
    )
  }

  if (status.signed_in && status.user) {
    return (
      <div className="google-page">
        <h1>Signed in</h1>
        <p className="signed-in-as">You're signed in as <strong>{status.user.email}</strong></p>
        <p className="muted">Your tasks and data are tied to this account.</p>
        <button type="button" className="btn btn-secondary" onClick={handleSignOut}>Sign out</button>
      </div>
    )
  }

  return (
    <div className="google-page">
      <h1>Sign in with Google</h1>
      <p className="subtitle">Use your Google account to sign in. Your tasks will be saved to your account.</p>
      {error && <div className="page-error">{error}</div>}
      <button type="button" className="btn btn-primary btn-google" onClick={handleConnect}>
        Sign in with Google
      </button>
    </div>
  )
}
