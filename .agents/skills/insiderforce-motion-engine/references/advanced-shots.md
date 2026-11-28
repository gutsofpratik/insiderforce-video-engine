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

The `AdvancedMotionLibrary` composition demonstrates all recipes with original Claude screenshot pixels without a prescribed soundtrack. A separate `MuseMappedShort` exercises selected recipes as a narration-led product short. Source transparency does not guarantee that an image is legible: inspect crop choice, typography collisions, blank exposure, perspective distortion and holds at phone size.

Reference observations include 046 f317–338 (artifact transport), f889–911 (three distinct showcase resources), f1317–1339 (vertical transport), 062 f0–11 (editorial hierarchy), f399–410 (persistent context), f1219–1241 (detail overview to editorial reset), and 031 f547–569 (directional resource handoff). Perspective decomposition, spotlight, crop relays and sound layering extend that grammar. They are not claims that the reference uses these exact 13 effects.


Reuse these same animations across subjects and across shots with changed resources, crop targets, timings and intensity. The native Muse guide omits the retired sound-family suggestions: a separate explicit sound map controls the small recorded palette. No component in this catalog automatically plays an effect.
