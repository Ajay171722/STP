import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'

export default function GoogleCallback() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const [message, setMessage] = useState('Linking your Google account…')

  useEffect(() => {
    const code = searchParams.get('code')
    if (!code) {
      setMessage('No authorization code received.')
      setTimeout(() => navigate('/google'), 2000)
      return
    }
    api.google.callback(code)
      .then(() => {
        setMessage('Signed in. Redirecting…')
        window.dispatchEvent(new CustomEvent('auth-change'))
        setTimeout(() => navigate('/'), 1500)
      })
      .catch((e) => {
        setMessage(`Error: ${e.message}. Redirecting…`)
        setTimeout(() => navigate('/google'), 3000)
      })
  }, [searchParams, navigate])

  return (
    <div className="main" style={{ padding: '2rem', textAlign: 'center' }}>
      <p>{message}</p>
    </div>
  )
}
