import { useCallback, useRef, useState } from 'react'
import { api } from '../services/api'
import type { ChatMessage } from '../types/chat'

function uid(): string {
  return Math.random().toString(36).slice(2) + Date.now().toString(36)
}

export interface UseChat {
  messages: ChatMessage[]
  send: (text: string) => Promise<void>
  reset: () => void
  loading: boolean
  error: string | null
  pendingClarification: string | null
  threadId: string
}

export function useChat(): UseChat {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [pendingClarification, setPendingClarification] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const threadId = useRef<string>(uid())

  const reset = useCallback(() => {
    threadId.current = uid()
    setMessages([])
    setPendingClarification(null)
    setError(null)
  }, [])

  const send = useCallback(
    async (text: string) => {
      const trimmed = text.trim()
      if (!trimmed || loading) return
      setError(null)
      setMessages((prev) => [...prev, { id: uid(), role: 'user', content: trimmed }])
      setLoading(true)

      try {
        const wasClarifying = pendingClarification !== null
        const res = wasClarifying
          ? await api.resume(threadId.current, trimmed)
          : await api.chat(threadId.current, trimmed)

        if (res.type === 'clarification') {
          setPendingClarification(res.content)
          setMessages((prev) => [
            ...prev,
            { id: uid(), role: 'assistant', content: res.content, pending: true },
          ])
        } else {
          setPendingClarification(null)
          setMessages((prev) => [
            ...prev,
            {
              id: uid(),
              role: 'assistant',
              content: res.content,
              sources: res.sources,
            },
          ])
        }
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : 'Unknown error')
      } finally {
        setLoading(false)
      }
    },
    [loading, pendingClarification],
  )

  return {
    messages,
    send,
    reset,
    loading,
    error,
    pendingClarification,
    threadId: threadId.current,
  }
}
