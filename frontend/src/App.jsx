import { useState, useEffect } from 'react'
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Tasks from './pages/Tasks'
import Analytics from './pages/Analytics'
import Google from './pages/Google'
import GoogleCallback from './pages/GoogleCallback'
import { api } from './api'
import './App.css'

function App() {
  const [auth, setAuth] = useState({ enabled: false, signed_in: false, user: null })

  const refreshAuth = () => {
    api.google.status().then(setAuth).catch(() => setAuth({ enabled: false, signed_in: false, user: null }))
  }
  useEffect(() => {
    refreshAuth()
    const onAuthChange = () => refreshAuth()
    window.addEventListener('auth-change', onAuthChange)
    return () => window.removeEventListener('auth-change', onAuthChange)
  }, [])

  const handleSignOut = () => {
    api.google.signout().then(() => setAuth((a) => ({ ...a, signed_in: false, user: null })))
  }

  return (
    <BrowserRouter>
      <div className="app">
        <nav className="nav">
          <div className="nav-brand">Smart Task Planner</div>
          <div className="nav-links">
            <NavLink to="/" end className={({ isActive }) => isActive ? 'active' : ''}>Dashboard</NavLink>
            <NavLink to="/tasks" className={({ isActive }) => isActive ? 'active' : ''}>Tasks</NavLink>
            <NavLink to="/analytics" className={({ isActive }) => isActive ? 'active' : ''}>Analytics</NavLink>
            {auth.enabled && (
              <NavLink to="/google" className={({ isActive }) => isActive ? 'active' : ''}>
                {auth.signed_in ? 'Account' : 'Sign in with Google'}
              </NavLink>
            )}
            {auth.signed_in && auth.user && (
              <>
                <span className="nav-user">Signed in as {auth.user.email}</span>
                <button type="button" className="nav-signout" onClick={handleSignOut}>Sign out</button>
              </>
            )}
          </div>
        </nav>
        <main className="main">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/tasks" element={<Tasks />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/google" element={<Google />} />
            <Route path="/google/callback" element={<GoogleCallback />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App
