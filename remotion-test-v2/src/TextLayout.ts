/** Pure, frame-addressable typography geometry. Measurement is injected by the renderer. */
export interface LayoutWord {
  text: string; startFrame: number; size?: number;
  weight?: 'regular' | 'medium' | 'semibold' | 'bold' | 'heavy';
  italic?: boolean; highlightPill?: boolean; highlightSweep?: boolean; underline?: boolean;
  lineBreakAfter?: boolean;
}
export type TextLayoutMode = 'reflow' | 'reserved';
export const TEXT_WEIGHTS = {regular: 400, medium: 500, semibold: 600, bold: 700, heavy: 800};
export const wordTracking = (size: number) => size >= 64 ? -0.042 : -0.030;
export const openProgress = (frame: number, start: number, duration = 5) => {
  const t = Math.max(0, Math.min(1, (frame - start) / duration));
  return 1 - (1 - t) ** 3;
};

export function layoutWords<T extends LayoutWord>(
  input: T[] | T[][],
  options: {frame: number; maxWidth: number; baseSize: number; mode?: TextLayoutMode;
    gapEm?: number; lineGap?: number; measure: (word: T, size: number) => number},
) {
  const {frame, maxWidth, baseSize, measure, mode = 'reflow', gapEm = 0.26, lineGap = 12} = options;
  if (!Number.isFinite(maxWidth) || maxWidth <= 0) throw new Error('Text maxWidth must be positive');
  const groups: T[][] = [];
  if (Array.isArray(input[0])) {
    for (const line of input as T[][]) if (line.length) groups.push(line);
  } else {
    let line: T[] = [];
    for (const word of input as T[]) {
      line.push(word);
      if (word.lineBreakAfter) {groups.push(line); line = [];}
    }
    if (line.length) groups.push(line);
  }
  // Wrap against actual per-word metrics, including both pill kinds and their padding.
  const wrapped: {word: T; rawWidth: number; size: number; gap: number}[][] = [];
  for (const group of groups) {
    let row: typeof wrapped[number] = [];
    let rowWidth = 0;
    for (const word of group) {
      const size = word.size ?? baseSize;
      if (!Number.isFinite(size) || size <= 0) throw new Error('Text size must be positive');
      const rawWidth = Math.max(0, measure(word, size)) + (word.highlightPill || word.highlightSweep ? 28 : 0);
      const gap = size * gapEm;
      const nextWidth = rowWidth + (row.length ? row[row.length - 1].gap : 0) + rawWidth;
      if (row.length && nextWidth > maxWidth) {wrapped.push(row); row = []; rowWidth = 0;}
      rowWidth += (row.length ? row[row.length - 1].gap : 0) + rawWidth;
      row.push({word, rawWidth, size, gap});
    }
    if (row.length) wrapped.push(row);
  }
  const rows = wrapped.map((row) => {
    const finalWidth = row.reduce((sum, item, i) => sum + item.rawWidth + (i < row.length - 1 ? item.gap : 0), 0);
    // Only an individual unbreakable token needs scaling after measured word wrap.
    const scale = Math.min(1, maxWidth / Math.max(1, finalWidth));
    const progress = mode === 'reserved' ? 1 : openProgress(frame, Math.min(...row.map(({word}) => word.startFrame)));
    const height = (Math.max(...row.map(({size}) => size)) * 1.12 + (row.some(({word}) => word.highlightPill || word.highlightSweep) ? 10 : 0)
      + (row.some(({word}) => word.underline) ? 14 : 0)) * scale;
    const slots = row.map((item, i) => {
      const open = mode === 'reserved' ? 1 : openProgress(frame, item.word.startFrame);
      // Gap opens with the following token, so partial phrases have no trailing offset.
      const gap = i < row.length - 1 ? item.gap * (mode === 'reserved' ? 1 : openProgress(frame, row[i + 1].word.startFrame)) : 0;
      return {...item, width: item.rawWidth * open, gap, open};
    });
    return {slots, scale, height, progress, width: slots.reduce((sum, item) => sum + item.width + item.gap, 0) * scale};
  });
  const totalHeight = rows.reduce((sum, row, i) => sum + row.height * row.progress + (i ? lineGap * row.progress : 0), 0);
  return {rows, totalHeight};
}
