interface Props {
  question: string
}

export function ClarificationPrompt({ question }: Props) {
  return (
    <div className="mt-3 flex items-start gap-3 rounded-lg border border-ink-800 bg-ink-900/50 px-4 py-3">
      <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-amber-500/40 bg-amber-500/10 text-[11px] font-semibold text-amber-300">
        ?
      </div>
      <div className="flex-1">
        <div className="text-[10px] font-semibold uppercase tracking-wider text-amber-300/90">
          Clarification needed
        </div>
        <div className="mt-1 text-sm text-zinc-200">{question}</div>
        <div className="mt-1.5 text-[11px] text-zinc-500">
          Answer below — the workflow resumes automatically.
        </div>
      </div>
    </div>
  )
}
