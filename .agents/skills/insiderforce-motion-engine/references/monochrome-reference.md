# Monochrome reference study

Muse uses a light neutral field, black editorial typography, white-on-black emphasis and neutral depth shadows. Source captures keep their original pixels. Use the user's script and assets to choose which recognisable source, crop or diagram earns the most space.

## Reference observations

ReelMimic ran on three local 1080 × 1920 reference exports. The full-frame pass retained the authored stage and persistent edge treatment. The upstream screen-recording heuristic sometimes interpreted those edges as recording UI.

| Reference | What to transfer to an original shot |
|---|---|
| [001](https://www.youtube.com/shorts/23cUNfHdJcc) | Start with the result, use a cast shadow to lift the real capture, then shift attention to an isolated detail. The emphasized words take over when the image is no longer the focus. |
| [046](https://www.youtube.com/shorts/AAtagrbBOto) | Let image planes travel on different Y offsets before they lock into their grid. Keep the first useful outcome large and use a focused crop when moving to proof. |
| [062](https://www.youtube.com/shorts/0JZtdAtJiyk) | Use two levels of type. In the opening, initial text is clear in frames 6–12. The larger second line arrives around frames 17–21 at 30 fps, then holds. |

ReelMimic returned 7, 12 and 2 detected scenes respectively. Large changes inside one composition often remain inside a single detected scene, so use continuous frames to direct the motion within a shot.

## Apply and review

- Use a two-line text-led opening when the script has a setup and payoff. Give the first line a clipped lateral arrival and the second a heavier vertical landing. In other beats, a single title can reveal faster.
- Choose one focal element per shot. Animate a real screenshot or one of its details as a physical plane. Use black or white graphics to guide the eye and leave the source long enough to read.
- Let a comparison fold, document stack or diagram change the visual hierarchy. Sync the existing sound effect to the arrival or lock. Keep full-frame handoffs selective and leave some clean cuts.
- Review in consecutive frames at the delivery ratio. Capture the same frame rate and dimensions on both sides. Compare onset, order, displacement and hold for the authored movement. A full-frame pixel difference includes the different copy, objects and branding.

## Review tools

ReelMimic's reference analyzer produces scene contact sheets and motion summaries. Reanimate's frame extractor and compare command capture short reference windows and align the rendered output. The calibration used ReelMimic revision `0c3bfa108fbd1eb096756d7e863c85240aec08fa` with its crop heuristic bypassed and Reanimate revision `3f7a55a2986a84ca2173e86ee9127eefe31d046d` with the workspace FFmpeg path on Windows. Both tools are used during review. The Muse renderer uses its existing Remotion runtime. [ReelMimic](https://github.com/edenfunf/reelmimic) · [Reanimate](https://github.com/NiazMorshed2007/reanimate)
