import { useState, useEffect } from 'react'
import { Plus, Trash2, Globe, Key, ExternalLink } from 'lucide-react'
import { api } from '../api'

const PLATFORMS = ['x', 'instagram', 'tiktok', 'linkedin', 'facebook', 'youtube', 'threads', 'bluesky']
const ICONS = { x: '𝕏', instagram: '📷', tiktok: '♪', linkedin: '💼', facebook: 'f', youtube: '▶', threads: '@', bluesky: '🦋' }

export default function Accounts() {
  const [accounts, setAccounts] = useState([])
  const [showAdd, setShowAdd] = useState(false)
  const [form, setForm] = useState({ platform: 'x', display_name: '', username: '', connection_mode: 'browser' })

  const load = () => api.getAccounts().then(setAccounts).catch(() => {})
  useEffect(() => { load() }, [])

  const handleAdd = async () => {
    if (!form.display_name) return
    try {
      await api.createAccount(form)
      setShowAdd(false)
      setForm({ platform: 'x', display_name: '', username: '', connection_mode: 'browser' })
      load()
    } catch (e) { alert(e.message) }
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this account?')) return
    await api.deleteAccount(id)
    load()
  }

  const handleLaunch = async (id) => {
    try {
      await api.launchBrowser(id)
    } catch (e) { alert(e.message) }
  }

  return (
    <div>
      <div className="flex-between" style={{ marginBottom: 24 }}>
        <h1 className="page-title" style={{ marginBottom: 0 }}>Accounts</h1>
        <button className="btn-primary" onClick={() => setShowAdd(true)}><Plus size={16} style={{ marginRight: 6, verticalAlign: -3 }} /> Add Account</button>
      </div>

      {accounts.length === 0 && (
        <div className="card empty-state">
          <Users size={48} />
          <p>No accounts yet. Add your first social media account to get started.</p>
        </div>
      )}

      <div style={{ display: 'grid', gap: 12 }}>
        {accounts.map(a => (
          <div key={a.id} className="card flex-between" style={{ padding: 16 }}>
            <div className="flex-gap">
              <span style={{ fontSize: 24 }}>{ICONS[a.platform]}</span>
              <div>
                <div style={{ fontWeight: 600 }}>{a.display_name}</div>
                <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>
                  {a.platform} · {a.connection_mode === 'api' ? '🔑 API' : '🌐 Browser'} {a.username && `· @${a.username}`}
                </div>
              </div>
            </div>
            <div className="flex-gap">
              {a.connection_mode === 'browser' && (
                <button className="btn-secondary" onClick={() => handleLaunch(a.id)} style={{ height: 36, fontSize: 13 }}>
                  <ExternalLink size={13} /> Open
                </button>
              )}
              <button className="btn-secondary" onClick={() => handleDelete(a.id)} style={{ height: 36, fontSize: 13, color: '#c44' }}>
                <Trash2 size={13} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {showAdd && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && setShowAdd(false)}>
          <div className="modal-content">
            <h2>Add Account</h2>
            <div style={{ display: 'grid', gap: 16 }}>
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>Platform</label>
                <select value={form.platform} onChange={e => setForm({ ...form, platform: e.target.value })}>
                  {PLATFORMS.map(p => <option key={p} value={p}>{ICONS[p]} {p}</option>)}
                </select>
              </div>
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>Display Name</label>
                <input value={form.display_name} onChange={e => setForm({ ...form, display_name: e.target.value })} placeholder="My Business Account" />
              </div>
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>Username (optional)</label>
                <input value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} placeholder="@handle" />
              </div>
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>Connection Mode</label>
                <div className="flex-gap">
                  <button className={`platform-pill ${form.connection_mode === 'browser' ? 'selected' : ''}`}
                    onClick={() => setForm({ ...form, connection_mode: 'browser' })}>
                    <Globe size={14} /> Browser Session
                  </button>
                  <button className={`platform-pill ${form.connection_mode === 'api' ? 'selected' : ''}`}
                    onClick={() => setForm({ ...form, connection_mode: 'api' })}>
                    <Key size={14} /> API Credentials
                  </button>
                </div>
              </div>
              <div className="flex-gap">
                <button className="btn-primary" onClick={handleAdd}>Add Account</button>
                <button className="btn-secondary" onClick={() => setShowAdd(false)}>Cancel</button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function Users({ size }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
}
