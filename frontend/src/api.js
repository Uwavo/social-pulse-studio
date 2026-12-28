const headers = { 'X-Requested-With': 'XMLHttpRequest', 'Content-Type': 'application/json' }

async function request(method, path, body) {
  const opts = { method, headers: { ...headers } }
  if (body) opts.body = JSON.stringify(body)
  if (method === 'GET') delete opts.headers['Content-Type']
  const res = await fetch(path, opts)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  return res.json()
}

export const api = {
  getAccounts: () => request('GET', '/api/accounts'),
  createAccount: (data) => request('POST', '/api/accounts', data),
  updateAccount: (id, data) => request('PUT', `/api/accounts/${id}`, data),
  deleteAccount: (id) => request('DELETE', `/api/accounts/${id}`),
  launchBrowser: (id) => request('POST', `/api/accounts/${id}/launch`),
  closeBrowser: (id) => request('POST', `/api/accounts/${id}/close-browser`),

  getPosts: (params) => {
    const q = new URLSearchParams()
    if (params?.status) q.set('status', params.status)
    if (params?.start) q.set('start', params.start)
    if (params?.end) q.set('end', params.end)
    const qs = q.toString()
    return request('GET', `/api/posts${qs ? '?' + qs : ''}`)
  },
  createPost: (data) => request('POST', '/api/posts', data),
  updatePost: (id, data) => request('PUT', `/api/posts/${id}`, data),
  deletePost: (id) => request('DELETE', `/api/posts/${id}`),
  publishPost: (id) => request('POST', `/api/posts/${id}/publish`),
  markPublished: (id) => request('POST', `/api/posts/${id}/mark-published`),
  stagePost: (id, openFolder = false) => request('POST', `/api/posts/${id}/stage`, { open_folder: openFolder }),
  uploadMedia: async (file) => {
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch('/api/posts/upload', { method: 'POST', headers: { 'X-Requested-With': 'XMLHttpRequest' }, body: fd })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Upload failed' }))
      throw new Error(err.detail || 'Upload failed')
    }
    return res.json()
  },

  getHashtags: (text) => request('GET', `/api/helpers/hashtags?text=${encodeURIComponent(text)}`),
  aiEnhance: (text, platform) => request('POST', '/api/helpers/ai-enhance', { text, platform }),

  getAnalytics: () => request('GET', '/api/analytics/summary'),

  getProfile: () => request('GET', '/api/profile'),
  updateProfile: (data) => request('PUT', '/api/profile', data),
}
