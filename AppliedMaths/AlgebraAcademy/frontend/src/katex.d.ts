declare module 'katex' {
  interface KatexOptions {
    displayMode?: boolean;
    throwOnError?: boolean;
    trust?: boolean;
    output?: 'html' | 'mathml' | 'htmlAndMathml';
    strict?: boolean | string;
    maxExpand?: number;
  }
  const katex: { renderToString(tex: string, options?: KatexOptions): string };
  export default katex;
}
