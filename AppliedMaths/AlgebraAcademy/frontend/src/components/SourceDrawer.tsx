import { createContext, ReactNode, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { useToasts } from '../state';
import type { SourceBlock, SourceRef } from '../types';
import { RichText } from './RichText';
import { Spinner } from './ui';

interface Ctx {
  open: (blockId: number) => void;
}
const SourceContext = createContext<Ctx>({ open: () => undefined });

export function useSourceViewer(): Ctx {
  return useContext(SourceContext);
}

/** Provides a side panel that shows an original lecture passage together with its full page. */
export function SourceProvider({ children }: { children: ReactNode }) {
  const [blockId, setBlockId] = useState<number | null>(null);
  const open = useCallback((id: number) => setBlockId(id), []);
  return (
    <SourceContext.Provider value={{ open }}>
      {children}
      {blockId !== null && <SourceDrawer blockId={blockId} onClose={() => setBlockId(null)} />}
    </SourceContext.Provider>
  );
}

function SourceDrawer({ blockId, onClose }: { blockId: number; onClose: () => void }) {
  const [data, setData] = useState<SourceBlock | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const { push } = useToasts();
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    setData(null);
    setError(null);
    api
      .get<SourceBlock>(`/sources/blocks/${blockId}`)
      .then(setData)
      .catch((e) => setError(errorMessage(e)));
  }, [blockId]);

  useEffect(() => {
    closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  const toggleFlag = async () => {
    if (!data) return;
    setBusy(true);
    try {
      const flagged = !data.block.flagged;
      const r = await api.patch<{ flagged: boolean; flag_reason: string }>(`/sources/blocks/${blockId}`, { flagged, reason });
      setData({ ...data, block: { ...data.block, flagged: r.flagged ? 1 : 0, flag_reason: r.flag_reason } });
      push({ kind: 'info', title: r.flagged ? 'Passage flagged' : 'Flag removed', detail: r.flagged ? 'It is marked as unclear or incomplete in your lessons.' : undefined });
    } catch (e) {
      push({ kind: 'error', title: 'Could not update the flag', detail: errorMessage(e) });
    } finally {
      setBusy(false);
    }
  };

  const b = data?.block;
  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <aside className="drawer" role="dialog" aria-modal="true" aria-label="Original lecture source" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-head">
          <div>
            <span className="eyebrow">Original source</span>
            <h2>{b ? `${b.filename}${b.page_number ? ` · page ${b.page_number}` : ''}` : 'Source'}</h2>
          </div>
          <button ref={closeRef} className="btn btn-ghost" onClick={onClose} aria-label="Close source panel">
            Close
          </button>
        </div>
        {error && <p className="state-error">{error}</p>}
        {!data && !error && <Spinner />}
        {b && (
          <div className="drawer-body">
            <p className="muted small">{b.section}</p>
            <div className="source-quote">
              <span className="eyebrow">
                {b.block_type}
                {b.number ? ` ${b.number}` : ''}
                {b.title ? ` · ${b.title}` : ''}
              </span>
              <RichText text={b.body} />
            </div>
            {b.flagged ? <p className="notice notice-warn">Flagged: {b.flag_reason}</p> : null}
            <div className="row">
              {!b.flagged && (
                <input value={reason} onChange={(e) => setReason(e.target.value)} placeholder="What is unclear? (optional)" maxLength={300} aria-label="Reason for flagging" />
              )}
              <button className="btn btn-secondary" onClick={toggleFlag} disabled={busy}>
                {b.flagged ? 'Remove flag' : 'Flag as unclear or incomplete'}
              </button>
            </div>
            {data.page && (
              <details>
                <summary>Show the whole page {data.page.page_number}</summary>
                <pre className="page-text">{data.page.text}</pre>
              </details>
            )}
          </div>
        )}
      </aside>
    </div>
  );
}

/** Compact "source" chip that opens the viewer (or just shows the label when no block is linked). */
export function SourceChip({ reference }: { reference: SourceRef | null | undefined }) {
  const { open } = useSourceViewer();
  if (!reference) return null;
  if (!reference.block_id) return <span className="chip">{reference.label}</span>;
  return (
    <button className="chip chip-button" onClick={() => open(reference.block_id!)} title="Inspect the original lecture passage">
      Source: {reference.label}
    </button>
  );
}

export function DocLink({ id, children }: { id: number; children: ReactNode }) {
  return <Link to={`/library/${id}`}>{children}</Link>;
}
