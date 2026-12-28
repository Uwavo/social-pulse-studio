import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { ExternalLink, X, Copy, Shield, Plus, CheckCircle, Zap, Lock } from 'lucide-react'
import { api } from '../api'

const ICONS = { x: '𝕏', instagram: '📷', tiktok: '♪', linkedin: '💼', facebook: 'f', youtube: '▶', threads: '@', bluesky: '🦋' }

export default function Workspace() {
  const [accounts, setAccounts] = useState([])
  const [toast, setToast] = useState('')
  const [launching, setLaunching] = useState(null)

  const load = () => api.getAccounts().then(setAccounts).catch(() => {})
  useEffect(() => { load(); const iv = setInterval(load, 5000); return () => clearInterval(iv) }, [])

  const showToast = (msg) => { setToast(msg); setTimeout(() => setToast(''), 2500) }

  const handleLaunch = async (acct) => {
    setLaunching(acct.id)
    try {
      const res = await api.launchBrowser(acct.id)
      if (res.status === 'error') {
        showToast(res.error || 'Failed to launch')
      } else {
        const mode = res.mode === 'fast_tab' ? 'fast tab' : 'isolated browser'
        showToast(`Opened ${acct.display_name} in ${mode}`)
      }
      load()
    } catch (e) { showToast(e.message) }
    setLaunching(null)
  }

  const handleClose = async (acct) => {
    try {
      await api.closeBrowser(acct.id)
      showToast(`Closed ${acct.display_name}`)
      load()
    } catch (e) { showToast(e.message) }
  }

  const handleToggleMode = async (acct) => {
    const newMode = (acct.launch_mode || 'isolated') === 'isolated' ? 'fast_tab' : 'isolated'
    try {
      await api.updateAccount(acct.id, { launch_mode: newMode })
      showToast(`${acct.display_name} → ${newMode === 'fast_tab' ? 'Fast Tab' : 'Isolated Sandbox'}`)
      load()
    } catch (e) { showToast(e.message) }
  }

  const handleCopyCaption = async () => {
    const posts = await api.getPosts({ status: 'draft' }).catch(() => [])
    const latest = posts[0]
    if (!latest) { showToast('No draft to copy'); return }
    try {
      await navigator.clipboard.writeText(latest.content)
      showToast('Latest draft copied to clipboard!')
    } catch { showToast('Could not copy — check clipboard permissions') }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Workspace</h1>
          <p className="page-subtitle">Open isolated social account sessions with full privacy</p>
        </div>
        <Link to="/accounts"><button className="btn-secondary"><Plus size={15} /> Add Account</button></Link>
      </div>

      <div className="card" style={{ padding: 16, marginBottom: 20, display: 'flex', alignItems: 'center', gap: 12, background: 'var(--primary-light)', border: '1px solid var(--primary)', borderColor: 'rgba(108,92,231,0.2)' }}>
        <Shield size={18} style={{ color: 'var(--primary)', flexShrink: 0 }} />
        <div style={{ fontSize: 13, color: 'var(--primary)' }}>
          <strong>Two Launch Modes</strong> — <Zap size={12} style={{ display: 'inline' }} /> Fast Tab opens instantly in your default browser. <Lock size={12} style={{ display: 'inline' }} /> Isolated Sandbox runs a separate Chrome profile with full cookie isolation.
        </div>
      </div>

      {accounts.length === 0 ? (
        <div className="card empty-state">
          <p style={{ fontSize: 15 }}>No accounts yet</p>
          <p>Add social accounts in the <Link to="/accounts" style={{ color: 'var(--primary)' }}>Accounts</Link> page to start using the workspace.</p>
        </div>
      ) : (
        <>
          <div className="workspace-bar">
            <span style={{ fontSize: 12, fontWeight: 600, color: 'var(--ink-muted)', marginRight: 4 }}>ACCOUNTS</span>
            {accounts.map(a => (
              <div key={a.id} className={`workspace-tab ${a.browser_open ? 'open' : ''}`} onClick={() => a.browser_open ? handleClose(a) : handleLaunch(a)}>
                <span>{ICONS[a.platform]}</span>
                <span>{a.display_name}</span>
                {a.browser_open && <CheckCircle size={13} />}
              </div>
            ))}
            <button className="btn-ghost" onClick={handleCopyCaption} style={{ marginLeft: 'auto' }}>
              <Copy size={14} /> Copy Draft
            </button>
          </div>

          <div style={{ display: 'grid', gap: 12 }}>
            {accounts.map(a => (
              <div key={a.id} className="card card-flat" style={{ padding: 16 }}>
                <div className="flex-between">
                  <div className="flex-gap">
                    <span style={{ fontSize: 28, lineHeight: 1 }}>{ICONS[a.platform]}</span>
                    <div>
                      <div style={{ fontWeight: 600, fontSize: 14 }}>{a.display_name}</div>
                      <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>
                        {a.platform} · {a.connection_mode === 'api' ? '🔑 API' : '🌐 Browser'}
                        {a.username ? ` · @${a.username}` : ''}
                      </div>
                    </div>
                  </div>
                  <div className="flex-gap">
                    <button
                      className="btn-ghost"
                      onClick={() => handleToggleMode(a)}
                      title={a.launch_mode === 'isolated' ? 'Switch to Fast Tab' : 'Switch to Isolated Sandbox'}
                      style={{ height: 36, fontSize: 12, padding: '0 10px', borderRadius: 'var(--radius-xs)', background: a.launch_mode === 'isolated' ? 'var(--amber-bg, #fef3c7)' : 'var(--mint-bg)', color: a.launch_mode === 'isolated' ? 'var(--amber-text, #92400e)' : 'var(--mint-text)' }}
                    >
                      {a.launch_mode === 'isolated' ? <><Lock size={12} /> Isolated</> : <><Zap size={12} /> Fast Tab</>}
                    </button>
                    {a.browser_open ? (
                      <button className="btn-secondary" onClick={() => handleClose(a)} style={{ height: 36 }}>
                        <X size={14} /> Close
                      </button>
                    ) : (
                      <button className="btn-primary" onClick={() => handleLaunch(a)}
                        disabled={launching === a.id} style={{ height: 36, fontSize: 13 }}>
                        <ExternalLink size={14} /> {launching === a.id ? 'Opening...' : 'Open'}
                      </button>
                    )}
                  </div>
                </div>
                {a.browser_open && a.launch_mode !== 'fast_tab' && (
                  <div style={{ marginTop: 10, padding: '8px 12px', background: 'var(--mint-bg)', borderRadius: 'var(--radius-xs)', fontSize: 12, color: 'var(--mint-text)', display: 'flex', alignItems: 'center', gap: 6 }}>
                    <CheckCircle size={13} /> Running in isolated sandbox · No cross-account leakage
                  </div>
                )}
              </div>
            ))}
          </div>
        </>
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  )
}
