/**
 * AICoGOV API client – all REST calls to backend.
 * Base URL is relative so Vite proxy can forward /api to backend.
 */
const BASE = '/api/v1'

async function request(path, options = {}) {
  const url = path.startsWith('http') ? path : `${BASE}${path}`
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  if (res.status === 204) return null
  return res.json()
}

export const strategiesApi = {
  list: () => request('/strategies'),
  get: (id) => request(`/strategies/${id}`),
  create: (data) => request('/strategies', { method: 'POST', body: JSON.stringify(data) }),
  update: (id, data) => request(`/strategies/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  delete: (id) => request(`/strategies/${id}`, { method: 'DELETE' }),
}

export const scenariosApi = {
  list: () => request('/scenarios'),
  get: (id) => request(`/scenarios/${id}`),
  create: (data) => request('/scenarios', { method: 'POST', body: JSON.stringify(data) }),
  update: (id, data) => request(`/scenarios/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  delete: (id) => request(`/scenarios/${id}`, { method: 'DELETE' }),
}

export const analysisApi = {
  gameTheory: (body) => request('/analysis/game-theory', { method: 'POST', body: JSON.stringify(body) }),
  mcdm: (body) => request('/analysis/mcdm', { method: 'POST', body: JSON.stringify(body) }),
  optimization: (body) => request('/analysis/optimization', { method: 'POST', body: JSON.stringify(body) }),
  full: (body) => request('/analysis/full', { method: 'POST', body: JSON.stringify(body) }),
  sensitivity: (body) => request('/analysis/sensitivity', { method: 'POST', body: JSON.stringify(body) }),
}

export const explainabilityApi = {
  groq: (body) => request('/explainability/groq', { method: 'POST', body: JSON.stringify(body) }),
}

export const auditApi = {
  list: (limit = 100) => request(`/audit/logs?limit=${limit}`),
  get: (id) => request(`/audit/logs/${id}`),
}
