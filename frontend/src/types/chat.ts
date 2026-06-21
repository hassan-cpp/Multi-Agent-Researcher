export type Role = 'user' | 'assistant'

export interface ChatMessage {
  id: string
  role: Role
  content: string
  sources?: string[]
  pending?: boolean
}

export interface BackendResponse {
  thread_id: string
  type: 'message' | 'clarification'
  content: string
  sources?: string[]
}
