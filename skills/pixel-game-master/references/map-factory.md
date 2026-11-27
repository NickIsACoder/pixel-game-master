# V3 map factory: orthogonal city and club prototype

## Route and contract
- Inspect project projection before use. V3 generates orthogonal maps only, not true isometric diamond maps. Oblique building art can be placed on an orthogonal grid if its footprint is defined separately.
- The sample is a deterministic prototype, not finished art. Reuse production assets from V2, preserving GID layout or explicitly remapping IDs. Roads use N/E/S/W = 1/2/4/8, GID 17+mask. Keep water/bank IDs and bridge IDs stable. All 16 road masks are present; no diagonal/47-tile terrain autotiling.
- Terrain, road, prop and collision grids are separate. Coordinates are integer tile indices, top-left origin, positive x right and y down. Collision 0 passable, 1 blocked. No diagonals; A* has unit movement cost; pedestrians may walk on grass/roads. A bridge overrides water collision only in its crossing cells. Demo building cells are blocked rectangular footprints. Production buildings should be separate sprites with explicit footprint, pivot and y-sort instead of repeated block art.
- World dimensions are independent of viewport. Default 96x64 at 32 px = 3072x2048 native pixels. Demo pitch 21x14 = 672x448, aspect ratio 1.5, approximate football proportions, not a certified regulation pitch; marking is schematic. To display roughly half the field at once use a landscape or portrait camera viewing about 10–11 tiles along its long axis; choose zoom by actual aspect ratio and art scale, clamp camera to world bounds. Do not shrink map to fit screen.

## Commands (from skill root)
```sh
python scripts/map_factory.py generate ./generated/world01 --width 96 --height 64 --seed 42 --tile 32 --chunk 16
python scripts/map_factory.py validate ./generated/world01/map.json
python scripts/map_factory.py path ./generated/world01/map.json --start 4 4 --goal 19 16
python scripts/map_factory.py export ./generated/world01/map.edited.json ./generated/world02
```
`generate` and `export` refuse existing output directories. Supported dimensions width 64–256, height 48–256; tile 16/32/48/64; chunk 4–64. Same seed and parameters regenerate same layout. Seed varies houses, shops and trees; road and club layouts fixed by dimensions. Export validates before writing assets (output directory may be created before validation). 

## Outputs
- `map.json`: complete map grids, objects, landmark tile coordinates, pitch/river metadata, seed.
- `world.tmx`: finite orthogonal Tiled XML, embedded tileset definitions with external relative PNG paths, CSV layers; invisible collision layer uses GID 57; object group includes footprints and landmarks. Keep all PNGs beside TMX. No unsupported claims about Cocos importer.
- `tiles.png`: 8x7 grid of programmatically drawn demo tiles; `tile-manifest.json` describes GIDs. `collision.png`: collision debug texture.
- `preview.png`: map composite; `report.json`: structural checks and landmark path lengths; `routes.json`: A* routes.
- `chunks/index.json` and chunk files: independent rectangular subsets of every grid with global origin and edge dimensions. This is data partitioning, not an implemented streaming runtime.
- `tools/map-inspector.html`: open locally, choose map.json and tiles.png; zoom, toggle layers, click inspect, optional collision edits, save new JSON. Run validate then export to rebuild all derived files. It is not a full Tiled replacement; no painting terrain/buildings or undo.

## Engine integration checklist
1. Keep generated files outside existing asset paths until reviewed. Use project-native importer or Tiled to inspect TMX and confirm support for CSV, PNG paths and object layers in the actual engine version. Do not fabricate Cocos `.meta` UUIDs.
2. Convert tile coordinates via the actual TileMap node transform; for an unscaled orthogonal map with bottom-left origin, tile center = ((x+0.5)*tile, (height-y-0.5)*tile). Apply node transform, anchor and camera separately. Do not assume this conversion universally applies.
3. Implement camera panning/zoom with bounds, world-to-screen picking and fixed pixel sampling; separate HUD. Use collision grid for path search, dynamic actor collision separately, route replanning when blocked. Chunk loading requires runtime logic and resource lifetime management; load nearby chunks, unload distant chunks, preserve NPC state. Never claim working runtime until tested.
4. Validate map JSON, Tiled file references, collision consistency, all critical landmarks and real asset seam/matching. A* test only covers static grid, not physics or runtime NPC behavior.
5. Before delivery, inspect map preview, actual device performance and engine import. If no engine is available, report as untested. Do not silently promote demo art to production art.
