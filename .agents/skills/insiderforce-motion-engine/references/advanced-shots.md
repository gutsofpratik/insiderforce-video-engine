# Compound motion shots

`AdvancedMotionPresets.tsx` adds 13 coordinated shot recipes to the 19 small presets. Each takes acquired resources, real source dimensions, normalized crops, semantic anchors, headline, intensity and stage size. The catalog `advancedPresets.catalog.json` records resource requirements, narrative uses, reference ranges and historical sound suggestions. All compound recipes are authored extensions of observed staging, continuity, montage and focus grammar.

| Recipe | Coordinated motion | Resource requirement |
|---|---|---|
| cinematic-resource | Perspective camera settles, soft localized light, source reveal, label | One real screenshot/recording |
| ui-plane-explode | Whole UI gives way to three lifted crop planes, labels and regrouping | Whole image + three real detail crops |
| detail-relay | Camera follows successive crop anchors with movement-derived directional blur | Same image, two or more crop states |
| perspective-carousel | Three source planes with a dominant front artifact and depth | Three acquired panels/crops |
| evidence-waterfall | Offset source panels cascade into a readable vertical argument | Three real resources |
| masked-source-reveal | Directional aperture, traveling accent edge and resource settling | One real resource |
| shared-stage-dock | A mounted hero moves to a side dock as explanation/detail appears | Two source resources/crops |
| type-resource-lockup | Large editorial idea recomposes above its arriving source | One real resource |
| split-focus-compare | Two authentic regions stage on opposing sides of a shifting seam | Two actual comparison resources/crops |
| document-to-detail | Full source pushes to a meaningful crop; overview and location box persist | One image with at least one real focus crop |
| depth-stack-resolve | Layered source planes settle and collapse to a single hero | Two or more acquired sources/crops |
| caption-spotlight | Dimmed overview, enlarged original detail and tied editorial label | Overview + genuine detail crop |
| workflow-relay | Staggered source stages and traced links follow clause anchors | Three genuine source stages |

```tsx
<AdvancedShot preset="document-to-detail"
  resources={[wholeScreenshot, actualDiffCrop]}
  headline="Review the changes." anchors={[36]} intensity={0.8} />
```

`SourceResource` has `src`, `width`, `height`, optional `crop`, `label`, `kind: image|video` and `startFrom`. `src` is a resolved Remotion URL; Muse's data renderer resolves public paths. A crop is `{x,y,width,height}` in 0..1 source coordinates. `SourcePanel` clips the actual pixels with geometric scaling. It does not repaint app UI. Videos are muted here; narration/SFX are mixed separately. Titles and labels are editorial overlays, never presented as controls in the product.

`anchors` are **local shot frames** supplied from final spoken-word timing. Use them for a new thought/detail, not every word. Typical move windows are 14–22 frames; these are authored defaults. Reading time belongs to the visible detail and narration, not to an arbitrary effect quota. Intensity controls spatial flourish; use simpler flat staging for dense text. `reducedMotion` suppresses depth/flourish but still permits layout changes.

The silent `AdvancedMotionLibrary` demonstrates the shot recipes with abstract artwork. For production, supply the topic’s actual resources to `MuseMappedShort`. Inspect crop choice, typography collisions, source exposure, perspective distortion and holds at phone size.

Reference observations include 046 f317–338 (artifact transport), f889–911 (three distinct showcase resources), f1317–1339 (vertical transport), 062 f0–11 (editorial hierarchy), f399–410 (persistent context), f1219–1241 (detail overview to editorial reset), and 031 f547–569 (directional resource handoff). Perspective decomposition, spotlight, crop relays and sound layering extend that grammar. They are not claims that the reference uses these exact 13 effects.


Reuse these same animations across subjects and across shots with changed resources, crop targets, timings and intensity. The native Muse guide omits the retired sound-family suggestions: a separate explicit sound map controls user-supplied effects. No component in this catalog automatically plays an effect.


## Additional compound shots

| Preset | What moves | Inputs |
| --- | --- | --- |
| `orbit-aperture` | A circular mask opens while the source follows a curved camera move. | One source |
| `hinge-reveal` | The first layer folds away and the second turns into place at the same hinge. | Two sources or states, switch time from first motion anchor |
| `match-cut-wipe` | A wipe runs through the shared focal point and reveals the second source. | Two aligned sources, wipe time from first motion anchor |
| `precision-scan` | A scan line, brackets, and camera move isolate a detail. | Original image and detail crop of the same image |
| `mosaic-assemble` | Three artifacts land at separate times while an underline completes the composition. | Three relevant sources |
| `impact-poster` | An animated headline leads into a weighted panel landing and expanding ring. | One source and optional headline |

These six are previewable with their effects in the `MotionUpdateReel` composition. Their stage sounds also work in ordinary Muse renders. Use holds on readable evidence and choose the next movement for the next idea in the script.
