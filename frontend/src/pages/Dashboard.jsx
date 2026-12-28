import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { PenSquare, Calendar, Monitor, ArrowRight, Recycle, Clipboard, CheckCircle } from 'lucide-react'
import { api } from '../api'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [recentPosts, setRecentPosts] = useState([])
  const [accounts, setAccounts] = useState([])
  const [toast, setToast] = useState('')

  useEffect(() => {
    api.getAnalytics().then(setStats).catch(() => {})
    api.getPosts().then(posts => setRecentPosts(posts.slice(0, 6))).catch(() => {})
    api.getAccounts().then(setAccounts).catch(() => {})
  }, [])

  const showToast = (msg) => { setToast(msg); setTimeout(() => setToast(''), 3000) }

  const handleStage = async (e, postId) => {
    e.preventDefault()
    e.stopPropagation()
    try {
      const res = await api.stagePost(postId)
      await navigator.clipboard.writeText(res.caption)
      showToast('Caption copied & upload studio opened! Paste with Ctrl+V.')
    } catch { showToast('Failed to stage post') }
  }

  const handleMarkPublished = async (e, postId) => {
    e.preventDefault()
    e.stopPropagation()
    try {
      const updated = await api.markPublished(postId)
      setRecentPosts(posts => posts.map(p => p.id === postId ? { ...p, ...updated } : p))
      showToast('Post marked as published!')
    } catch { showToast('Failed to mark published') }
  }

  return (
    <div>
      {toast && <div style={{ position: 'fixed', top: 16, right: 16, background: 'var(--primary)', color: '#fff', padding: '10px 18px', borderRadius: 'var(--radius-sm)', fontSize: 13, zIndex: 9999, boxShadow: '0 4px 12px rgba(0,0,0,0.15)' }}>{toast}</div>}

      <div className="page-header">
        <div>
          <h1 className="page-title"><span className="playfair">Welcome to </span>SocialPulse</h1>
          <p className="page-subtitle">{accounts.length} account{accounts.length !== 1 ? 's' : ''} connected</p>
        </div>
        <Link to="/compose"><button className="btn-primary"><PenSquare size={16} /> New Post</button></Link>
      </div>

      {stats && (
        <div className="grid-6" style={{ marginBottom: 24 }}>
          {[
            { label: 'Total', value: stats.total, color: 'var(--ink)' },
            { label: 'Published', value: stats.published, color: 'var(--mint)' },
            { label: 'Scheduled', value: stats.scheduled, color: 'var(--amber)' },
            { label: 'Drafts', value: stats.drafts, color: 'var(--ink-muted)' },
            { label: 'Evergreen', value: stats.evergreen, color: 'var(--lavender)' },
            { label: 'Failed', value: stats.failed, color: 'var(--rose)' },
          ].map(s => (
            <div key={s.label} className="card card-flat stat-card">
              <div className="stat-number" style={{ color: s.color }}>{s.value}</div>
              <div className="stat-label">{s.label}</div>
            </div>
          ))}
        </div>
      )}

      <div className="grid-3" style={{ marginBottom: 28 }}>
        {[
          { to: '/workspace', icon: Monitor, title: 'Workspace', desc: 'Open & manage social accounts' },
          { to: '/compose', icon: PenSquare, title: 'Compose', desc: 'Create & schedule posts' },
          { to: '/calendar', icon: Calendar, title: 'Calendar', desc: 'Visual content schedule' },
        ].map(c => (
          <Link key={c.to} to={c.to} style={{ textDecoration: 'none' }}>
            <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 14, cursor: 'pointer' }}>
              <div style={{ width: 42, height: 42, borderRadius: 'var(--radius-sm)', background: 'var(--primary-light)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--primary)', flexShrink: 0 }}>
                <c.icon size={20} />
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 600, fontSize: 14 }}>{c.title}</div>
                <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>{c.desc}</div>
              </div>
              <ArrowRight size={16} style={{ color: 'var(--ink-muted)' }} />
            </div>
          </Link>
        ))}
      </div>

      {recentPosts.length > 0 && (
        <div>
          <div className="flex-between" style={{ marginBottom: 12 }}>
            <h2 style={{ fontSize: 16, fontWeight: 600 }}>Recent Posts</h2>
            <Link to="/calendar" className="btn-ghost">View all <ArrowRight size={14} /></Link>
          </div>
          <div style={{ display: 'grid', gap: 8 }}>
            {recentPosts.map(p => (
              <Link key={p.id} to={`/compose/${p.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
                <div className="card card-flat" style={{ padding: 14, display: 'flex', alignItems: 'center', gap: 12 }}>
                  <span className={`badge badge-${p.status}`}>{p.status}</span>
                  <span style={{ fontSize: 13, flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {p.content.slice(0, 90)}
                  </span>
                  {p.status === 'ready' && (
                    <span style={{ display: 'flex', gap: 6 }}>
                      <button className="btn-ghost" style={{ fontSize: 12, padding: '4px 10px' }} onClick={(e) => handleStage(e, p.id)} title="Copy caption & open browser"><Clipboard size={13} /> Stage</button>
                      <button className="btn-ghost" style={{ fontSize: 12, padding: '4px 10px', color: 'var(--mint)' }} onClick={(e) => handleMarkPublished(e, p.id)} title="Mark as published"><CheckCircle size={13} /> Done</button>
                    </span>
                  )}
                  <span style={{ fontSize: 12, color: 'var(--ink-muted)', whiteSpace: 'nowrap' }}>
                    {p.scheduled_at ? new Date(p.scheduled_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : ''}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
