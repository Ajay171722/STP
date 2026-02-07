import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api, formatDeadline } from '../api'
import './Tasks.css'

const PRIORITIES = ['low', 'medium', 'high']
const CATEGORIES = ['General', 'Work', 'Study', 'Personal', 'Health', 'Other']

export default function Tasks() {
  const [searchParams] = useSearchParams()
  const sectionFilter = searchParams.get('section')
  const [sections, setSections] = useState({ do_now: [], do_soon: [], can_wait: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [modal, setModal] = useState(null) // 'add' | 'edit' | 'split' | 'reminder' | null
  const [editingTask, setEditingTask] = useState(null)
  const [splitResult, setSplitResult] = useState(null)
  const [form, setForm] = useState({
    title: '', description: '', deadline: '', priority_level: 'medium', category: 'General', estimated_minutes: 60,
  })
  const [reminderTask, setReminderTask] = useState(null)
  const [reminderAt, setReminderAt] = useState('')

  const load = () => {
    setLoading(true)
    api.tasks.sections()
      .then(setSections)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => load(), [])

  const openAdd = () => {
    setForm({
      title: '', description: '', deadline: '', priority_level: 'medium', category: 'General', estimated_minutes: 60,
    })
    setModal('add')
  }

  const openEdit = (t) => {
    setEditingTask(t)
    setForm({
      title: t.title,
      description: t.description || '',
      deadline: t.deadline ? new Date(t.deadline).toISOString().slice(0, 16) : '',
      priority_level: t.priority_level,
      category: t.category,
      estimated_minutes: t.estimated_minutes,
    })
    setModal('edit')
  }

  const openSplit = () => {
    setForm({
      title: '', description: '', deadline: '', priority_level: 'medium', category: 'General', estimated_minutes: 60, total_days: '',
    })
    setSplitResult(null)
    setModal('split')
  }

  const submitAdd = async (e) => {
    e.preventDefault()
    if (!form.deadline || !form.title?.trim()) {
      setError('Please enter a title and deadline.')
      return
    }
    const deadline = new Date(form.deadline)
    if (isNaN(deadline.getTime())) {
      setError('Please pick a valid date and time.')
      return
    }
    try {
      await api.tasks.create({
        title: form.title.trim(),
        description: form.description?.trim() || null,
        deadline: deadline.toISOString(),
        priority_level: form.priority_level,
        category: form.category,
        estimated_minutes: Number(form.estimated_minutes) || 60,
      })
      setModal(null)
      setError(null)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const submitEdit = async (e) => {
    e.preventDefault()
    try {
      await api.tasks.update(editingTask.id, {
        ...form,
        status: editingTask.status,
        deadline: form.deadline ? new Date(form.deadline).toISOString() : undefined,
      })
      setModal(null)
      setEditingTask(null)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const submitSplit = async (e) => {
    e.preventDefault()
    try {
      const res = await api.tasks.split({
        title: form.title,
        description: form.description || undefined,
        total_days: form.total_days ? parseInt(form.total_days, 10) : undefined,
        deadline: form.deadline ? new Date(form.deadline).toISOString() : undefined,
      })
      setSplitResult(res)
    } catch (e) {
      setError(e.message)
    }
  }

  const createFromSplit = async () => {
    if (!splitResult?.subtasks?.length) return
    setError(null)
    try {
      const estMins = Math.max(30, Math.floor((Number(form.estimated_minutes) || 60) / splitResult.subtasks.length))
      for (const st of splitResult.subtasks) {
        const d = st.due_date ? new Date(st.due_date) : new Date()
        const deadline = isNaN(d.getTime()) ? new Date() : d
        await api.tasks.create({
          title: String(st.title || 'Subtask'),
          deadline: deadline.toISOString(),
          priority_level: form.priority_level,
          category: form.category,
          estimated_minutes: estMins,
        })
      }
      setModal(null)
      setSplitResult(null)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const deleteTask = async (id) => {
    if (!confirm('Delete this task?')) return
    try {
      await api.tasks.delete(id)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const setStatus = async (id, status) => {
    try {
      await api.tasks.update(id, { status })
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const openReminder = (t) => {
    setReminderTask(t)
    const d = new Date()
    d.setHours(d.getHours() + 1)
    setReminderAt(d.toISOString().slice(0, 16))
    setModal('reminder')
  }

  const submitReminder = async (e) => {
    e.preventDefault()
    try {
      await api.reminders.create({
        task_id: reminderTask.id,
        remind_at: new Date(reminderAt).toISOString(),
        channel: 'email',
      })
      setModal(null)
      setReminderTask(null)
    } catch (e) {
      setError(e.message)
    }
  }

  const renderTask = (t) => (
    <div key={t.id} className={`task-card ${t.is_overdue ? 'overdue' : ''}`}>
      <div className="task-head">
        <span className={`badge badge-${t.section}`}>{t.section.replace('_', ' ')}</span>
        {t.status === 'completed' && <span className="badge badge-done">Done</span>}
        <span className="task-score">{Math.round(t.priority_score)}</span>
      </div>
      <h4>{t.title}</h4>
      {t.description && <p className="task-desc">{t.description}</p>}
      <p className="task-meta">
        {formatDeadline(t.deadline)} · {t.estimated_minutes} min · {t.category}
      </p>
      <div className="task-actions">
        {t.status !== 'completed' && (
          <>
            <button className="btn-sm" onClick={() => setStatus(t.id, 'completed')}>Mark done</button>
            <button className="btn-sm" onClick={() => openReminder(t)}>Remind</button>
          </>
        )}
        <button className="btn-sm" onClick={() => openEdit(t)}>Edit</button>
        <button className="btn-sm danger" onClick={() => deleteTask(t.id)}>Delete</button>
      </div>
    </div>
  )

  const allTasks = [...(sections.do_now || []), ...(sections.do_soon || []), ...(sections.can_wait || [])]
  const filtered = sectionFilter
    ? (sections[sectionFilter] || []).map(renderTask)
    : allTasks.map(renderTask)

  if (loading) return <div className="page-loading">Loading tasks...</div>

  return (
    <div className="tasks-page">
      <div className="tasks-header">
        <h1>Tasks</h1>
        <div className="tasks-actions">
          <button className="btn btn-secondary" onClick={openSplit}>AI Split task</button>
          <button className="btn btn-primary" onClick={openAdd}>Add task</button>
        </div>
      </div>
      {error && <div className="page-error">{error}</div>}

      {!sectionFilter && (
        <div className="sections-tabs">
          <div className="section-block">
            <h2>Do now</h2>
            {(sections.do_now || []).map(renderTask)}
          </div>
          <div className="section-block">
            <h2>Do soon</h2>
            {(sections.do_soon || []).map(renderTask)}
          </div>
          <div className="section-block">
            <h2>Can wait</h2>
            {(sections.can_wait || []).map(renderTask)}
          </div>
        </div>
      )}
      {sectionFilter && <div className="task-list">{filtered}</div>}

      {modal === 'add' && (
        <div className="modal-overlay" onClick={() => setModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Add task</h3>
            <form onSubmit={submitAdd}>
              <label>Title *</label>
              <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              <label>Description</label>
              <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
              <label>Deadline *</label>
              <input type="datetime-local" value={form.deadline} onChange={(e) => setForm({ ...form, deadline: e.target.value })} required />
              <label>Priority</label>
              <select value={form.priority_level} onChange={(e) => setForm({ ...form, priority_level: e.target.value })}>
                {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <label>Category</label>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <label>Estimated minutes</label>
              <input type="number" min="1" value={form.estimated_minutes} onChange={(e) => setForm({ ...form, estimated_minutes: parseInt(e.target.value, 10) || 60 })} />
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setModal(null)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Add</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {modal === 'edit' && editingTask && (
        <div className="modal-overlay" onClick={() => setModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Edit task</h3>
            <form onSubmit={submitEdit}>
              <label>Title *</label>
              <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              <label>Description</label>
              <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
              <label>Deadline *</label>
              <input type="datetime-local" value={form.deadline} onChange={(e) => setForm({ ...form, deadline: e.target.value })} required />
              <label>Priority</label>
              <select value={form.priority_level} onChange={(e) => setForm({ ...form, priority_level: e.target.value })}>
                {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <label>Category</label>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <label>Estimated minutes</label>
              <input type="number" min="1" value={form.estimated_minutes} onChange={(e) => setForm({ ...form, estimated_minutes: parseInt(e.target.value, 10) || 60 })} />
              <label>Status</label>
              <select value={editingTask.status} onChange={(e) => setEditingTask({ ...editingTask, status: e.target.value })}>
                <option value="pending">Pending</option>
                <option value="in_progress">In progress</option>
                <option value="completed">Completed</option>
              </select>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setModal(null)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {modal === 'split' && (
        <div className="modal-overlay" onClick={() => setModal(null)}>
          <div className="modal modal-wide" onClick={(e) => e.stopPropagation()}>
            <h3>AI Split task</h3>
            <p className="muted">Enter a large task (e.g. &quot;Complete mini project in 5 days&quot;) to break it into subtasks.</p>
            <form onSubmit={submitSplit}>
              <label>Task title *</label>
              <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="e.g. Complete mini project" required />
              <label>Description (optional)</label>
              <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="e.g. in 5 days" />
              <label>Total days (optional)</label>
              <input type="number" min="1" value={form.total_days || ''} onChange={(e) => setForm({ ...form, total_days: e.target.value })} placeholder="5" />
              <label>Deadline (optional)</label>
              <input type="datetime-local" value={form.deadline} onChange={(e) => setForm({ ...form, deadline: e.target.value })} />
              <label>Category</label>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <label>Est. minutes (total)</label>
              <input type="number" min="1" value={form.estimated_minutes} onChange={(e) => setForm({ ...form, estimated_minutes: parseInt(e.target.value, 10) || 60 })} />
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setModal(null)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Split</button>
              </div>
            </form>
            {splitResult && (
              <div className="split-result">
                <h4>Suggested subtasks</h4>
                <ul>
                  {splitResult.subtasks.map((st, i) => (
                    <li key={i}>{st.title} — due {new Date(st.due_date).toLocaleDateString()}</li>
                  ))}
                </ul>
                <button type="button" className="btn btn-primary" onClick={createFromSplit}>Create all as tasks</button>
              </div>
            )}
          </div>
        </div>
      )}

      {modal === 'reminder' && reminderTask && (
        <div className="modal-overlay" onClick={() => setModal(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Set reminder</h3>
            <p>Task: {reminderTask.title}</p>
            <form onSubmit={submitReminder}>
              <label>Remind at</label>
              <input type="datetime-local" value={reminderAt} onChange={(e) => setReminderAt(e.target.value)} required />
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setModal(null)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Set reminder</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
