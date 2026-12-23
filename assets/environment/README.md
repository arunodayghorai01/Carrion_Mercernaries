# Environmental asset catalogue

Status: proposed visual concepts for review. The PNGs have transparent backgrounds and are stored under [assets/environment/concepts](concepts/). They are original AI-generated illustrations. Review provenance and rights before distribution.

## Visual direction

Grounded medieval landscapes with muted wet earth, olive foliage, grey stone and soft light from the upper left. Objects use an approximate three-quarter isometric view. World landmarks use a miniature scale. The reference is the previously shared battlefield and campaign storyboard.

## Catalogue

Each link opens an individual PNG. Gameplay notes are proposed placement guidance. Existing simulation rules remain authoritative.

### Terrain

| Asset | Intended use |
|---|---|
| [Open meadow](concepts/terrain/grass-meadow.png) | Walkable base |
| [Forest litter](concepts/terrain/forest-floor.png) | Walkable base |
| [Wet mud](concepts/terrain/mud.png) | Walkable base; cost TBD |
| [Stony soil](concepts/terrain/rocky-ground.png) | Walkable base; cost TBD |
| [Cultivated field](concepts/terrain/farmland.png) | Walkable base |
| [Frost ground](concepts/terrain/snow.png) | Walkable base; weather deferred |
| [Marsh hummocks](concepts/terrain/marsh.png) | Walkable base; cost TBD |
| [Straight road](concepts/terrain/road-straight.png) | Connected road |
| [Road bend](concepts/terrain/road-bend.png) | Connected road |
| [Road junction](concepts/terrain/road-junction.png) | Connected road |
| [River reach](concepts/terrain/river.png) | Water crossing rules TBD |
| [River bend](concepts/terrain/river-bend.png) | Water crossing rules TBD |

### Vegetation

| Asset | Intended use |
|---|---|
| [Mature oak](concepts/vegetation/broadleaf-tree.png) | Solid; blocks sight |
| [Mature pine](concepts/vegetation/pine-tree.png) | Solid; blocks sight |
| [Dead tree](concepts/vegetation/dead-tree.png) | Solid candidate |
| [Low shrub](concepts/vegetation/shrub.png) | Movement hindrance only |
| [Marsh reeds](concepts/vegetation/reeds.png) | Decorative candidate |
| [Fern cluster](concepts/vegetation/ferns.png) | Decorative candidate |

### Rocks

| Asset | Intended use |
|---|---|
| [Mossy boulder](concepts/rocks/boulder.png) | Solid candidate |
| [Slate outcrop](concepts/rocks/outcrop.png) | Solid footprint candidate |

### Landforms

| Asset | Intended use |
|---|---|
| [Snowcap mountains](concepts/landforms/mountain.png) | World map landmark |
| [Rolling hills](concepts/landforms/hills.png) | World map landmark |

### Structures

| Asset | Intended use |
|---|---|
| [Straight fence](concepts/structures/fence.png) | Blocks crossing on shared edge |
| [Fence corner](concepts/structures/fence-corner.png) | Blocks crossing on shared edges |
| [Ruined cottage](concepts/structures/ruined-cottage.png) | Solid footprint; inaccessible |
| [Ruined farmhouse](concepts/structures/ruined-farmhouse.png) | Solid footprint; inaccessible |
| [Ruined arch](concepts/structures/stone-arch.png) | Footprint and passage require review |
| [Stone bridge](concepts/structures/bridge.png) | Crossing rules and footprint TBD |

### Props

| Asset | Intended use |
|---|---|
| [Covered wagon](concepts/props/covered-cart.png) | Solid footprint; blocks sight |
| [Broken cart](concepts/props/broken-cart.png) | Debris slows movement |
| [Supply stack](concepts/props/supply-crates.png) | Decorative or solid TBD |

### Settlements

| Asset | Intended use |
|---|---|
| [Village](concepts/settlements/village.png) | World map landmark |
| [Walled town](concepts/settlements/town.png) | World map landmark |
| [Mercenary camp](concepts/settlements/camp.png) | World map landmark |

## Production requirements

- Check each design for approval or rejection and record revisions before integrating it.
- Tile edges, hex dimensions, road and river connections, object anchors, scale and shadows require manual validation. These illustrations are not guaranteed seamless tiles.
- Define collision, sight and movement footprints independently of image bounds. Keep houses ruined and inaccessible, fences unvaultable and carts, fences and houses indestructible during battle.
- Prepare directional fence, bridge, road and river variants. Test terrain seams and foreground occlusion at 1280x720 and 800x450.
- The existing renderer and simulation do not load these PNGs. Convert approved art into measured sprites or tiles with metadata and verify placement against the board before runtime use.

## Runtime sheet, 23 December 2026

battlefield.png packages 20 project AI concept illustrations in four columns of 288 pixel cells. The order is PIECES in src/carrion/rendering/scenery.py. It covers six ground and road surfaces, four landforms and rocks, six vegetation types, two ruins and two carts. The original local concept files are unchanged and are optional for play. Review provenance before distribution.
