import { describe, expect, it } from 'vitest';
import { escapeHtml, extractMath, renderRich } from './richtext';

describe('extractMath', () => {
  it('pulls out inline and display math and leaves placeholders', () => {
    const { text, maths } = extractMath('Let $x_1 * y$ and $$\\begin{pmatrix}1\\\\2\\end{pmatrix}$$ be given.');
    expect(maths).toHaveLength(2);
    expect(maths.find((m) => !m.display)).toEqual({ tex: 'x_1 * y', display: false });
    expect(maths.find((m) => m.display)).toBeTruthy();
    expect(text).not.toContain('$');
  });

  it('keeps escaped dollar signs as literal text', () => {
    const { text, maths } = extractMath('It costs \\$5 and \\$6.');
    expect(maths).toHaveLength(0);
    expect(text).toBe('It costs $5 and $6.');
  });
});

describe('renderRich', () => {
  it('renders formulas with KaTeX', () => {
    const html = renderRich('The eigenvalue equation is $Av=\\lambda v$.');
    expect(html).toContain('class="katex"');
    expect(html).toContain('<p>');
  });

  it('does not let markdown rules touch math (asterisks and underscores)', () => {
    const html = renderRich('We have $a_1 * b_2 * c_3$ here and **bold** text.');
    expect(html).toContain('<strong>bold</strong>');
    expect(html).not.toContain('<em>');
  });

  it('escapes raw HTML', () => {
    const html = renderRich('<script>alert(1)</script> and <img src=x onerror=alert(1)>');
    expect(html).not.toContain('<script');
    expect(html).not.toContain('<img');
    expect(html).toContain('&lt;script&gt;');
  });

  it('never executes markup smuggled into a formula', () => {
    const html = renderRich('$\\href{javascript:alert(1)}{x}$ $\\url{http://x}$');
    expect(html).not.toMatch(/href\s*=/i);
    expect(html).not.toContain('<a ');
  });

  it('renders block structures', () => {
    const html = renderRich('## Title\n\n- one\n- two\n\n1. first\n2. second\n\n> quoted $x$');
    expect(html).toContain('<h4>Title</h4>');
    expect(html).toContain('<ul><li>one</li><li>two</li></ul>');
    expect(html).toContain('<ol><li>first</li><li>second</li></ol>');
    expect(html).toContain('<blockquote>');
  });

  it('supports inline-only mode', () => {
    const html = renderRich('A **term** and $x^2$\nnext line', true);
    expect(html).not.toContain('<p>');
    expect(html).toContain('<strong>term</strong>');
  });

  it('falls back gracefully on invalid LaTeX', () => {
    const html = renderRich('$\\frac{1}{$');
    expect(html.length).toBeGreaterThan(0);
  });

  it('escapeHtml escapes quotes', () => {
    expect(escapeHtml('"a" & \'b\'')).toBe('&quot;a&quot; &amp; &#39;b&#39;');
  });
});
