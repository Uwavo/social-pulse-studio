import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Send, Clock, Save, Sparkles, Hash, Image, Trash2, Recycle } from 'lucide-react'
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
  const [toast, setToast] = useState('')
  const [existingPost, setExistingPost] = useState(null)

  const showToast = (msg) => { setToast(msg); setTimeout(() => setToast(''), 2500) }

  useEffect(() => {
    api.getAccounts().then(setAccounts).catch(() => {})
    if (postId) {
      api.getPosts().then(posts => {
        const p = posts.find(x => x.id === postId)
        if (p) {
          setExistingPost(p)
          setContent(p.content)
          setSelectedAccounts(p.account_ids)
          setScheduledAt(p.scheduled_at ? p.scheduled_at.slice(0, 16) : '')
          setEvergreen(p.evergreen)
          setEvergreenDays(p.evergreen_interval_days)
          setMediaFiles(p.media_paths.map(m => ({ filename: m.split('/').pop(), path: m })))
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
    if (!content.trim()) { showToast('Write some content first'); return }
    setSaving(true)
    try {
      const data = {
        account_ids: selectedAccounts,
        content,
        status,
        scheduled_at: scheduledAt || null,
        evergreen,
        evergreen_interval_days: evergreenDays,
      }
      if (postId) {
        await api.updatePost(postId, data)
        showToast('Post updated')
      } else {
        await api.createPost(data)
        showToast('Post saved')
      }
      setTimeout(() => nav('/'), 500)
    } catch (e) { showToast(e.message) }
    setSaving(false)
  }

  const handlePublish = async () => {
    if (!content.trim()) { showToast('Write some content first'); return }
    if (!selectedAccounts.length) { showToast('Select at least one account'); return }
    setSaving(true)
    try {
      let id = postId
      if (!id) {
        const p = await api.createPost({ account_ids: selectedAccounts, content, status: 'draft' })
        id = p.id
      } else {
        await api.updatePost(id, { account_ids: selectedAccounts, content })
      }
      const result = await api.publishPost(id)
      if (result.publish_error) {
        showToast(`Published with notes: ${result.publish_error}`)
      } else {
        showToast('Published successfully!')
      }
      setTimeout(() => nav('/'), 800)
    } catch (e) { showToast(e.message) }
    setSaving(false)
  }

  const handleDelete = async () => {
    if (!postId) return
    if (!confirm('Delete this post?')) return
    await api.deletePost(postId)
    nav('/')
  }

  const handleMedia = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    try {
      const res = await api.uploadMedia(file)
      setMediaFiles(prev => [...prev, res])
      showToast('Media attached')
    } catch (e) { showToast(e.message) }
  }

  const handleHashtags = async () => {
    if (!content.trim()) return
    try {
      const res = await api.getHashtags(content)
      setContent(prev => prev + '\n\n' + res.hashtags.join(' '))
    } catch {}
  }

  const handleAI = async () => {
    if (!content.trim()) return
    try {
      const res = await api.aiEnhance(content, previewPlatform)
      setContent(res.enhanced)
      showToast('Enhanced by AI')
    } catch { showToast('AI helper unavailable (is Ollama running?)') }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">{postId ? 'Edit Post' : 'New Post'}</h1>
          {existingPost && <p className="page-subtitle">Status: {existingPost.status}</p>}
        </div>
        {postId && <button className="btn-danger" onClick={handleDelete}><Trash2 size={15} /> Delete</button>}
      </div>

      <div className="grid-2" style={{ gridTemplateColumns: '1.1fr 0.9fr' }}>
        <div className="flex-col gap-md">
          <div className="card">
            <div className="form-group">
              <label className="form-label">Target Accounts</label>
              <div className="flex-gap">
                {accounts.map(a => (
                  <button key={a.id} className={`platform-pill ${selectedAccounts.includes(a.id) ? 'selected' : ''}`}
                    onClick={() => toggleAccount(a.id)}>
                    {ICONS[a.platform]} {a.display_name}
                  </button>
                ))}
                {accounts.length === 0 && <span style={{ fontSize: 13, color: 'var(--ink-muted)' }}>No accounts — add one first</span>}
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Content</label>
              <textarea value={content} onChange={e => setContent(e.target.value)} placeholder="Write your post..." rows={7}
                style={{ fontSize: 15, lineHeight: 1.7 }} />
              <div className={`char-counter ${isOver ? 'over' : ''}`}>
                {content.length.toLocaleString()} / {charLimit.toLocaleString()} ({previewPlatform})
              </div>
            </div>

            <div className="flex-gap">
              <button className="btn-secondary" onClick={handleHashtags} disabled={!content.trim()}>
                <Hash size={14} /> Hashtags
              </button>
              <button className="btn-secondary" onClick={handleAI} disabled={!content.trim()}>
                <Sparkles size={14} /> AI Enhance
              </button>
              <label className="btn-secondary" style={{ cursor: 'pointer' }}>
                <Image size={14} /> Media
                <input type="file" accept=".jpg,.jpeg,.png,.webp,.gif,.mp4" onChange={handleMedia} style={{ display: 'none' }} />
              </label>
            </div>

            {mediaFiles.length > 0 && (
              <div className="flex-gap" style={{ marginTop: 12 }}>
                {mediaFiles.map((m, i) => (
                  <span key={i} className="badge badge-scheduled">{m.filename}</span>
                ))}
              </div>
            )}
          </div>

          <div className="card">
            <div className="grid-2">
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Schedule Date & Time</label>
                <input type="datetime-local" value={scheduledAt} onChange={e => setScheduledAt(e.target.value)} />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="checkbox-label" style={{ marginBottom: 8 }}>
                  <input type="checkbox" checked={evergreen} onChange={e => setEvergreen(e.target.checked)} />
                  <Recycle size={14} /> Evergreen Recycle
                </label>
                <select value={evergreenDays} onChange={e => setEvergreenDays(+e.target.value)} disabled={!evergreen}>
                  <option value={7}>Every 7 days</option>
                  <option value={14}>Every 14 days</option>
                  <option value={30}>Every 30 days</option>
                </select>
              </div>
            </div>
          </div>

          <div className="flex-gap">
            <button className="btn-primary" onClick={handlePublish}
              disabled={saving || !content.trim() || !selectedAccounts.length}>
              <Send size={15} /> Publish Now
            </button>
            <button className="btn-secondary" onClick={() => handleSave(scheduledAt ? 'scheduled' : 'draft')}
              disabled={saving || !content.trim()}>
              {scheduledAt ? <><Clock size={14} /> Schedule</> : <><Save size={14} /> Save Draft</>}
            </button>
          </div>
        </div>

        <div className="flex-col gap-md">
          <div>
            <label className="form-label">Live Preview</label>
            <div className="flex-gap" style={{ marginBottom: 12 }}>
              {PLATFORMS.map(p => (
                <button key={p} className={`platform-pill ${previewPlatform === p ? 'selected' : ''}`}
                  onClick={() => setPreviewPlatform(p)} style={{ padding: '4px 10px', fontSize: 12 }}>
                  {ICONS[p]}
                </button>
              ))}
            </div>
          </div>

          <div className="preview-card">
            <div className="preview-header">
              <div className="preview-avatar" />
              <div>
                <div style={{ fontWeight: 600, fontSize: 14 }}>
                  {accounts.find(a => selectedAccounts.includes(a.id))?.display_name || 'Your Account'}
                </div>
                <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>
                  @{accounts.find(a => selectedAccounts.includes(a.id))?.username || 'handle'} · {previewPlatform}
                </div>
              </div>
            </div>
            <div style={{ fontSize: 14, whiteSpace: 'pre-wrap', wordBreak: 'break-word', lineHeight: 1.6, minHeight: 60 }}>
              {content ? content.slice(0, LIMITS[previewPlatform] || 5000) : (
                <span style={{ color: 'var(--ink-muted)' }}>Your post preview will appear here as you type...</span>
              )}
            </div>
            {isOver && (
              <div style={{ marginTop: 8, fontSize: 12, color: 'var(--rose)', fontWeight: 500 }}>
                ⚠ {content.length - charLimit} characters over the {previewPlatform} limit
              </div>
            )}
            {mediaFiles.length > 0 && (
              <div style={{ marginTop: 12, padding: 20, background: 'var(--gray-bg)', borderRadius: 'var(--radius-sm)', textAlign: 'center', fontSize: 12, color: 'var(--ink-secondary)' }}>
                📎 {mediaFiles.length} media file{mediaFiles.length > 1 ? 's' : ''} attached
              </div>
            )}
          </div>
        </div>
      </div>

      {toast && <div className="toast">{toast}</div>}
    </div>
  )
}
