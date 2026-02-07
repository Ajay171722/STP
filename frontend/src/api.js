const API_BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  return res.json()
}

export const api = {
  tasks: {
    list: (status) => request(`/tasks${status ? `?status=${status}` : ''}`),
    sections: () => request('/tasks/sections'),
    get: (id) => request(`/tasks/${id}`),
    create: (body) => request('/tasks', { method: 'POST', body: JSON.stringify(body) }),
    update: (id, body) => request(`/tasks/${id}`, { method: 'PATCH', body: JSON.stringify(body) }),
    delete: (id) => request(`/tasks/${id}`, { method: 'DELETE' }),
    suggest: () => request('/tasks/suggest'),
    split: (body) => request('/tasks/split', { method: 'POST', body: JSON.stringify(body) }),
  },
  reminders: {
    create: (body) => request('/reminders', { method: 'POST', body: JSON.stringify(body) }),
  },
  analytics: () => request('/analytics'),
  google: {
    authUrl: () => request('/google/auth-url'),
    status: () => request('/google/status'),
    me: () => request('/google/me'),
    callback: (code) => request('/google/callback', { method: 'POST', body: JSON.stringify({ code }) }),
    signout: () => request('/google/signout', { method: 'POST' }),
    calendarEvents: () => request('/google/calendar/events'),
    classroomItems: () => request('/google/classroom/items'),
    disconnect: () => request('/google/disconnect', { method: 'POST' }),
  },
}

export function formatDeadline(d) {
  if (!d) return '—'
  const date = new Date(d)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const due = new Date(date.getFullYear(), date.getMonth(), date.getDate())
  const diff = Math.ceil((due - today) / 86400000)
  if (diff < 0) return `Overdue (${date.toLocaleDateString()})`
  if (diff === 0) return 'Today'
  if (diff === 1) return 'Tomorrow'
  if (diff <= 7) return `In ${diff} days`
  return date.toLocaleDateString()
}
