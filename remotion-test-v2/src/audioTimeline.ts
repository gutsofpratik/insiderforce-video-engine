/** Audio timing comes from the final narration. Gains are project choices, not channel measurements. */
export type AcousticWord = {
  text: string;
  start_ms: number;
  end_ms: number;
  confidence?: number;
  review_required?: boolean;
};

export type SpeechPhrase = { startFrame: number; endFrame: number };

export const speechPhrases = (words: readonly AcousticWord[], fps = 30, gapMs = 180): SpeechPhrase[] => {
  if (!Number.isFinite(fps) || !Number.isFinite(gapMs) || !(fps > 0) || gapMs < 0) {
    throw new Error('Invalid speech timing configuration');
  }
  const phrases: SpeechPhrase[] = [];
  let previousStart = -1;
  for (const word of words) {
    if (!Number.isFinite(word.start_ms) || !Number.isFinite(word.end_ms) ||
      word.start_ms < 0 || word.end_ms <= word.start_ms || word.start_ms < previousStart) {
      throw new Error(`Invalid acoustic word interval: ${word.text}`);
    }
    previousStart = word.start_ms;
    const startFrame = word.start_ms * fps / 1000;
    const endFrame = word.end_ms * fps / 1000;
    const previous = phrases[phrases.length - 1];
    if (previous && startFrame <= previous.endFrame + gapMs * fps / 1000) {
      previous.endFrame = Math.max(previous.endFrame, endFrame);
    } else {
      phrases.push({ startFrame, endFrame });
    }
  }
  return phrases;
};

const smooth = (x: number) => {
  const t = Math.max(0, Math.min(1, x));
  return t * t * (3 - 2 * t);
};

/** Build once outside a component; pass returned function as Remotion Audio.volume. */
export const phraseAwareMusicVolume = (words: readonly AcousticWord[], options: {
  fps?: number; durationInFrames: number; speechGain?: number; idleGain?: number;
  attackMs?: number; releaseMs?: number; fadeMs?: number; phraseGapMs?: number;
}) => {
  const fps = options.fps ?? 30;
  const speech = options.speechGain ?? .15;
  const idle = options.idleGain ?? .22;
  const attack = (options.attackMs ?? 100) * fps / 1000;
  const release = (options.releaseMs ?? 250) * fps / 1000;
  const fade = (options.fadeMs ?? 250) * fps / 1000;
  if (![fps, options.durationInFrames, attack, release, fade].every(Number.isFinite) ||
    !(fps > 0 && options.durationInFrames > 0 && attack > 0 && release > 0 && fade > 0) ||
    !Number.isFinite(speech) || !Number.isFinite(idle) || speech < 0 || idle < speech) {
    throw new Error('Invalid music envelope configuration');
  }
  const phrases = speechPhrases(words, fps, options.phraseGapMs ?? 180);
  return (frame: number): number => {
    let activity = 0;
    for (const phrase of phrases) {
      activity = Math.max(activity, Math.min(
        smooth((frame - phrase.startFrame + attack) / attack),
        1 - smooth((frame - phrase.endFrame) / release),
      ));
    }
    const edge = Math.min(smooth(frame / fade), smooth((options.durationInFrames - frame) / fade));
    return (idle + (speech - idle) * activity) * edge;
  };
};

/** startFrame may be negative: trim that many source frames, preserving the event's anchor. */
export const anchoredCue = (eventFrame: number, anchorMs: number, fps = 30) => {
  if (![eventFrame, anchorMs, fps].every(Number.isFinite) || eventFrame < 0 || anchorMs < 0 || fps <= 0) {
    throw new Error('Invalid sound cue anchor');
  }
  const desiredStart = Math.round(eventFrame - anchorMs * fps / 1000);
  return { from: Math.max(0, desiredStart), trimBefore: Math.max(0, -desiredStart), desiredStart };
};
