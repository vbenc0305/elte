import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../api';
import { RichText } from '../components/RichText';
import { useSourceViewer } from '../components/SourceDrawer';
import { Badge, Loadable, Notice, PageHeader, Spinner } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { plural } from '../lib/format';
import type { MaterialDetail } from '../types';

interface PageData {
  page: number;
  text: string;
  blocks: Array<{ id: number; block_type: string; title: string; term: string; flagged: number }>;
}

export function MaterialPage() {
  const { id } = useParams();
  const detail = useAsync((s) => api.get<MaterialDetail>(`/materials/${id}`, s), [id]);
  useDocumentTitle(detail.data?.document.filename ?? 'Document');
  const [page, setPage] = useState(1);
  const pageData = useAsync((s) => api.get<PageData>(`/materials/${id}/pages/${page}`, s), [id, page]);
  const { open } = useSourceViewer();

  return (
    <Loadable state={detail} label="Opening the document">
      {(d) => {
        const doc = d.document;
        const flagged = d.blocks.filter((b) => b.flagged);
        return (
          <>
            <PageHeader
              title={doc.filename}
              subtitle={
                <>
                  {plural(d.pages, 'page')} · {plural(d.blocks.length, 'recognised passage')} {doc.is_sample && <Badge tone="warn">Sample material</Badge>}
                </>
              }
              actions={
                <>
                  <a className="btn btn-secondary" href={`/api/materials/${doc.id}/file`}>
                    Download original
                  </a>
                  <Link className="btn btn-ghost" to="/library">
                    Library
                  </Link>
                </>
              }
            />
            {doc.is_sample && <Notice tone="warn" title="Demonstration content">This is a bundled sample lecture, not official course material. Delete it from the library when you start with your own lectures.</Notice>}
            {doc.warnings.map((w, i) => (
              <Notice key={i} tone="warn" title="Import warning">
                {w}
              </Notice>
            ))}
            {d.chapters.length > 0 && (
              <p>
                Generated chapters:{' '}
                {d.chapters.map((c) => (
                  <Link key={c.id} className="chip" to={`/chapters/${c.id}`}>
                    {c.title}
                  </Link>
                ))}
              </p>
            )}

            <div className="grid grid-2-1">
              <section className="card" aria-labelledby="page-h">
                <div className="path-head">
                  <h2 id="page-h">Original text, page {page}</h2>
                  <div className="row">
                    <button className="btn btn-ghost small" onClick={() => setPage(page - 1)} disabled={page <= 1}>
                      ← Previous
                    </button>
                    <span className="muted small">
                      {page} / {d.pages}
                    </span>
                    <button className="btn btn-ghost small" onClick={() => setPage(page + 1)} disabled={page >= d.pages}>
                      Next →
                    </button>
                  </div>
                </div>
                {pageData.loading && !pageData.data && <Spinner />}
                {pageData.error && <p className="form-error">{(pageData.error as Error).message}</p>}
                {pageData.data && (
                  <>
                    <pre className="page-text">{pageData.data.text}</pre>
                    <details>
                      <summary>Rendered preview</summary>
                      <RichText text={pageData.data.text.replace(/<!--[\s\S]*?-->/g, '')} />
                    </details>
                  </>
                )}
              </section>

              <section className="card" aria-labelledby="blocks-h">
                <h2 id="blocks-h">Recognised passages</h2>
                {flagged.length > 0 && <p className="text-warn small">{plural(flagged.length, 'passage')} flagged as unclear or incomplete.</p>}
                <ul className="block-list">
                  {d.blocks.map((b) => (
                    <li key={b.id} className={b.flagged ? 'flagged' : ''}>
                      <button className="linklike" onClick={() => open(b.id)}>
                        <Badge tone="accent">{b.block_type}</Badge> {b.title || b.term || b.preview.slice(0, 50)}
                      </button>
                      <span className="muted small">
                        {b.page_number ? `p.${b.page_number} · ` : ''}
                        {b.topic_title ?? ''}
                      </span>
                      {b.flagged ? <span className="text-warn small"> flagged{b.flag_reason ? `: ${b.flag_reason}` : ''}</span> : null}
                    </li>
                  ))}
                </ul>
              </section>
            </div>
          </>
        );
      }}
    </Loadable>
  );
}
