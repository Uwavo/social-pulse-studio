import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { ChevronLeft, ChevronRight, Download } from 'lucide-react'
import { api } from '../api'

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const STATUS_BG = {
  published: 'var(--mint-bg)', scheduled: 'var(--amber-bg)',
  evergreen: 'var(--lavender-bg)', draft: 'var(--gray-bg)', failed: 'var(--rose-bg)',
  ready: 'var(--amber-bg)',
}
const STATUS_FG = {
  published: 'var(--mint-text)', scheduled: 'var(--amber-text)',
  evergreen: 'var(--lavender-text)', draft: 'var(--gray-text)', failed: 'var(--rose-text)',
  ready: 'var(--amber-text)',
}

export default function CalendarPage() {
  const nav = useNavigate()
  const [posts, setPosts] = useState([])
  const [date, setDate] = useState(new Date())

  const year = date.getFullYear()
  const month = date.getMonth()

  useEffect(() => {
    api.getPosts().then(setPosts).catch(() => {})
  }, [year, month])

  const firstOfMonth = new Date(year, month, 1)
  const startDay = (firstOfMonth.getDay() + 6) % 7
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const daysInPrevMonth = new Date(year, month, 0).getDate()

  const cells = []
  for (let i = startDay - 1; i >= 0; i--) cells.push({ day: daysInPrevMonth - i, other: true })
  for (let d = 1; d <= daysInMonth; d++) cells.push({ day: d, other: false })
  const remaining = 7 - (cells.length % 7)
  if (remaining < 7) for (let i = 1; i <= remaining; i++) cells.push({ day: i, other: true })

  const today = new Date()
  const isToday = (d) => !d.other && d.day === today.getDate() && month === today.getMonth() && year === today.getFullYear()

  const getPostsForDay = (day) => {
    if (day.other) return []
    return posts.filter(p => {
      const d = p.scheduled_at || p.created_at
      if (!d) return false
      const pd = new Date(d)
      return pd.getDate() === day.day && pd.getMonth() === month && pd.getFullYear() === year
    })
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Content Calendar</h1>
          <p className="page-subtitle">{posts.length} post{posts.length !== 1 ? 's' : ''} this month</p>
        </div>
        <a href="/api/posts/export" target="_blank" rel="noopener">
          <button className="btn-secondary"><Download size={14} /> Export CSV</button>
        </a>
      </div>

      <div className="flex-between" style={{ marginBottom: 16 }}>
        <div className="flex-gap">
          <button className="btn-ghost" onClick={() => setDate(new Date(year, month - 1, 1))}><ChevronLeft size={18} /></button>
          <span style={{ fontWeight: 600, fontSize: 16, minWidth: 180, textAlign: 'center' }}>
            {date.toLocaleString('en-GB', { month: 'long', year: 'numeric' })}
          </span>
          <button className="btn-ghost" onClick={() => setDate(new Date(year, month + 1, 1))}><ChevronRight size={18} /></button>
        </div>
        <button className="btn-ghost" onClick={() => setDate(new Date())}>Today</button>
      </div>

      <div className="calendar-grid">
        {DAYS.map(d => <div key={d} className="calendar-header">{d}</div>)}
        {cells.map((c, i) => (
          <div key={i} className={`calendar-cell ${c.other ? 'other-month' : ''}`}>
            <div className={`day-num ${isToday(c) ? 'today' : ''}`}>{c.day}</div>
            {getPostsForDay(c).map(p => (
              <div key={p.id} className="calendar-post"
                style={{ background: STATUS_BG[p.status], color: STATUS_FG[p.status] }}
                onClick={() => nav(`/compose/${p.id}`)}>
                {p.content.slice(0, 25)}
              </div>
            ))}
          </div>
        ))}
      </div>

      <div className="flex-gap" style={{ marginTop: 16, justifyContent: 'center' }}>
        {['published', 'scheduled', 'evergreen', 'draft'].map(s => (
          <div key={s} className="flex-gap" style={{ gap: 4 }}>
            <span style={{ width: 10, height: 10, borderRadius: 3, background: STATUS_BG[s], border: '1px solid var(--border)' }} />
            <span style={{ fontSize: 11, color: 'var(--ink-secondary)', textTransform: 'capitalize' }}>{s}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
