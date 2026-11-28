import type {AcousticWord} from './audioTimeline';

/** Match spoken caption phrases to measured/provider word intervals without inventing onsets. */
export type CaptionTimingIssue = {
  index: number;
  text: string;
  reason: 'not_found' | 'ambiguous' | 'unreviewed_source';
  candidateStartFrames?: number[];
};

const tokenize = (text: string): string[] =>
  text.toLocaleLowerCase('en-US').replaceAll('’', "'").match(/[\p{L}\p{N}]+(?:'[\p{L}\p{N}]+)*/gu) ?? [];

export const resolveCaptionTiming = <T extends {text: string; startFrame: number}>(
  captions: readonly T[],
  transcript: readonly AcousticWord[],
  options: {
    sceneStartFrame: number;
    fps?: number;
    searchStartFrame?: number;
    searchEndFrame?: number;
    sourceMethod: string;
  },
): {
  words: T[];
  issues: CaptionTimingIssue[];
  matchedCaptionCount: number;
  status: 'complete' | 'needs_review';
  sourceMethod: string;
} => {
  const fps = options.fps ?? 30;
  if (!Number.isFinite(fps) || fps <= 0 || !Number.isFinite(options.sceneStartFrame)) {
    throw new Error('Invalid caption timing configuration');
  }
  const start = options.searchStartFrame ?? options.sceneStartFrame;
  const end = options.searchEndFrame ?? Number.POSITIVE_INFINITY;
  if (!Number.isFinite(start) || !(end > start)) throw new Error('Invalid caption search range');
  const tokens: {text: string; owner: AcousticWord}[] = [];
  for (const word of transcript) {
    if (!Number.isFinite(word.start_ms) || !Number.isFinite(word.end_ms) || word.end_ms <= word.start_ms) {
      throw new Error(`Invalid source timing: ${word.text}`);
    }
    const frame = word.start_ms * fps / 1000;
    if (frame >= start && frame < end) {
      for (const text of tokenize(word.text)) tokens.push({text, owner: word});
    }
  }
  let cursor = 0;
  const words: T[] = [];
  const issues: CaptionTimingIssue[] = [];
  // A unique whole-phrase match supplies context for repeated words such as
  // "the". Resolve its true source intervals, rather than spreading its duration.
  const captionTokens = captions.map(caption => tokenize(caption.text));
  const allWanted = captionTokens.flat();
  const wholeMatches: number[] = [];
  if (allWanted.length && captionTokens.every(part => part.length)) {
    for (let position = 0; position <= tokens.length - allWanted.length; position++) {
      if (allWanted.every((text, offset) => tokens[position + offset].text === text)) wholeMatches.push(position);
    }
  }
  if (wholeMatches.length === 1) {
    let offset = wholeMatches[0];
    captions.forEach((caption, index) => {
      const matched = tokens.slice(offset, offset + captionTokens[index].length);
      words.push({...caption, startFrame: Math.round(matched[0].owner.start_ms * fps / 1000) - options.sceneStartFrame});
      if (matched.some(token => token.owner.review_required)) issues.push({index, text: caption.text, reason: 'unreviewed_source'});
      offset += captionTokens[index].length;
    });
    return {words, issues, matchedCaptionCount: words.length,
      status: issues.length ? 'needs_review' : 'complete', sourceMethod: options.sourceMethod};
  }
  captions.forEach((caption, index) => {
    const wanted = tokenize(caption.text);
    const candidates: number[] = [];
    for (let position = cursor; wanted.length && position <= tokens.length - wanted.length; position++) {
      if (wanted.every((text, offset) => tokens[position + offset].text === text)) candidates.push(position);
    }
    if (candidates.length !== 1) {
      issues.push({index, text: caption.text, reason: candidates.length ? 'ambiguous' : 'not_found',
        ...(candidates.length ? {candidateStartFrames: candidates.map(position =>
          Math.round(tokens[position].owner.start_ms * fps / 1000) - options.sceneStartFrame)} : {})});
      return;
    }
    const position = candidates[0];
    const matched = tokens.slice(position, position + wanted.length);
    words.push({...caption, startFrame: Math.round(matched[0].owner.start_ms * fps / 1000) - options.sceneStartFrame});
    if (matched.some(token => token.owner.review_required)) {
      issues.push({index, text: caption.text, reason: 'unreviewed_source'});
    }
    cursor = position + wanted.length;
  });
  return {words, issues, matchedCaptionCount: words.length,
    status: issues.length ? 'needs_review' : 'complete', sourceMethod: options.sourceMethod};
};
