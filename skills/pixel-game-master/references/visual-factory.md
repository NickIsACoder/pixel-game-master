# V5 Visual production engine

## Art direction and style lock
Inspect existing approved assets first. Choose projection (orthogonal, oblique or isometric), native pixel density, palette by material, silhouette proportions, outlines, lighting and anchor conventions. Do not equate an upscaled AI image with native pixel art. Use approved reference images, a palette and a sample character, building, tile and UI panel as the visual benchmark. Record exceptions explicitly. A lock records the contract hash, not visual style recognition. Never silently re-lock after changing the style; keep the old lock, review impact and create a versioned new one.

Copy `assets/art-style.template.json` to the project, fill its palette with actual #RRGGBB values (required), adapt every field. Run:

```sh
python scripts/visual_factory.py lock art-style.json style-v1.lock.json
python scripts/visual_factory.py verify art-style.json style-v1.lock.json
```

Exit 0 = success, 1 = failed check, 2 = invalid input/IO. All V5 JSON outputs use exclusive creation; output directories must not exist. Use versioned output paths. Paths in manifests are relative to the supplied asset root, use `/` separators. Preserve sources.

## Character, building, tileset and effects factory
Use `brief <lock> <kind> <name> <out>` to create a machine-readable task specification. Kinds: character, building, tile, ui, prop, effect, background. Optional `--details` records project-specific requirements. `--providers` reads a locally authored capability list, not live discovery. Discover available tools in the actual host; check permissions, input/output formats, and budget. Only call a provider when it actually exists and user authorization permits. Local processing cannot generate semantic new characters. Do not send references to external services without permission.

- Character: one approved identity reference, each action/direction separately, fixed native grid and canvas, preserve equipment and silhouette, motion timing, ground anchor. Use V2 cut/align/GIF; inspect playback and check separate direction frames, no unintended flips of asymmetrical weapons. Do not force 16 frames for a simple walk if native cycle is better.
- Building: fixed projection and lighting; separate roof, base, footprint, collision and entry anchor where appropriate. Define upgrade levels and consistent ground footprint; keep adjacent objects out of the sprite. Multi-tile props are independent images, not terrain.
- Tiles: define neighbor signatures, corner/edge transitions and variants. Compose 3×3 or larger test maps including corners and seams. V3 road bitmask covers 16 orthogonal road patterns only. Tile-grid checks cannot prove semantic seam correctness.
- Effects: frame timing, blend requirements and intended disconnected particles; do not auto-remove detached particles. Preserve transparent frames if explicitly part of timeline (registry will flag empty frames; review separately).

## UI design system and export
Start from `assets/ui-design.template.json`, adapt native-to-screen scale, safe area, text fonts, palette, panel material and states. Keep text outside bitmap except intentional logos. Design HUD, dialog, list, button and disabled/pressed states. Use touch hit areas independent of visible sprite size. Preview tall/narrow and tablet aspect ratios; test readability and localization. Avoid stretching pixel borders: split panel insets L/T/R/B in native pixels, target preview with nearest-neighbor.

```sh
python scripts/visual_factory.py nine-slice panel.png panel-export --insets 6 6 6 6 --target 120 72
```

Outputs 9 PNG regions, original source copy, resized preview, JSON insets (top-left origin). Center/edges are stretched using nearest neighbor, not tiled; textured patterns may distort, so visually review. For Cocos import source PNG as SpriteFrame and set SLICED type and insets in the actual editor. No `.meta` generated. Preserve integer pixel scale, verify texture filtering and padding in real engine.

## Registry and visual QA
Populate `assets/visual-manifest.template.json` with individual assets (character entries are single frames, not sheets). Stages: draft, candidate, placeholder, approved. Approval requires a real human reviewer/date and a known license status; the tool does not independently verify ownership or license validity. Do not mark placeholder art as approved. Set `paletteStrict:false` or `allowPartialAlpha:true` only for a documented exception. `source` should include real generator/artist, reference and generation settings as applicable.

```sh
python scripts/visual_factory.py registry art/ manifest.json style-v1.lock.json registry-v1.json
python scripts/visual_factory.py registry art/ manifest.json style-v1.lock.json registry-v2.json --previous registry-v1.json
python scripts/visual_factory.py diff baseline.png current.png diff-v1 --threshold 4 --max-ratio 0.01
```

Registry checks hashes, versions, dimensions, tile grid, frame dimensions, visible palette, alpha, empty images and character edge risk. It reports removed IDs and rejects path traversal or duplicate IDs/paths. It only inspects listed files. A changed approved bitmap requires re-review. Keep review history externally; the registry is a snapshot, not a database or secure approval system. Compare matching viewports, camera, time, UI state and rendering backend. Diff compares premultiplied visible RGB + alpha, ignores fully invisible RGB, writes raw difference and before/after/difference strip. It cannot decide artistic quality or distinguish intentional layout change. Never change thresholds to hide a failure. V2 audit remains necessary for isolated pixels and contact sheets. Final check: native pixel grid, visual style, seams, clipping, motion, text, touch, license, device rendering. Do not claim commercial-quality art without visual review.
