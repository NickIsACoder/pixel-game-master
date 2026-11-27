# V2 — Pixel art factory

## Routing and non-destructive policy
1. Read project `art-style.json`, existing sprites and engine version. For a new project use the template and document assumptions. Never change an existing game's palette, view, grid, or character identity without a request.
2. Make an asset manifest before generation: identifier, category, native dimensions, view, intended transparency, palette, direction/action/frame count, anchor, source/license and destination. For maps separate opaque repeatable ground from transparent props. Large buildings may occupy multiple tiles; do not force square crops on buildings.
3. Generate with an actually available image tool, or author/edit manually. For unavailable tools see `pixellab-mcp.md`. Generate a small pilot, compare visually with the project's reference, then batch. Do not label concept art as usable assets.
4. Preserve raw images. Use new output directories for every step. Run audit first; apply targeted repairs only if suitable. Re-audit each processed batch. Inspect contact sheets at native scale and integer magnification against light/dark backgrounds. Compare source and output.
5. For animation, split exact cells before cleaning. Process one action/direction per folder. Use explicit anchors when a weapon, jumping, shadows or changing silhouettes make bounding boxes unreliable. Build GIF previews, inspect timing and verify visual continuity. Do not invent intermediate frames or pad duplicated frames to claim smoothness.
6. Pack validated frames, preserve full source dimensions and provide metadata. Integrate with the actual Cocos version and verify imported frame rectangles, pivot and sampler. Generic JSON is not a native Cocos asset and must be adapted or loaded through project-specific code. Never fabricate .meta UUIDs.

## Local CLI (Python 3.9+, Pillow 10+)
Commands below run from the Skill directory; use full script paths from game projects. Input folders are non-recursive and must contain only relevant PNG assets. All V2 commands require a **new** output folder. No paid services are used by these commands.

```sh
python scripts/pixel_pipeline.py audit raw/ audit-before/ --size 64 64 --palette palette.json
python scripts/pixel_pipeline.py clean raw/ clean/ --background '#ff00ff' --tolerance 0
python scripts/pixel_pipeline.py audit clean/ audit-after/ --size 64 64
python scripts/pixel_pipeline.py palette clean/ recolored/ --palette palette.json
python scripts/pixel_pipeline.py align recolored/ aligned/ --target 32 55 --anchors anchors.json
python scripts/pixel_pipeline.py atlas aligned/ packed/ --max-size 1024 --padding 2
python scripts/build_animation.py aligned/ walk.gif --duration 100
```

- `audit`: JSON size, visible bbox, alpha statistics, hidden RGB, color count, off-palette pixels, disconnected tiny components and edge touches; contact sheet. `--strict` returns 1 for any flag; some flags are legitimate (e.g. opaque ground). An audit flag is not automatically a defect. For tiles omit `--size` or provide actual tile dimensions, and review edge/opaque flags manually.
- `clean`: by default only zero hidden RGB in fully transparent pixels. `--background` removes pixels of an explicitly supplied RGB matching within max-channel tolerance, reachable from outer edges through matching or transparent pixels. Do NOT use for a background color that is connected to identical foreground colors; it cannot recognize a semantic subject. `--remove-small N` optionally removes non-largest 8-connected components of at most N pixels; may destroy highlights/accessories. `--alpha-threshold N` optionally makes alpha binary; not appropriate for intentional soft shadow. Inspect before/after; mixed checkerboard or complex backgrounds need masks/manual editing. Do not apply to a full spritesheet as if it were one object.
- `palette`: nearest RGB mapping, no dithering, alpha unchanged; palette JSON is an array of #RRGGBB strings or an art-style object containing `palette`. Empty palette is rejected. Check shading/contrast before accepting.
- `align`: integer translation, no resize. `anchors.json` maps filenames to `[x,y]` in top-left pixel coordinates; target uses the same coordinate system. `--infer-bbox` is explicit opt-in for approximate bottom-center, not an anatomical foot detector. Rejects clipping and differing canvases. Do not align intentional jumps by their bounding boxes. Keep pivot convention distinct from source pixel anchor; convert deliberately for engine coordinates.
- `atlas`: deterministic single-page shelf packing, no trim, rotation, resize or edge extrusion. Preserves every source rectangle exactly. Writes `atlas.png`, generic `atlas.json` (top-left coordinates). If max size is exceeded, split batches; nearest sampling and padding reduce bleed, not a guarantee for linear sampling/mipmaps. No automatic native import.

## TileMap and UI gates
Run V1 grid validator and additionally inspect 3×3 repetitions and every road/river connection, including corners and intersections. Edge equality alone is not enough for autotile validation. Keep collision/occlusion metadata separate. Use 9-slice margins for resizable UI; keep text separate from artwork. No generated UI mockup is a working interface until implemented and tested.

## Deliverables
Include raw/source references, processed assets, audit JSON/contact sheet, animation preview, atlas/manifest where relevant, and instructions for actual engine integration. Report failed checks, visually reviewed vs unreviewed assets, and target platform test status. A successful script run is not a guarantee of artistic or engine quality.
