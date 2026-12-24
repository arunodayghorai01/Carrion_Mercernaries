# Character concept assets

These are AI-generated concept illustrations for design review. They are local project assets and are not loaded by the game. No third-party source artwork was intentionally incorporated. Review provenance and rights before release.

- concepts/ contains 12 named character sheets with full-body, portrait and rear views.
- armour-concepts/ contains six family comparisons on male and female bodies.
- fittings/ contains 12 individual six-panel armour comparisons. The panel order is gambeson, leather, mail, brigandine, plate and scale.

See [character decisions](../../docs/CHARACTER_CONCEPTS.md) and [armour decisions](../../docs/ARMOUR_CONCEPTS.md). All are proposed. These files are flat illustrations and need modeling, rigging and sprite export for runtime use.

## Runtime exception, 23 December 2026

company-busts.png is an original AI-generated transparent 4 by 2 atlas created for this project from character briefs and the user reference. The source concept sheets remain unchanged. No external game sprites were imported. Treat the atlas as provisional pending release rights review. Row order is sword, spear, bow, axe, then short sword, mace, Tithebreaker and Warden. The renderer crops the same cells for the queue and unit inspector.

## Recruit portraits, 23 December 2026

recruits.png is an original AI-generated 4 by 4 transparent sheet for this project. The first eight cells follow the company callsigns in combat.skirmish.NAMES and the last eight follow their opponents. The renderer adds material patterns while keeping faces stable through weapon changes. Unknown callsigns retain class portraits. Review rights before release.

## Weapon artwork, 23 December 2026

weapons.png is an AI-generated painted sprite sheet for The Carrion Company. Source references are the Metropolitan Museum of Art public-domain photographs of the [German sword](https://www.metmuseum.org/art/collection/search/25628) and [possibly French mace](https://www.metmuseum.org/art/collection/search/33836). The sheet contains interpretations, not historical replicas. The six silhouettes from left to right are sword, short sword, spear, axe, mace and bow. Pixel bounds and grip anchors live in src/carrion/rendering/weapons.py. The string is animated separately. No third-party game sprites are included. Review generated artwork before distribution.
