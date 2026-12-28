import { useState, useEffect } from 'react'
import { Shield, Database, Globe, Keyboard, ExternalLink, Save } from 'lucide-react'
import { api } from '../api'

const TIMEZONES = [
  'Europe/London', 'Europe/Paris', 'Europe/Berlin', 'America/New_York',
  'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'Asia/Tokyo',
  'Asia/Shanghai', 'Australia/Sydney', 'Pacific/Auckland', 'UTC',
]

export default function About() {
  const [profile, setProfile] = useState(null)
  const [form, setForm] = useState({ display_name: '', studio_handle: 'Uwavo', bio: '', timezone: 'Europe/London', default_niche: '' })
  const [stats, setStats] = useState(null)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    api.getProfile().then(data => {
      setProfile(data)
      setStats(data.stats)
      setForm({ display_name: data.display_name, studio_handle: data.studio_handle, bio: data.bio, timezone: data.timezone, default_niche: data.default_niche })
    }).catch(() => {})
  }, [])

  const handleSave = async () => {
    setSaving(true)
    try {
      const updated = await api.updateProfile(form)
      setProfile(p => ({ ...p, ...updated }))
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } finally { setSaving(false) }
  }

  const set = (key) => (e) => setForm(f => ({ ...f, [key]: e.target.value }))

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title"><span className="playfair">About & </span>Profile</h1>
          <p className="page-subtitle">Your workspace identity and app information</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 24 }}>
        <div className="card card-flat" style={{ padding: 24 }}>
          <h3 style={{ margin: '0 0 16px', fontSize: 15, fontWeight: 600 }}>Workspace Profile</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <label style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Display Name
              <input className="input" value={form.display_name} onChange={set('display_name')} maxLength={100} placeholder="Your name" style={{ marginTop: 4 }} />
            </label>
            <label style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Brand / Studio Handle
              <input className="input" value={form.studio_handle} onChange={set('studio_handle')} maxLength={50} placeholder="Uwavo" style={{ marginTop: 4 }} />
            </label>
            <label style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Bio / Tagline
              <textarea className="input" value={form.bio} onChange={set('bio')} maxLength={500} rows={3} placeholder="What you do..." style={{ marginTop: 4, resize: 'vertical' }} />
            </label>
            <label style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Timezone
              <select className="input" value={form.timezone} onChange={set('timezone')} style={{ marginTop: 4 }}>
                {TIMEZONES.map(tz => <option key={tz} value={tz}>{tz}</option>)}
              </select>
            </label>
            <label style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Default Posting Niche
              <input className="input" value={form.default_niche} onChange={set('default_niche')} maxLength={100} placeholder="e.g. Tech, Fitness, Fashion" style={{ marginTop: 4 }} />
            </label>
            <button className="btn-primary" onClick={handleSave} disabled={saving} style={{ marginTop: 8, alignSelf: 'flex-start' }}>
              <Save size={15} /> {saved ? 'Saved!' : saving ? 'Saving...' : 'Save Profile'}
            </button>
          </div>
        </div>

        <div className="card card-flat" style={{ padding: 24 }}>
          <h3 style={{ margin: '0 0 16px', fontSize: 15, fontWeight: 600 }}>Workspace Stats</h3>
          {stats ? (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              {[
                { label: 'Connected Accounts', value: stats.connected_accounts, color: 'var(--lavender)' },
                { label: 'Scheduled Posts', value: stats.scheduled_posts, color: 'var(--amber)' },
                { label: 'Published', value: stats.published_posts, color: 'var(--mint)' },
                { label: 'Evergreen Queue', value: stats.evergreen_queue, color: 'var(--lavender)' },
              ].map(s => (
                <div key={s.label} className="card card-flat stat-card" style={{ textAlign: 'center', padding: 16 }}>
                  <div className="stat-number" style={{ color: s.color, fontSize: 28 }}>{s.value}</div>
                  <div className="stat-label">{s.label}</div>
                </div>
              ))}
              <div className="card card-flat" style={{ gridColumn: '1 / -1', padding: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
                <Database size={15} style={{ color: 'var(--mint)' }} />
                <span style={{ fontSize: 13 }}>{stats.storage}</span>
              </div>
            </div>
          ) : <p style={{ color: 'var(--ink-muted)' }}>Loading...</p>}
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        <div className="card card-flat" style={{ padding: 24 }}>
          <h3 style={{ margin: '0 0 12px', fontSize: 15, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Shield size={16} style={{ color: 'var(--lavender)' }} /> Security & Privacy
          </h3>
          <ul style={{ margin: 0, padding: '0 0 0 18px', fontSize: 13, lineHeight: 1.8, color: 'var(--ink-muted)' }}>
            <li>Bound to <code>127.0.0.1</code> — never exposed to LAN</li>
            <li>Fernet-encrypted API credentials (<code>0o600</code> file perms)</li>
            <li>Path traversal protection on all file serving</li>
            <li>Chunked upload limits (50 MB max, streamed)</li>
            <li>Per-account isolated Chrome/Edge profiles</li>
            <li>CSRF protection on all state-changing endpoints</li>
            <li>Zero cloud telemetry — 100% local</li>
          </ul>
        </div>

        <div className="card card-flat" style={{ padding: 24 }}>
          <h3 style={{ margin: '0 0 12px', fontSize: 15, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Globe size={16} style={{ color: 'var(--lavender)' }} /> About SocialPulse Studio
          </h3>
          <div style={{ fontSize: 13, lineHeight: 1.8, color: 'var(--ink-muted)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}><span>Version</span><strong style={{ color: 'var(--ink)' }}>v1.0.0</strong></div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}><span>Stack</span><strong style={{ color: 'var(--ink)' }}>FastAPI + React + SQLite WAL</strong></div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}><span>Scheduler</span><strong style={{ color: 'var(--ink)' }}>APScheduler (30s interval)</strong></div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}><span>Browser Engine</span><strong style={{ color: 'var(--ink)' }}>Chrome / Edge (real install)</strong></div>
          </div>
          <div style={{ marginTop: 12 }}>
            <h4 style={{ margin: '0 0 6px', fontSize: 13, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6 }}>
              <Keyboard size={14} /> Quick Tips
            </h4>
            <ul style={{ margin: 0, padding: '0 0 0 18px', fontSize: 12, lineHeight: 1.8, color: 'var(--ink-muted)' }}>
              <li>Use <strong>Compose</strong> to target multiple accounts in one post</li>
              <li>Flag posts as <strong>Evergreen</strong> to auto-requeue your best content</li>
              <li>Open <strong>Workspace</strong> to launch isolated browser sessions</li>
              <li>Set your <strong>Default Niche</strong> above for smarter AI suggestions</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
