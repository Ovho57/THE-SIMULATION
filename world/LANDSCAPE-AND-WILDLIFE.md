# First Dawn: Large Landscape and Wildlife

## What changed

The playable First Dawn map is now **64 × 48 tiles (3,072 tiles)** instead of 30 × 22 (660 tiles). It is generated from a reproducible seed and includes:

- Four elevated mountain regions and connecting highland ridges.
- Variable tile elevation, used by the renderer to lift the land surface.
- A winding river that crosses the full map, a lake and a connecting outlet.
- Forest regions, open grassland and hills.
- Finite food, timber and stone deposits tied to terrain.

The browser observer uses an isometric projection, variable-height mountain faces, larger trees, weather particles across the whole map and a fit-to-world camera.

## Wildlife model

Wildlife is stored in the Python world state and included in save files and API snapshots. The starting world has deer, boars and rabbits distributed across suitable habitats.

Each creature has:
- A stable ID, species and current map position.
- Hunger, thirst and energy values.
- A habitat group identifier.

Every four simulated hours, creatures:
1. Lose a small amount of hunger, thirst and energy.
2. Forage from finite food deposits when present.
3. Seek nearby water when thirsty.
4. Choose among the eight adjacent land tiles using species habitat preference, food, water and movement cost.
5. Avoid entering river and lake tiles.

The browser draws creatures from the live simulation snapshot. They are no longer hard-coded decorative positions.

## Current limits

This is a first autonomous wildlife layer, not a complete ecology. There is no predator-prey model, breeding, ageing, migration across multiple regions, disease, or species-specific seasonal population dynamics yet. Food selection is local and intentionally simple. Terrain elevation is procedural and stylized rather than a geographic or hydrological scientific model. The river and lake are connected in the generated map, but water flow and erosion are not yet simulated.

## Validation

Run:

```bash
node --check web/app.js
python -m unittest discover -s tests -v
```

The test suite checks map dimensions, elevation range, mountain/forest/water presence, a river crossing the map, wildlife population and habitats, water-seeking movement, and finite foraging.

Start the viewer with:

```bash
python -m world.web_server
```

Then open `http://127.0.0.1:8765`. Use **✦ GOD MODE** in the top bar to open the weather controls. Drag to explore the larger map; use the zoom controls or reset button to fit the whole region.
