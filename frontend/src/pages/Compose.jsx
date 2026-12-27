import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Send, Clock, Save, RefreshCw, Sparkles, Hash, Image } from 'lucide-react'
import { api } from '../api'

const PLATFORMS = ['x', 'instagram', 'tiktok', 'linkedin', 'facebook', 'youtube', 'threads', 'bluesky']
const LIMITS = { x: 280, bluesky: 300, instagram: 2200, linkedin: 3000, facebook: 63206, tiktok: 2200, youtube: 5000, threads: 500 }
const ICONS = { x: '𝕏', instagram: '📷', tiktok: '♪', linkedin: '💼', facebook: 'f', youtube: '▶', threads: '@', bluesky: '🦋' }

export default function Compose() {
  const { postId } = useParams()
  const nav = useNavigate()
  const [accounts, setAccounts] = useState([])
  const [selectedAccounts, setSelectedAccounts] = useState([])
  const [content, setContent] = useState('')
  const [scheduledAt, setScheduledAt] = useState('')
  const [evergreen, setEvergreen] = useState(false)
  const [evergreenDays, setEvergreenDays] = useState(7)
  const [previewPlatform, setPreviewPlatform] = useState('x')
  const [mediaFiles, setMediaFiles] = useState([])
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.getAccounts().then(setAccounts).catch(() => {})
    if (postId) {
      api.getPosts().then(posts => {
        const p = posts.find(x => x.id === postId)
        if (p) {
          setContent(p.content)
          setSelectedAccounts(p.account_ids)
          setScheduledAt(p.scheduled_at ? p.scheduled_at.slice(0, 16) : '')
          setEvergreen(p.evergreen)
          setEvergreenDays(p.evergreen_interval_days)
        }
      })
    }
  }, [postId])

  const toggleAccount = (id) => {
    setSelectedAccounts(prev => prev.includes(id) ? prev.filter(a => a !== id) : [...prev, id])
  }

  const charLimit = LIMITS[previewPlatform] || 5000
  const isOver = content.length > charLimit

  const handleSave = async (status) => {
    setSaving(true)
    try {
      const data = {
        account_ids: selectedAccounts, content, status,
        scheduled_at: scheduledAt || null, evergreen, evergreen_interval_days: evergreenDays,
      }
      if (postId) {
        await api.updatePost(postId, data)
      } else {
        await api.createPost(data)
      }
      nav('/')
    } catch (e) { alert(e.message) }
    setSaving(false)
  }

  const handlePublish = async () => {
    setSaving(true)
    try {
      let id = postId
      if (!id) {
        const p = await api.createPost({ account_ids: selectedAccounts, content, status: 'draft' })
        id = p.id
      }
      await api.publishPost(id)
      nav('/')
    } catch (e) { alert(e.message) }
    setSaving(false)
  }

  const handleMedia = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    try {
      const res = await api.uploadMedia(file)
      setMediaFiles(prev => [...prev, res])
    } catch (e) { alert(e.message) }
  }

  const handleHashtags = async () => {
    try {
      const res = await api.getHashtags(content)
      setContent(prev => prev + '\n\n' + res.hashtags.join(' '))
    } catch {}
  }

  const handleAI = async () => {
    try {
      const res = await api.aiEnhance(content, previewPlatform)
      setContent(res.enhanced)
    } catch (e) { alert('AI helper unavailable (is Ollama running?)') }
  }

  const selectedPlatforms = accounts.filter(a => selectedAccounts.includes(a.id)).map(a => a.platform)

  return (
    <div>
      <h1 className="page-title">{postId ? 'Edit Post' : 'Compose Post'}</h1>

      <div className="grid-2">
        <div>
          <div className="card" style={{ marginBottom: 16 }}>
            <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 8, display: 'block' }}>Select Accounts</label>
            <div className="flex-gap">
              {accounts.map(a => (
                <button key={a.id} className={`platform-pill ${selectedAccounts.includes(a.id) ? 'selected' : ''}`}
                  onClick={() => toggleAccount(a.id)}>
                  {ICONS[a.platform]} {a.display_name}
                </button>
              ))}
              {accounts.length === 0 && <span style={{ fontSize: 13, color: 'var(--ink-muted)' }}>No accounts yet — add one in Accounts</span>}
            </div>
          </div>

          <div className="card" style={{ marginBottom: 16 }}>
            <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 8, display: 'block' }}>Post Content</label>
            <textarea value={content} onChange={e => setContent(e.target.value)} placeholder="What's on your mind?" rows={6} />
            <div className={`char-counter ${isOver ? 'over' : ''}`}>
              {content.length} / {charLimit} ({previewPlatform})
            </div>

            <div className="flex-gap" style={{ marginTop: 12 }}>
              <button className="btn-secondary" onClick={handleHashtags}><Hash size={14} /> Hashtags</button>
              <button className="btn-secondary" onClick={handleAI}><Sparkles size={14} /> AI Enhance</button>
              <label className="btn-secondary" style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                <Image size={14} /> Media
                <input type="file" accept=".jpg,.jpeg,.png,.webp,.gif,.mp4" onChange={handleMedia} style={{ display: 'none' }} />
              </label>
            </div>

            {mediaFiles.length > 0 && (
              <div className="flex-gap" style={{ marginTop: 10 }}>
                {mediaFiles.map((m, i) => <span key={i} className="badge badge-scheduled">{m.filename}</span>)}
              </div>
            )}
          </div>

          <div className="card" style={{ marginBottom: 16 }}>
            <div className="grid-2">
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>Schedule</label>
                <input type="datetime-local" value={scheduledAt} onChange={e => setScheduledAt(e.target.value)} />
              </div>
              <div>
                <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 6, display: 'block' }}>
                  <input type="checkbox" checked={evergreen} onChange={e => setEvergreen(e.target.checked)} style={{ width: 'auto', marginRight: 6 }} />
                  Evergreen (recycle every)
                </label>
                <select value={evergreenDays} onChange={e => setEvergreenDays(+e.target.value)} disabled={!evergreen}>
                  <option value={7}>7 days</option>
                  <option value={14}>14 days</option>
                  <option value={30}>30 days</option>
                </select>
              </div>
            </div>
          </div>

          <div className="flex-gap">
            <button className="btn-primary" onClick={handlePublish} disabled={saving || !content || !selectedAccounts.length}>
              <Send size={14} style={{ marginRight: 6, verticalAlign: -2 }} /> Publish Now
            </button>
            <button className="btn-secondary" onClick={() => handleSave(scheduledAt ? 'scheduled' : 'draft')} disabled={saving || !content}>
              {scheduledAt ? <><Clock size={14} /> Schedule</> : <><Save size={14} /> Save Draft</>}
            </button>
          </div>
        </div>

        <div>
          <div style={{ marginBottom: 12 }}>
            <label style={{ fontSize: 13, fontWeight: 600, marginBottom: 8, display: 'block' }}>Live Preview</label>
            <div className="flex-gap">
              {PLATFORMS.map(p => (
                <button key={p} className={`platform-pill ${previewPlatform === p ? 'selected' : ''}`}
                  onClick={() => setPreviewPlatform(p)}>
                  {ICONS[p]} {p}
                </button>
              ))}
            </div>
          </div>

          <div className="preview-card">
            <div className="preview-header">
              <div className="preview-avatar" />
              <div>
                <div style={{ fontWeight: 600, fontSize: 14 }}>Your Name</div>
                <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>@handle · {previewPlatform}</div>
              </div>
            </div>
            <div style={{ fontSize: 14, whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
              {content ? content.slice(0, LIMITS[previewPlatform] || 5000) : <span style={{ color: 'var(--ink-muted)' }}>Your post preview will appear here...</span>}
            </div>
            {mediaFiles.length > 0 && (
              <div style={{ marginTop: 12, padding: 24, background: 'var(--gray-light)', borderRadius: 12, textAlign: 'center', fontSize: 13, color: 'var(--ink-muted)' }}>
                {mediaFiles.length} media file(s) attached
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
