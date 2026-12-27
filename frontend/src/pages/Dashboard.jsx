import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { PenSquare, Calendar, TrendingUp } from 'lucide-react'
import { api } from '../api'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [recentPosts, setRecentPosts] = useState([])

  useEffect(() => {
    api.getAnalytics().then(setStats).catch(() => {})
    api.getPosts().then(posts => setRecentPosts(posts.slice(0, 5))).catch(() => {})
  }, [])

  return (
    <div>
      <h1 className="page-title">
        <span className="playfair">Welcome to </span>SocialPulse
      </h1>

      {stats && (
        <div className="grid-3" style={{ marginBottom: 24 }}>
          {[
            { label: 'Total Posts', value: stats.total, color: 'var(--ink)' },
            { label: 'Published', value: stats.published, color: 'var(--mint)' },
            { label: 'Scheduled', value: stats.scheduled, color: 'var(--amber)' },
            { label: 'Drafts', value: stats.drafts, color: 'var(--gray-light)' },
            { label: 'Evergreen', value: stats.evergreen, color: 'var(--lavender)' },
            { label: 'Failed', value: stats.failed, color: '#ffb4b4' },
          ].map(s => (
            <div key={s.label} className="card stat-card">
              <div className="stat-number" style={{ color: s.color === 'var(--ink)' ? undefined : s.color }}>{s.value}</div>
              <div className="stat-label">{s.label}</div>
            </div>
          ))}
        </div>
      )}

      <div className="grid-2">
        <Link to="/compose" style={{ textDecoration: 'none' }}>
          <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 16, cursor: 'pointer' }}>
            <PenSquare size={24} />
            <div><strong>Create New Post</strong><br /><span style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Write, schedule, or publish across all platforms</span></div>
          </div>
        </Link>
        <Link to="/calendar" style={{ textDecoration: 'none' }}>
          <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 16, cursor: 'pointer' }}>
            <Calendar size={24} />
            <div><strong>Content Calendar</strong><br /><span style={{ fontSize: 13, color: 'var(--ink-muted)' }}>View and manage your content schedule</span></div>
          </div>
        </Link>
      </div>

      {recentPosts.length > 0 && (
        <div style={{ marginTop: 32 }}>
          <h2 style={{ fontSize: 18, marginBottom: 16 }}>Recent Posts</h2>
          {recentPosts.map(p => (
            <Link key={p.id} to={`/compose/${p.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
              <div className="card" style={{ marginBottom: 8, padding: 16 }}>
                <div className="flex-between">
                  <span style={{ fontSize: 14 }}>{p.content.slice(0, 80)}{p.content.length > 80 ? '...' : ''}</span>
                  <span className={`badge badge-${p.status}`}>{p.status}</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
