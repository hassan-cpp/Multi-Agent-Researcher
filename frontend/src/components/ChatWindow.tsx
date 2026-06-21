import { useChat } from '../hooks/useChat'
import { ClarificationPrompt } from './ClarificationPrompt'
import { LoadingIndicator } from './LoadingIndicator'
import { MessageInput } from './MessageInput'
import { MessageList } from './MessageList'

export function ChatWindow() {
  const {
    messages,
    send,
    loading,
    error,
    pendingClarification,
    reset,
    threadId,
  } = useChat()

  return (
    <div className="flex h-screen flex-col bg-ink-950">
      <Header threadId={threadId} onReset={reset} />

      <main className="relative flex flex-1 flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto">
          <div className="mx-auto w-full max-w-3xl px-5 py-8 sm:px-8">
            <MessageList messages={messages} onSuggestion={send} />
          </div>
        </div>

        <div className="border-t border-ink-800 bg-ink-950">
          <div className="mx-auto w-full max-w-3xl px-5 sm:px-8">
            {error && (
              <div className="mt-3 rounded-md border border-red-900/60 bg-red-950/30 px-3 py-2 text-sm text-red-300">
                {error}
              </div>
            )}
            {pendingClarification && (
              <ClarificationPrompt question={pendingClarification} />
            )}
            {loading && <LoadingIndicator />}
            <div className="py-4">
              <MessageInput
                onSend={send}
                disabled={loading}
                placeholder={
                  pendingClarification
                    ? 'Answer the clarification…'
                    : 'Ask about any company or business…'
                }
              />
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

function Header({ threadId, onReset }: { threadId: string; onReset: () => void }) {
  return (
    <header className="border-b border-ink-800 bg-ink-950/80 backdrop-blur">
      <div className="mx-auto flex w-full max-w-3xl items-center justify-between px-5 py-3 sm:px-8">
        <div className="flex items-center gap-3">
          <div className="flex h-7 w-7 items-center justify-center rounded-md border border-ink-700 bg-ink-900">
            <Logo />
          </div>
          <div className="flex flex-col leading-tight">
            <span className="text-sm font-semibold tracking-tight">
              Research Assistant
            </span>
            <span className="text-[11px] text-zinc-500">
              Multi-agent · LangGraph
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden items-center gap-2 font-mono text-[11px] text-zinc-500 sm:flex">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            <span>thread {threadId.slice(0, 8)}</span>
          </div>
          <button
            onClick={onReset}
            className="rounded-md border border-ink-800 px-3 py-1.5 text-xs text-zinc-300 transition hover:border-ink-700 hover:bg-ink-900"
          >
            New chat
          </button>
        </div>
      </div>
    </header>
  )
}

function Logo() {
  return (
    <svg
      width="14"
      height="14"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="text-white"
    >
      <circle cx="11" cy="11" r="7" />
      <line x1="21" y1="21" x2="16.65" y2="16.65" />
    </svg>
  )
}
