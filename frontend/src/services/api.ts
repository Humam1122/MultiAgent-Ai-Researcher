const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function startResearch(topic: string) {
  const res = await fetch(`${API_BASE}/api/research`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic })
  })
  
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function streamResearch(topic: string) {
  // For future streaming implementation
  const res = await fetch(`${API_BASE}/api/research/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic })
  })
  return res
}