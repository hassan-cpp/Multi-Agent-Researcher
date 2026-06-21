import { useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import type { ChatMessage } from '../types/chat'

interface Props {
  messages: ChatMessage[]
  onSuggestion: (text: string) => void
}

const SUGGESTIONS = [
  'Research OpenAI',
  "Tell me about Stripe's leadership",
  'What does Anthropic do?',
  'Research SpaceX recent developments',
]

export function MessageList({ messages, onSuggestion }: Props) {
  const endRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (messages.length === 0) {
    return <EmptyState onPick={onSuggestion} />
  }

  return (
    <div className="space-y-7">
      {messages.map((m) => (
        <MessageRow key={m.id} message={m} />
      ))}
      <div ref={endRef} />
    </div>
  )
}

function EmptyState({ onPick }: { onPick: (s: string) => void }) {
  return (
    <div className="flex h-[60vh] flex-col items-center justify-center text-center">
      <div className="mb-5 flex h-10 w-10 items-center justify-center rounded-lg border border-ink-700 bg-ink-900">
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="white"
          strokeWidth="1.75"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <circle cx="11" cy="11" r="7" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
      </div>
      <h2 className="text-lg font-semibold tracking-tight">
        What do you want to research?
      </h2>
      <p className="mt-2 max-w-md text-sm text-zinc-500">
        Ask about any company. The assistant searches the web, validates
        coverage, and writes a structured brief.
      </p>

      <div className="mt-7 grid w-full max-w-xl grid-cols-1 gap-2 sm:grid-cols-2">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            onClick={() => onPick(s)}
            className="group flex items-center justify-between rounded-lg border border-ink-800 bg-ink-950 px-4 py-3 text-left text-sm text-zinc-300 transition hover:border-ink-700 hover:bg-ink-900"
          >
            <span className="truncate">{s}</span>
            <span className="ml-3 text-zinc-600 transition group-hover:text-white">
              →
            </span>
          </button>
        ))}
      </div>
    </div>
  )
}

function MessageRow({ message }: { message: ChatMessage }) {
  if (message.role === 'user') {
    return (
      <div className="flex justify-end">
        <div className="max-w-[80%] rounded-2xl rounded-br-md bg-white px-4 py-2.5 text-sm font-medium text-black">
          {message.content}
        </div>
      </div>
    )
  }

  return (
    <div className="flex gap-3">
      <Avatar pending={message.pending} />
      <div className="min-w-0 flex-1">
        <div className="mb-1.5 flex items-center gap-2">
          <span className="text-xs font-medium text-zinc-300">Assistant</span>
          {message.pending && (
            <span className="rounded-sm bg-amber-500/10 px-1.5 py-px text-[10px] font-medium uppercase tracking-wider text-amber-300">
              clarifying
            </span>
          )}
        </div>
        <div className="md">
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>
        {message.sources && message.sources.length > 0 && (
          <SourceChips sources={message.sources} />
        )}
      </div>
    </div>
  )
}

function Avatar({ pending }: { pending?: boolean }) {
  return (
    <div
      className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-md border font-mono text-[10px] ${
        pending
          ? 'border-amber-500/40 bg-amber-500/5 text-amber-300'
          : 'border-ink-700 bg-ink-900 text-zinc-400'
      }`}
    >
      RA
    </div>
  )
}

function SourceChips({ sources }: { sources: string[] }) {
  const hostOf = (s: string) => {
    try {
      return new URL(s).hostname.replace(/^www\./, '')
    } catch {
      return s
    }
  }
  return (
    <div className="mt-4 flex flex-wrap gap-1.5">
      {sources.slice(0, 8).map((s, i) => (
        <a
          key={i}
          href={s}
          target="_blank"
          rel="noreferrer"
          className="group flex items-center gap-1.5 rounded-md border border-ink-800 bg-ink-950 px-2.5 py-1 font-mono text-[11px] text-zinc-400 transition hover:border-ink-700 hover:bg-ink-900 hover:text-white"
        >
          <span className="text-zinc-600 group-hover:text-zinc-400">
            {String(i + 1).padStart(2, '0')}
          </span>
          <span className="truncate max-w-[200px]">{hostOf(s)}</span>
        </a>
      ))}
    </div>
  )
}
