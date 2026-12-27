import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Recycle, Pause, Play, Clock } from 'lucide-react'
import { api } from '../api'

export default function Evergreen() {
  const nav = useNavigate()
  const [posts, setPosts] = useState([])
  const [toast, setToast] = useState('')

  const showToast = (msg) => { setToast(msg); setTimeout(() => setToast(''), 2500) }

  const load = () => api.getPosts({ status: 'evergreen' }).then(setPosts).catch(() => {})
  useEffect(() => { load() }, [])

  const togglePause = async (post) => {
    const newStatus = post.status === 'evergreen' ? 'draft' : 'evergreen'
    await api.updatePost(post.id, { status: newStatus, evergreen: newStatus === 'evergreen' })
    showToast(newStatus === 'evergreen' ? 'Resumed recycling' : 'Paused recycling')
    load()
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Evergreen Queue</h1>
          <p className="page-subtitle">Posts that automatically recycle on a schedule</p>
        </div>
      </div>

      {posts.length === 0 ? (
        <div className="card empty-state">
          <Recycle size={40} style={{ color: 'var(--lavender)' }} />
          <p style={{ fontSize: 15, marginTop: 12 }}>No evergreen posts yet</p>
          <p style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Mark any post as evergreen in the Compose page to start recycling.</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: 10 }}>
          {posts.map(p => (
            <div key={p.id} className="card card-flat" style={{ padding: 16 }}>
              <div className="flex-between">
                <div style={{ flex: 1, marginRight: 16 }}>
                  <div style={{ fontSize: 14, fontWeight: 500, marginBottom: 4 }}>
                    {p.content.slice(0, 100)}{p.content.length > 100 ? '...' : ''}
                  </div>
                  <div className="flex-gap" style={{ gap: 12 }}>
                    <span className="badge badge-evergreen"><Recycle size={10} /> Every {p.evergreen_interval_days}d</span>
                    {p.scheduled_at && (
                      <span style={{ fontSize: 12, color: 'var(--ink-muted)', display: 'flex', alignItems: 'center', gap: 4 }}>
                        <Clock size={12} /> Next: {new Date(p.scheduled_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}
                      </span>
                    )}
                    {p.published_at && (
                      <span style={{ fontSize: 12, color: 'var(--ink-muted)' }}>
                        Last published: {new Date(p.published_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex-gap">
                  <button className="btn-secondary" onClick={() => togglePause(p)} style={{ height: 36 }}>
                    {p.status === 'evergreen' ? <><Pause size={13} /> Pause</> : <><Play size={13} /> Resume</>}
                  </button>
                  <button className="btn-ghost" onClick={() => nav(`/compose/${p.id}`)}>Edit</button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  )
}
