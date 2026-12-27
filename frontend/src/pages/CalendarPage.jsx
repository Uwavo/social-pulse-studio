import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { ChevronLeft, ChevronRight, Download } from 'lucide-react'
import { api } from '../api'

const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
const STATUS_COLORS = { published: 'var(--mint)', scheduled: 'var(--amber)', evergreen: 'var(--lavender)', draft: 'var(--gray-light)', failed: '#ffb4b4' }

export default function CalendarPage() {
  const nav = useNavigate()
  const [posts, setPosts] = useState([])
  const [date, setDate] = useState(new Date())
  const [view, setView] = useState('month')

  const year = date.getFullYear()
  const month = date.getMonth()

  useEffect(() => {
    const start = new Date(year, month, 1).toISOString()
    const end = new Date(year, month + 1, 0, 23, 59, 59).toISOString()
    api.getPosts({ start, end }).then(setPosts).catch(() => {})
  }, [year, month])

  const firstDay = new Date(year, month, 1).getDay()
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const cells = []
  for (let i = 0; i < firstDay; i++) cells.push(null)
  for (let d = 1; d <= daysInMonth; d++) cells.push(d)

  const getPostsForDay = (day) => {
    if (!day) return []
    return posts.filter(p => {
      const d = p.scheduled_at || p.created_at
      if (!d) return false
      const pd = new Date(d)
      return pd.getDate() === day && pd.getMonth() === month && pd.getFullYear() === year
    })
  }

  const prev = () => setDate(new Date(year, month - 1, 1))
  const next = () => setDate(new Date(year, month + 1, 1))

  return (
    <div>
      <div className="flex-between" style={{ marginBottom: 24 }}>
        <h1 className="page-title" style={{ marginBottom: 0 }}>Content Calendar</h1>
        <div className="flex-gap">
          <a href="/api/posts/export" target="_blank" rel="noopener">
            <button className="btn-secondary"><Download size={14} /> Export CSV</button>
          </a>
        </div>
      </div>

      <div className="flex-between" style={{ marginBottom: 16 }}>
        <div className="flex-gap">
          <button className="btn-secondary" onClick={prev}><ChevronLeft size={16} /></button>
          <span style={{ fontWeight: 600, fontSize: 16, minWidth: 160, textAlign: 'center' }}>
            {date.toLocaleString('en-GB', { month: 'long', year: 'numeric' })}
          </span>
          <button className="btn-secondary" onClick={next}><ChevronRight size={16} /></button>
        </div>
      </div>

      <div className="calendar-grid">
        {DAYS.map(d => (
          <div key={d} style={{ padding: '8px 6px', fontWeight: 600, fontSize: 12, color: 'var(--ink-muted)', textAlign: 'center' }}>{d}</div>
        ))}
        {cells.map((day, i) => (
          <div key={i} className="calendar-cell">
            {day && <div className="day-num">{day}</div>}
            {getPostsForDay(day).map(p => (
              <div key={p.id} className="calendar-post" style={{ background: STATUS_COLORS[p.status] || 'var(--gray-light)' }}
                onClick={() => nav(`/compose/${p.id}`)}>
                {p.content.slice(0, 25)}
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  )
}
