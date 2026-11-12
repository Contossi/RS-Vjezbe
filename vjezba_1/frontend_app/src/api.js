// URL backenda se postavlja kroz VITE_API_URL u trenutku builda (lokalno .env.development, na Renderu environment varijabla)
const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:3000').replace(/\/$/, '')
const PODACI_URL = `${import.meta.env.BASE_URL}podaci.json`

async function request(path) {
  const res = await fetch(`${API_URL}${path}`)
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.error || `HTTP ${res.status}`)
  }
  return res.json()
}

async function loadGroup(key) {
  const res = await fetch(PODACI_URL, { cache: 'no-cache' })
  if (!res.ok) throw new Error(`podaci.json: HTTP ${res.status}`)
  const podaci = await res.json()
  if (!Array.isArray(podaci[key])) throw new Error(`podaci.json ne sadrzi "${key}"`)
  return podaci[key]
}

export const api = {
  url: API_URL,
  health: () => request('/api/health'),
  getProducts: () => loadGroup('proizvodi'),
  getReviews: () => loadGroup('recenzije'),
  getShipping: () => loadGroup('dostava')
}
