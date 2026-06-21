import type { BackendResponse } from '../types/chat'

const BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? '/api'

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    let detail = `Request failed with status ${res.status}`
    try {
      const data = (await res.json()) as { detail?: string }
      if (data?.detail) detail = data.detail
    } catch {}
    throw new Error(detail)
  }
  return (await res.json()) as T
}

export const api = {
  chat: (thread_id: string, message: string) =>
    post<BackendResponse>('/chat', { thread_id, message }),
  resume: (thread_id: string, response: string) =>
    post<BackendResponse>('/resume', { thread_id, response }),
}
