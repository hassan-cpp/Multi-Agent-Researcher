export function LoadingIndicator() {
  return (
    <div className="flex items-center gap-3 py-3">
      <div className="flex h-7 w-7 items-center justify-center rounded-md border border-ink-700 bg-ink-900 font-mono text-[10px] text-zinc-400">
        RA
      </div>
      <div className="flex items-end gap-1">
        <Dot delay="0s" />
        <Dot delay="0.2s" />
        <Dot delay="0.4s" />
      </div>
      <span className="font-mono text-[11px] uppercase tracking-wider text-zinc-500">
        researching
      </span>
    </div>
  )
}

function Dot({ delay }: { delay: string }) {
  return (
    <span
      className="h-1.5 w-1.5 rounded-full bg-zinc-400 animate-dot-pulse"
      style={{ animationDelay: delay }}
    />
  )
}
