import { useState, useEffect } from 'react'
import { Plus, Trash2, Globe, Key, ExternalLink } from 'lucide-react'
import { api } from '../api'

const PLATFORMS = ['x', 'instagram', 'tiktok', 'linkedin', 'facebook', 'youtube', 'threads', 'bluesky']
const ICONS = { x: '𝕏', instagram: '📷', tiktok: '♪', linkedin: '💼', facebook: 'f', youtube: '▶', threads: '@', bluesky: '🦋' }
const PLATFORM_LABELS = { x: 'X (Twitter)', instagram: 'Instagram', tiktok: 'TikTok', linkedin: 'LinkedIn', facebook: 'Facebook', youtube: 'YouTube', threads: 'Threads', bluesky: 'Bluesky' }

export default function Accounts() {
  const [accounts, setAccounts] = useState([])
  const [showAdd, setShowAdd] = useState(false)
  const [form, setForm] = useState({ platform: 'x', display_name: '', username: '', connection_mode: 'browser' })
  const [toast, setToast] = useState('')

  const showToast = (msg) => { setToast(msg); setTimeout(() => setToast(''), 2500) }
  const load = () => api.getAccounts().then(setAccounts).catch(() => {})
  useEffect(() => { load() }, [])

  const handleAdd = async () => {
    if (!form.display_name.trim()) { showToast('Enter a display name'); return }
    try {
      await api.createAccount(form)
      setShowAdd(false)
      setForm({ platform: 'x', display_name: '', username: '', connection_mode: 'browser' })
      showToast('Account added')
      load()
    } catch (e) { showToast(e.message) }
  }

  const handleDelete = async (id, name) => {
    if (!confirm(`Delete "${name}"? This removes the account and its browser profile.`)) return
    await api.deleteAccount(id)
    showToast('Account deleted')
    load()
  }

  const handleLaunch = async (a) => {
    try {
      await api.launchBrowser(a.id)
      showToast(`Opened ${a.display_name}`)
      load()
    } catch (e) { showToast(e.message) }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Accounts</h1>
          <p className="page-subtitle">{accounts.length} social account{accounts.length !== 1 ? 's' : ''} connected</p>
        </div>
        <button className="btn-primary" onClick={() => setShowAdd(true)}><Plus size={16} /> Add Account</button>
      </div>

      {accounts.length === 0 && (
        <div className="card empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
          <p style={{ fontSize: 15 }}>No accounts yet</p>
          <p>Add your first social media account to start managing your content.</p>
        </div>
      )}

      <div style={{ display: 'grid', gap: 10 }}>
        {accounts.map(a => (
          <div key={a.id} className="card card-flat" style={{ padding: 16 }}>
            <div className="flex-between">
              <div className="flex-gap" style={{ gap: 14 }}>
                <div style={{ width: 44, height: 44, borderRadius: 'var(--radius-sm)', background: 'var(--primary-light)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22 }}>
                  {ICONS[a.platform]}
                </div>
                <div>
                  <div style={{ fontWeight: 600, fontSize: 14 }}>{a.display_name}</div>
                  <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>
                    {PLATFORM_LABELS[a.platform] || a.platform}
                    {a.username ? ` · @${a.username}` : ''}
                    {' · '}
                    {a.connection_mode === 'api' ? '🔑 API Credentials' : '🌐 Browser Session'}
                  </div>
                </div>
              </div>
              <div className="flex-gap">
                {a.connection_mode === 'browser' && (
                  <button className="btn-secondary" onClick={() => handleLaunch(a)} style={{ height: 36, fontSize: 13 }}>
                    <ExternalLink size={13} /> Open
                  </button>
                )}
                <button className="btn-danger" onClick={() => handleDelete(a.id, a.display_name)}>
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {showAdd && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && setShowAdd(false)}>
          <div className="modal-content">
            <h2>Add Account</h2>
            <div className="form-group">
              <label className="form-label">Platform</label>
              <div className="flex-gap">
                {PLATFORMS.map(p => (
                  <button key={p} className={`platform-pill ${form.platform === p ? 'selected' : ''}`}
                    onClick={() => setForm({ ...form, platform: p })}>
                    {ICONS[p]} {PLATFORM_LABELS[p]}
                  </button>
                ))}
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Display Name</label>
              <input value={form.display_name} onChange={e => setForm({ ...form, display_name: e.target.value })}
                placeholder="e.g. My Business Account" autoFocus />
            </div>
            <div className="form-group">
              <label className="form-label">Username (optional)</label>
              <input value={form.username} onChange={e => setForm({ ...form, username: e.target.value })}
                placeholder="@handle" />
            </div>
            <div className="form-group">
              <label className="form-label">Connection Mode</label>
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
              <div style={{ fontSize: 12, color: 'var(--ink-muted)', marginTop: 8 }}>
                {form.connection_mode === 'browser'
                  ? 'Opens the platform in an isolated browser with its own cookies and storage. Best for most users.'
                  : 'Store API keys locally (encrypted) for automated posting. Requires developer credentials.'}
              </div>
            </div>
            <div className="flex-gap" style={{ marginTop: 8 }}>
              <button className="btn-primary" onClick={handleAdd}>Add Account</button>
              <button className="btn-secondary" onClick={() => setShowAdd(false)}>Cancel</button>
            </div>
          </div>
        </div>
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  )
}
