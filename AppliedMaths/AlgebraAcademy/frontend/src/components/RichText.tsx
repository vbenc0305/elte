import { memo, useMemo } from 'react';
import { renderRich } from '../lib/richtext';

interface Props {
  text: string;
  inline?: boolean;
  className?: string;
}

/** Markdown + LaTeX. Output is produced by `renderRich`, which escapes all raw HTML. */
function RichTextImpl({ text, inline = false, className = '' }: Props) {
  const html = useMemo(() => renderRich(text, inline), [text, inline]);
  const Tag = inline ? 'span' : 'div';
  return <Tag className={`rich ${className}`} dangerouslySetInnerHTML={{ __html: html }} />;
}

export const RichText = memo(RichTextImpl);
