# Motion recipes and evidence limits

## What was observed

Reference 046 (`AAtagrbBOto`) uses a large Claude Code opener, a nine-example animated showcase around 2s, phone reframing around f317, a defocus reset around f677–687, and vertical transport around f1318. Reference 062 (`0JZtdAtJiyk`) uses oversized title/props and persistent brand rails around changing central content. Reference 001 (`23cUNfHdJcc`) combines real result footage, typography, benefit lists and a file-transfer diagram. These illustrate different choices, not mandatory stages.

The previous average `pct_chg` curve is changed-pixel area aggregated across mixed events. It is not object velocity. The detector also imposes shot duration thresholds. Do not derive a unique spring, Bézier, mandatory edit cadence, or universal blur duration from those statistics.

## Typography

```tsx
<KineticWordFlow words={timedWords} top={960} maxWidth={900}
  layout="reflow" verticalAnchor="center" align="center" />
<HeroStatement top={610} lines={[
  {text: titleFromScript, size: 150},
  {text: 'Skills', size: 230, startFrame: 6},
]} />
```

Sizes above are starting presets. Measured word geometry includes actual word size, weight, italic, tracking and pill padding. Explicit line breaks are respected; long rows wrap. An unbreakable token wider than its available row scales to fit. Do not solve a long sentence by shrinking all type until it resembles a subtitle. Rewrite or split the thought.

`reserved` keeps final word positions available before they arrive; `reflow` opens widths and gaps over five frames. The component waits for the declared fonts and clears provisional measurements. Both modes are deterministic at arbitrary render frames.

## Object continuity

```tsx
<SharedObject width={760} height={450} poses={[
  {frame: 0, x: 160, y: 500, scale: 1},
  {frame: 30, x: 160, y: 500, scale: 1},
  {frame: 45, x: 160, y: 240, scale: 0.6},
]}>{artifact}</SharedObject>
```

Coordinates are top-left; scale/rotation use the object's center. Add hold poses to control when movement begins. Interpolation uses an implementation cubic ease; it is not claimed as an original-channel parameter. Keep the object mounted across its state change.

## Focused proof

```tsx
<FocusMedia src={staticFile('proof.png')} width={900} height={560}
  fromFocus={{x: .5, y: .5, scale: 1}}
  focus={{x: .72, y: .35, scale: 1.8}} focusFrames={[24, 42]} />
```

Focus positions are normalized; scale is at least one and translations clamp to avoid exposing blank canvas. Use `kind="video" startFrom={...}` for recorded proof. A crop must retain enough context to explain what changed. `DeviceFrame` takes a React child plus width/height. `ShowcaseMosaic` takes actual image/video items (`src`, `kind`, optional `startFrom`), tile dimensions and stagger start; choose columns and sizes that fit the canvas.

`ComparisonReveal` aligns before/after React layers in one clipped frame, with `revealStart`, `revealDuration`, and labels. `StateDiagram` takes positioned nodes (`id,x,y,label,iconSrc?,revealFrame?`) and edges (`from,to,startFrame?,duration?`). Explain a relationship with it; do not decorate unrelated screenshots with wires.

## Transition selection

A six-to-twelve-frame defocus or transport is a useful starting range at 30fps. Choose the duration against speech, artifact speed, and readability. `BlurVignetteScene` operates on its children; put persistent context outside it. Neighboring sequences that both fade to zero must overlap when the intent is a dissolve. A deliberate punctuation reset can use adjacent sequences, but review the resulting empty frame rather than assuming that an overlap comment guarantees continuity.

A spring such as damping 18 / stiffness 205 / mass .78 is a tunable preset. Track x/y/scale/opacity of the actual reference object over consecutive frames if a closer match is required. Axis blur uses SVG `feGaussianBlur stdDeviation="bx by"`; a whole-frame isotropic defocus is a separate optical effect.
