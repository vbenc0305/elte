import React, { useEffect, useRef, useState } from 'react'

export function useReveal() {
  const ref = useRef(null)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    if (typeof IntersectionObserver === 'undefined') {
      el.classList.add('in')
      return
    }
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          el.classList.add('in')
          io.disconnect()
        }
      },
      { threshold: 0.08 },
    )
    io.observe(el)
    return () => io.disconnect()
  }, [])
  return ref
}

export function Section({ id, num, emoji, title, tagline, children }) {
  const ref = useReveal()
  return (
    <section id={id} ref={ref} className="section reveal">
      <header className="section-head">
        <div className="section-badge">
          <span className="section-emoji">{emoji}</span>
          <span className="section-num">{num}</span>
        </div>
        <div>
          <h2>{title}</h2>
          <p className="tagline">{tagline}</p>
        </div>
      </header>
      {children}
    </section>
  )
}

export function Callout({ kind = 'tip', title, children }) {
  const icon = { tip: '💡', warn: '⚠️', fun: '🎈', story: '📰' }[kind]
  return (
    <aside className={`callout ${kind}`}>
      <div className="callout-icon">{icon}</div>
      <div>
        {title && <strong>{title}</strong>}
        <div>{children}</div>
      </div>
    </aside>
  )
}

export function Tabs({ tabs, active, onChange }) {
  return (
    <div className="tabs" role="tablist">
      {tabs.map((t) => (
        <button
          key={t.id}
          role="tab"
          aria-selected={active === t.id}
          className={`tab ${active === t.id ? 'on' : ''}`}
          onClick={() => onChange(t.id)}
        >
          <span>{t.emoji}</span> {t.label}
        </button>
      ))}
    </div>
  )
}

export function Mono({ children, className = '' }) {
  return <code className={`mono ${className}`}>{children}</code>
}

export function CopyChip({ text, onCopy }) {
  const [ok, setOk] = useState(false)
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
    } catch {
      /* clipboard may be blocked – still celebrate */
    }
    setOk(true)
    onCopy?.()
    setTimeout(() => setOk(false), 1200)
  }
  return (
    <button className={`copy ${ok ? 'ok' : ''}`} onClick={copy} title="Click to copy">
      {ok ? '✓ copied' : '⧉ copy'}
    </button>
  )
}
