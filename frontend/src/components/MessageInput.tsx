import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
  type KeyboardEvent,
} from 'react'

interface Props {
  onSend: (text: string) => void
  disabled: boolean
  placeholder?: string
}

const MAX_HEIGHT_PX = 200

export function MessageInput({ onSend, disabled, placeholder }: Props) {
  const [text, setText] = useState('')
  const ref = useRef<HTMLTextAreaElement | null>(null)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, MAX_HEIGHT_PX) + 'px'
  }, [text])

  const submit = (e?: FormEvent) => {
    e?.preventDefault()
    const value = text.trim()
    if (!value || disabled) return
    onSend(value)
    setText('')
  }

  const onKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  const canSend = !disabled && text.trim().length > 0

  return (
    <form
      onSubmit={submit}
      className="group relative overflow-hidden rounded-2xl border border-ink-800 bg-ink-900/60 transition focus-within:border-zinc-600 focus-within:bg-ink-900"
    >
      <textarea
        ref={ref}
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={onKey}
        rows={1}
        disabled={disabled}
        placeholder={placeholder ?? 'Ask about any company…'}
        className="block w-full resize-none bg-transparent px-4 pb-3 pr-14 pt-3.5 text-sm text-white placeholder:text-zinc-600 focus:outline-none disabled:opacity-50"
      />

      <button
        type="submit"
        disabled={!canSend}
        aria-label="Send message"
        className={`absolute bottom-2.5 right-2.5 flex h-8 w-8 items-center justify-center rounded-lg transition ${
          canSend
            ? 'bg-white text-black hover:bg-zinc-200'
            : 'bg-ink-800 text-zinc-600'
        }`}
      >
        <svg
          width="14"
          height="14"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <line x1="12" y1="19" x2="12" y2="5" />
          <polyline points="5 12 12 5 19 12" />
        </svg>
      </button>

      <div className="flex items-center justify-between border-t border-ink-800 px-4 py-1.5 font-mono text-[10px] text-zinc-600">
        <span>
          <kbd className="rounded border border-ink-700 bg-ink-950 px-1 py-px text-[9px] text-zinc-400">
            Enter
          </kbd>{' '}
          send ·{' '}
          <kbd className="rounded border border-ink-700 bg-ink-950 px-1 py-px text-[9px] text-zinc-400">
            Shift
          </kbd>
          +
          <kbd className="rounded border border-ink-700 bg-ink-950 px-1 py-px text-[9px] text-zinc-400">
            Enter
          </kbd>{' '}
          newline
        </span>
        <span>{text.length}</span>
      </div>
    </form>
  )
}
