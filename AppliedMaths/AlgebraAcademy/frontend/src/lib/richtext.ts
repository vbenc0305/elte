import katex from 'katex';

/**
 * Minimal, safe Markdown + LaTeX renderer.
 *
 * Math is extracted first (so that backslashes, underscores and asterisks inside formulas are never
 * touched by the Markdown rules), all remaining text is HTML-escaped, and only then are formulas
 * restored as KaTeX output. Raw HTML in the source is therefore always rendered as text.
 */

const OPEN = '\uE000';
const CLOSE = '\uE001';
const PLACEHOLDER = new RegExp(`${OPEN}(\\d+)${CLOSE}`, 'g');

export function escapeHtml(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

export function renderMath(tex: string, display: boolean): string {
  try {
    return katex.renderToString(tex, { displayMode: display, throwOnError: false, trust: false, strict: 'ignore', output: 'htmlAndMathml' });
  } catch {
    return `<code class="math-error">${escapeHtml(tex)}</code>`;
  }
}

interface Extracted {
  text: string;
  maths: { tex: string; display: boolean }[];
}

export function extractMath(src: string): Extracted {
  const maths: { tex: string; display: boolean }[] = [];
  const push = (tex: string, display: boolean) => {
    maths.push({ tex, display });
    return `${OPEN}${maths.length - 1}${CLOSE}`;
  };
  let text = src.replace(/\\\$/g, '\uE002'); // escaped dollar sign
  text = text.replace(/\$\$([\s\S]+?)\$\$/g, (_m, t: string) => push(t.trim(), true));
  text = text.replace(/\\\[([\s\S]+?)\\\]/g, (_m, t: string) => push(t.trim(), true));
  text = text.replace(/\\\(([\s\S]+?)\\\)/g, (_m, t: string) => push(t.trim(), false));
  text = text.replace(/\$(?=\S)([^$\n]*?\S)\$/g, (_m, t: string) => push(t, false));
  return { text: text.replace(/\uE002/g, '$'), maths };
}

function inline(s: string): string {
  let out = escapeHtml(s);
  out = out.replace(/`([^`]+)`/g, '<code>$1</code>');
  out = out.replace(/\*\*([^*]+?)\*\*/g, '<strong>$1</strong>');
  out = out.replace(/(^|[\s(>])\*([^*\s][^*]*?)\*(?=$|[\s).,;:!?<])/g, '$1<em>$2</em>');
  out = out.replace(/(^|[\s(>])_([^_\s][^_]*?)_(?=$|[\s).,;:!?<])/g, '$1<em>$2</em>');
  return out;
}

function restore(html: string, maths: Extracted['maths']): string {
  return html.replace(PLACEHOLDER, (_m, i: string) => {
    const m = maths[Number(i)];
    return m ? renderMath(m.tex, m.display) : '';
  });
}

/** Render Markdown with LaTeX to a sanitised HTML string. `inlineOnly` skips block structure. */
export function renderRich(src: string, inlineOnly = false): string {
  const { text, maths } = extractMath(src ?? '');
  if (inlineOnly) return restore(inline(text.replace(/\n+/g, ' ')), maths);

  const lines = text.replace(/\r\n?/g, '\n').split('\n');
  const html: string[] = [];
  let para: string[] = [];
  let list: { tag: 'ul' | 'ol'; items: string[] } | null = null;
  let quote: string[] = [];
  let code: string[] | null = null;

  const flushPara = () => {
    if (para.length) html.push(`<p>${inline(para.join(' '))}</p>`);
    para = [];
  };
  const flushList = () => {
    if (list) html.push(`<${list.tag}>${list.items.map((i) => `<li>${inline(i)}</li>`).join('')}</${list.tag}>`);
    list = null;
  };
  const flushQuote = () => {
    if (quote.length) html.push(`<blockquote>${quote.map((q) => `<p>${inline(q)}</p>`).join('')}</blockquote>`);
    quote = [];
  };
  const flushAll = () => {
    flushPara();
    flushList();
    flushQuote();
  };

  for (const raw of lines) {
    if (code !== null) {
      if (/^```/.test(raw)) {
        html.push(`<pre><code>${escapeHtml(code.join('\n'))}</code></pre>`);
        code = null;
      } else code.push(raw);
      continue;
    }
    if (/^```/.test(raw)) {
      flushAll();
      code = [];
      continue;
    }
    const line = raw.trimEnd();
    if (!line.trim()) {
      flushAll();
      continue;
    }
    const heading = /^(#{1,4})\s+(.*)$/.exec(line);
    if (heading) {
      flushAll();
      const level = Math.min(6, heading[1].length + 2);
      html.push(`<h${level}>${inline(heading[2])}</h${level}>`);
      continue;
    }
    const bullet = /^\s*[-*•]\s+(.*)$/.exec(line);
    const numbered = /^\s*\d+[.)]\s+(.*)$/.exec(line);
    if (bullet || numbered) {
      flushPara();
      flushQuote();
      const tag = bullet ? 'ul' : 'ol';
      if (list && list.tag !== tag) flushList();
      if (!list) list = { tag, items: [] };
      list.items.push((bullet ?? numbered)![1]);
      continue;
    }
    const q = /^>\s?(.*)$/.exec(line);
    if (q) {
      flushPara();
      flushList();
      quote.push(q[1]);
      continue;
    }
    flushList();
    flushQuote();
    para.push(line.trim());
  }
  if (code !== null) html.push(`<pre><code>${escapeHtml(code.join('\n'))}</code></pre>`);
  flushAll();
  return restore(html.join(''), maths);
}
