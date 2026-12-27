import { useState, useEffect } from 'react'
import { Download } from 'lucide-react'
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
    publishedPosts.forEach(p => {
      if (p.published_at) days.add(p.published_at.slice(0, 10))
    })
    const sorted = [...days].sort().reverse()
    let count = 0
    const today = new Date()
    for (let i = 0; i < 365; i++) {
      const d = new Date(today)
      d.setDate(d.getDate() - i)
      const key = d.toISOString().slice(0, 10)
      if (sorted.includes(key)) count++
      else if (i > 0) break
    }
    return count
  })()

  return (
    <div>
      <div className="flex-between" style={{ marginBottom: 24 }}>
        <h1 className="page-title" style={{ marginBottom: 0 }}>Analytics</h1>
        <a href="/api/posts/export" target="_blank" rel="noopener">
          <button className="btn-secondary"><Download size={14} /> Export CSV</button>
        </a>
      </div>

      {stats && (
        <div className="grid-3" style={{ marginBottom: 32 }}>
          <div className="card stat-card">
            <div className="stat-number">{stats.published}</div>
            <div className="stat-label">Published</div>
          </div>
          <div className="card stat-card">
            <div className="stat-number">{stats.scheduled}</div>
            <div className="stat-label">Scheduled</div>
          </div>
          <div className="card stat-card">
            <div className="stat-number" style={{ color: 'var(--mint)' }}>{streak}</div>
            <div className="stat-label">Day Posting Streak</div>
          </div>
        </div>
      )}

      <h2 style={{ fontSize: 18, marginBottom: 16 }}>Activity Feed</h2>
      <div style={{ display: 'grid', gap: 8 }}>
        {posts.slice(0, 20).map(p => (
          <div key={p.id} className="card" style={{ padding: 14 }}>
            <div className="flex-between">
              <div>
                <span className={`badge badge-${p.status}`} style={{ marginRight: 8 }}>{p.status}</span>
                <span style={{ fontSize: 14 }}>{p.content.slice(0, 60)}{p.content.length > 60 ? '...' : ''}</span>
              </div>
              <span style={{ fontSize: 12, color: 'var(--ink-muted)' }}>
                {p.published_at ? new Date(p.published_at).toLocaleDateString() : p.scheduled_at ? `Sched: ${new Date(p.scheduled_at).toLocaleDateString()}` : 'Draft'}
              </span>
            </div>
            {p.published_url && <div style={{ fontSize: 12, color: 'var(--ink-muted)', marginTop: 4 }}>{p.published_url}</div>}
          </div>
        ))}
        {posts.length === 0 && <div className="empty-state">No posts yet</div>}
      </div>
    </div>
  )
}
