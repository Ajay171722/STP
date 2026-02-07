import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { api, formatDeadline } from '../api'
import './Dashboard.css'

export default function Dashboard() {
  const [suggestion, setSuggestion] = useState(null)
  const [sections, setSections] = useState({ do_now: [], do_soon: [], can_wait: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    Promise.all([api.tasks.suggest(), api.tasks.sections()])
      .then(([sug, sec]) => {
        setSuggestion(sug.task)
        setSections(sec)
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  const markDone = async (id) => {
    try {
      await api.tasks.update(id, { status: 'completed' })
      const [sug, sec] = await Promise.all([api.tasks.suggest(), api.tasks.sections()])
      setSuggestion(sug.task)
      setSections(sec)
    } catch (e) {
      setError(e.message)
    }
  }

  if (loading) return <div className="page-loading">Loading...</div>
  if (error) return <div className="page-error">Error: {error}. Is the backend running on port 8000?</div>

  return (
    <div className="dashboard">
      <h1>Dashboard</h1>
      <section className="suggestion-card">
        <h2>Suggested next task</h2>
        {suggestion ? (
          <div className="suggestion-task">
            <div className="suggestion-main">
              <span className="badge badge-do-now">{suggestion.section.replace('_', ' ')}</span>
              <h3>{suggestion.title}</h3>
              <p className="meta">
                {formatDeadline(suggestion.deadline)} · {suggestion.estimated_minutes} min · {suggestion.category}
              </p>
              {suggestion.description && <p className="desc">{suggestion.description}</p>}
            </div>
            <div className="suggestion-actions">
              <Link to="/tasks" className="btn btn-secondary">View all tasks</Link>
              <button className="btn btn-primary" onClick={() => markDone(suggestion.id)}>Mark done</button>
            </div>
          </div>
        ) : (
          <p className="empty">No pending tasks. <Link to="/tasks">Add a task</Link> to get suggestions.</p>
        )}
      </section>

      <section className="sections-preview">
        <h2>Priority overview</h2>
        <div className="sections-grid">
          <div className="section-box do-now">
            <h3>Do now</h3>
            <p>{sections.do_now?.length || 0} tasks</p>
            <Link to="/tasks?section=do_now">View →</Link>
          </div>
          <div className="section-box do-soon">
            <h3>Do soon</h3>
            <p>{sections.do_soon?.length || 0} tasks</p>
            <Link to="/tasks?section=do_soon">View →</Link>
          </div>
          <div className="section-box can-wait">
            <h3>Can wait</h3>
            <p>{sections.can_wait?.length || 0} tasks</p>
            <Link to="/tasks?section=can_wait">View →</Link>
          </div>
        </div>
      </section>
    </div>
  )
}
