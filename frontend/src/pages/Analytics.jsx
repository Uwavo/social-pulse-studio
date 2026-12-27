import { useState, useEffect } from 'react'
import { Download, TrendingUp, Calendar, Send, FileText, Recycle, AlertCircle } from 'lucide-react'
import { api } from '../api'

export default function Analytics() {
  const [stats, setStats] = useState(null)
  const [posts, setPosts] = useState([])

  useEffect(() => {
    api.getAnalytics().then(setStats).catch(() => {})
    api.getPosts().then(setPosts).catch(() => {})
  }, [])

  const publishedPosts = posts.filter(p => p.status === 'published' || p.status === 'evergreen')
  const streak = (() => {
    const days = new Set()
    publishedPosts.forEach(p => { if (p.published_at) days.add(p.published_at.slice(0, 10)) })
    const sorted = [...days].sort().reverse()
    let count = 0
    const today = new Date()
    for (let i = 0; i < 365; i++) {
      const d = new Date(today); d.setDate(d.getDate() - i)
      if (sorted.includes(d.toISOString().slice(0, 10))) count++
      else if (i > 0) break
    }
    return count
  })()

  const STAT_CARDS = stats ? [
    { icon: Send, label: 'Published', value: stats.published, color: 'var(--mint)', bg: 'var(--mint-bg)' },
    { icon: Calendar, label: 'Scheduled', value: stats.scheduled, color: 'var(--amber)', bg: 'var(--amber-bg)' },
    { icon: FileText, label: 'Drafts', value: stats.drafts, color: 'var(--gray-text)', bg: 'var(--gray-bg)' },
    { icon: Recycle, label: 'Evergreen', value: stats.evergreen, color: 'var(--lavender)', bg: 'var(--lavender-bg)' },
    { icon: AlertCircle, label: 'Failed', value: stats.failed, color: 'var(--rose)', bg: 'var(--rose-bg)' },
    { icon: TrendingUp, label: 'Day Streak', value: streak, color: 'var(--primary)', bg: 'var(--primary-light)' },
  ] : []

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Analytics</h1>
          <p className="page-subtitle">{stats ? stats.total : 0} total posts</p>
        </div>
        <a href="/api/posts/export" target="_blank" rel="noopener">
          <button className="btn-secondary"><Download size={14} /> Export CSV</button>
        </a>
      </div>

      {stats && (
        <div className="grid-3" style={{ marginBottom: 28 }}>
          {STAT_CARDS.map(s => (
            <div key={s.label} className="card card-flat" style={{ display: 'flex', alignItems: 'center', gap: 16, padding: 20 }}>
              <div style={{ width: 44, height: 44, borderRadius: 'var(--radius-sm)', background: s.bg, display: 'flex', alignItems: 'center', justifyContent: 'center', color: s.color, flexShrink: 0 }}>
                <s.icon size={20} />
              </div>
              <div>
                <div style={{ fontSize: 28, fontWeight: 700, lineHeight: 1.1, color: s.color }}>{s.value}</div>
                <div style={{ fontSize: 12, color: 'var(--ink-secondary)', fontWeight: 500 }}>{s.label}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 12 }}>Activity Feed</h2>
      <div style={{ display: 'grid', gap: 6 }}>
        {posts.slice(0, 25).map(p => (
          <div key={p.id} className="card card-flat" style={{ padding: 12 }}>
            <div className="flex-between">
              <div className="flex-gap" style={{ flex: 1, overflow: 'hidden' }}>
                <span className={`badge badge-${p.status}`}>{p.status}</span>
                <span style={{ fontSize: 13, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {p.content.slice(0, 70)}
                </span>
              </div>
              <span style={{ fontSize: 11, color: 'var(--ink-muted)', whiteSpace: 'nowrap', marginLeft: 12 }}>
                {p.published_at ? new Date(p.published_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
                  : p.scheduled_at ? `Sched: ${new Date(p.scheduled_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}`
                  : 'Draft'}
              </span>
            </div>
            {p.publish_error && (
              <div style={{ fontSize: 11, color: 'var(--rose)', marginTop: 4 }}>{p.publish_error}</div>
            )}
          </div>
        ))}
        {posts.length === 0 && <div className="empty-state">No posts yet. Create your first post to see analytics.</div>}
      </div>
    </div>
  )
}
