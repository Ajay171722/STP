import { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { api } from '../api'
import './Analytics.css'

const COLORS = ['#7c6ef6', '#f59e6c', '#fbbf24', '#6ee7b7', '#a78bfa', '#94a3b8']

export default function Analytics() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.analytics()
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="page-loading">Loading analytics...</div>
  if (error) return <div className="page-error">Error: {error}</div>
  if (!data) return null

  const pieData = Object.entries(data.category_distribution || {}).map(([name, value]) => ({ name, value }))

  return (
    <div className="analytics-page">
      <h1>Analytics</h1>
      <p className="subtitle">Productivity insights and time management overview</p>

      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-value">{data.tasks_completed_this_week}</span>
          <span className="stat-label">Completed this week</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{data.tasks_overdue}</span>
          <span className="stat-label">Overdue</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{data.total_pending}</span>
          <span className="stat-label">Pending</span>
        </div>
      </div>

      <section className="chart-section">
        <h2>Tasks completed per week</h2>
        <div className="chart-container">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.completed_per_week || []} margin={{ top: 16, right: 16, left: 0, bottom: 0 }}>
              <XAxis dataKey="week" tick={{ fill: 'var(--textMuted)', fontSize: 12 }} />
              <YAxis tick={{ fill: 'var(--textMuted)', fontSize: 12 }} />
              <Tooltip
                contentStyle={{ background: 'var(--surface)', border: '1px solid var(--surface2)', borderRadius: 'var(--radius)' }}
                labelStyle={{ color: 'var(--text)' }}
              />
              <Bar dataKey="count" fill="var(--accent)" radius={[4, 4, 0, 0]} name="Completed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="chart-section">
        <h2>Tasks by category</h2>
        <div className="chart-container pie-container">
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={pieData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {pieData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: 'var(--surface)', border: '1px solid var(--surface2)', borderRadius: 'var(--radius)' }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="empty-chart">No category data yet. Add and complete tasks to see distribution.</p>
          )}
        </div>
      </section>

      <section className="insights">
        <h2>Insights</h2>
        <ul>
          {data.tasks_overdue > 0 && (
            <li className="insight-warn">You have {data.tasks_overdue} overdue task(s). Consider rescheduling or completing them first.</li>
          )}
          {data.tasks_completed_this_week > 0 && (
            <li className="insight-ok">You completed {data.tasks_completed_this_week} task(s) this week. Keep it up!</li>
          )}
          {data.total_pending > 0 && data.tasks_overdue === 0 && (
            <li className="insight-ok">All tasks are on track. Use &quot;Suggested next task&quot; on the dashboard to pick what to do next.</li>
          )}
          {!data.tasks_completed_this_week && !data.tasks_overdue && data.total_pending === 0 && (
            <li className="insight-muted">Add tasks and complete them to see personalized insights here.</li>
          )}
        </ul>
      </section>
    </div>
  )
}
