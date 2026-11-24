import { Link, useParams } from 'react-router-dom';
import { api } from '../api';
import { MasteryBar } from '../components/Charts';
import { RichText } from '../components/RichText';
import { ConceptHints } from '../components/Tracks';
import { EmptyState, Loadable, MasteryBadge, PageHeader, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { pct, TRACK_LABEL, weekLabel } from '../lib/format';
import { TRACK_IDS } from '../types';
import type { ConceptAggregate, ConceptDetail, ConceptEntry, DependencyAlerts, TrackId } from '../types';

function TrackLine({ track, agg }: { track: TrackId; agg: ConceptAggregate }) {
  return (
    <div className={`track-${track}`}>
      <TrackBadge track={track} short />
      {agg.topic_count === 0 ? (
        <p className="muted small">Not covered here.</p>
      ) : (
        <>
          <p className="small">
            {agg.weeks.length > 0 ? agg.weeks.map((w) => weekLabel(w)).join(', ') : 'Unassigned week'}
            {agg.mastery === null ? ' · not practised yet' : ` · mastery ${pct(agg.mastery)}`}
          </p>
          {agg.mastery !== null && (
            <>
              <MasteryBar value={agg.mastery} label={`Mastery in the ${TRACK_LABEL[track]}`} /> <MasteryBadge label={agg.label} />
            </>
          )}
        </>
      )}
    </div>
  );
}

/** Overview of the shared concept mastery layer: every concept with its mastery in each track. */
export function ConceptsPage() {
  useDocumentTitle('Concepts');
  const data = useAsync((s) => api.get<{ concepts: ConceptEntry[]; alerts: DependencyAlerts }>('/concepts', s), []);
  return (
    <>
      <PageHeader
        title="Concepts"
        subtitle="The same mathematical idea often returns in later weeks. Here you see how each concept is going in both tracks. Mastery informs your recommendations – it never completes a chapter for you."
      />
      <Loadable state={data} label="Loading concepts">
        {(d) =>
          d.concepts.length === 0 ? (
            <EmptyState title="No concepts recognised yet">Import lecture material and practise a few exercises. Concepts such as vector spaces, determinants or eigenvalues appear here automatically.</EmptyState>
          ) : (
            <div className="stack">
              <ConceptHints alerts={d.alerts.alerts} headStarts={d.alerts.head_starts} />
              <div className="concept-grid">
                {d.concepts.map((c) => (
                  <section key={c.id} className="card concept-card" aria-labelledby={`c-${c.id}`}>
                    <h3 id={`c-${c.id}`}>
                      <Link to={`/concepts/${c.id}`}>{c.label}</Link>
                    </h3>
                    {c.shared && <p className="small muted">Appears in both tracks</p>}
                    <div className="concept-tracks">
                      {TRACK_IDS.map((t) => (
                        <TrackLine key={t} track={t} agg={c.tracks[t]} />
                      ))}
                    </div>
                  </section>
                ))}
              </div>
            </div>
          )
        }
      </Loadable>
    </>
  );
}

export function ConceptPage() {
  const { id } = useParams();
  const data = useAsync((s) => api.get<ConceptDetail>(`/concepts/${id}`, s), [id]);
  useDocumentTitle(data.data ? data.data.label : 'Concept');
  return (
    <>
      <p>
        <Link to="/concepts">← All concepts</Link>
      </p>
      <Loadable state={data} label="Loading concept">
        {(c) => (
          <>
            <PageHeader title={c.label} subtitle={c.related_note ?? undefined} />
            <div className="card">
              <h2>Mastery in each track</h2>
              <div className="concept-tracks">
                {TRACK_IDS.map((t) => (
                  <TrackLine key={t} track={t} agg={c.tracks[t]} />
                ))}
              </div>
              <p className="muted small">Each track keeps its own chapters and Mini ZH. Practising here helps both, but never marks a chapter as completed.</p>
            </div>

            {c.supplement && (
              <section className="card" aria-labelledby="sup-h">
                <h2 id="sup-h">In short</h2>
                {c.supplement.intuition && <RichText text={c.supplement.intuition} />}
                {c.supplement.connections && <RichText text={c.supplement.connections} />}
                {c.supplement.mistakes && c.supplement.mistakes.length > 0 && (
                  <>
                    <h3>Common mistakes</h3>
                    <ul>
                      {c.supplement.mistakes.map((m) => (
                        <li key={m}>
                          <RichText text={m} inline />
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </section>
            )}

            <div className="grid grid-2">
              <section className="card" aria-labelledby="app-h">
                <h2 id="app-h">Where it appears</h2>
                <ul className="plain-list small">
                  {c.appears_in.map((t) => (
                    <li key={t.topic_id}>
                      <TrackBadge track={t.track} week={t.week_number} short /> <Link to={`/chapters/${t.chapter_id}`}>{t.chapter_title}</Link> · {t.title}{' '}
                      {t.attempts > 0 ? <MasteryBadge label={t.label} /> : <span className="muted">not practised</span>} ·{' '}
                      <Link to={`/practice?topic=${t.topic_id}`}>Practise</Link>
                    </li>
                  ))}
                </ul>
              </section>
              <section className="card" aria-labelledby="rel-h">
                <h2 id="rel-h">How it connects</h2>
                {c.prerequisites.length === 0 ? (
                  <p className="muted small">This concept does not build on other concepts in your material.</p>
                ) : (
                  <>
                    <h3>Builds on</h3>
                    <ul className="plain-list small">
                      {c.prerequisites.map((p) => (
                        <li key={p.id}>
                          <Link to={`/concepts/${p.id}`}>{p.label}</Link>
                          {p.direct ? '' : ' (indirectly)'} <MasteryBadge label={p.combined.label} />
                        </li>
                      ))}
                    </ul>
                  </>
                )}
                {c.needed_for.length > 0 && (
                  <>
                    <h3>Needed for</h3>
                    <p className="small">
                      {c.needed_for.map((r, i) => (
                        <span key={r.id}>
                          {i > 0 && ', '}
                          <Link to={`/concepts/${r.id}`}>{r.label}</Link>
                        </span>
                      ))}
                    </p>
                  </>
                )}
              </section>
            </div>
          </>
        )}
      </Loadable>
    </>
  );
}
