# Campaign art and asset production

25 December 2026 · Proposed direction for [Blackwater Vale](CAMPAIGN.md)

**First decision** — Can a player recognise the same company at road scale, inside a tavern and on the battlefield? Review one short journey before commissioning the rest of the region. No new artwork is included in this plan.

## Art direction and four approval frames

Use the [existing visual guide](../docs/ART_DIRECTION.md) and [campaign interface concept](../docs/CAMPAIGN_UI_CONCEPT.md). Keep the original raven heraldry, iron shadows (#24252A), wet earth (#594536), dry cloth (#A18A67), parchment (#E3D1A8) and restrained blood red (#8D302B). Brass identifies actions. Pair colour with text, shape or pattern. Cool outdoor haze and warm interior light should distinguish place without changing the interface palette. Keep visible wear at hand height and along paths. Reserve the strongest contrast for faces, entrances and threats.

| Frame | Composition to prepare | Review question |
|---|---|---|
| A · Leaving Dunmere | Angled view over reeds and a muddy fork. A banner leads three staggered figures. A wagon crosses in the middle distance. Thin resource strip above, time controls below. Pair with a regional view of the same bend. | Can a player identify who is moving, the passable crossing and the approaching party without turning on every label? |
| B · Greyford arrival | Bridge leads the eye to a stone tollhouse. Smith's smoke, guild standard and canvas market stalls sit at different depths. Keep the road edge free for Leave. Show the keyboard list as a separate overlay. | Can a first-time player find the smith, identify a closed stall and leave without hunting for tiny hotspots? |
| C · Dunmere tavern | Firelight on the left, readable candidate silhouettes in the centre, hire card on the right. Repeat Ines's ochre quilting and shield in the portrait, roster and battle preview. | Can the player compare the fee and the daily wage, see remaining crowns and cancel safely? |
| D · Trading linen | Greyford stalls behind a dark inset. Inventory left, merchant right, selected item and quantity in the centre, projected money and weight in a fixed footer. At small sizes use Buy/Sell tabs. | Can the player predict the result of selling two bundles and recognise reserved cargo before confirming? |

Create two greyscale arrangements for A and B first. Review at 1280×720 and 800×450. Paint one chosen arrangement per frame and add a 1920×1080 check. Keep all copy, prices, buttons and hit regions separate from paintings. Approval means a recorded selection and notes from the creative lead. A concept alone never authorises production.

## Screen and motion briefs

| Screen | Visual treatment and feedback |
|---|---|
| Travel and overview | Use terrain relief, directional shadows and tree clusters. Reduce foliage opacity over the company. Keep one banner at far zoom. On the illustrated overview retain discovered roads and towns, fade stale sightings and mask undiscovered land. |
| Road encounter | Pause camera motion. Keep both party positions behind a compact decision panel. Show visible numbers, terrain and the known cost of fleeing. Reuse for a merchant greeting with different actions. |
| Town interiors | Reuse a perspective grid and door anchors. Use a sign silhouette plus a label. Closed, unavailable, quest-ready and selected each need distinct states. On exit restore the same camera and focus. |
| Roster and equipment | Portrait rail, central layered fighter, equipment slots and comparison panel. Keep injuries, wages and deployment visible. Use keyboard slot swaps as well as dragging. |
| Skills, duties and relationships | Scroll the skill tree inside its panel. Use labelled prerequisite links, profession badges, portraits and short event entries. Keep the selected fighter visible when switching tabs. |
| Journal and reputation | Put objectives and deadline beside issuer portrait and seal. Pair each standing change with its cause. Show a route preview without exposing unknown enemies. |
| Camp | Ring of bedrolls around a low fire. Assign people to stations. Night watch shows time remaining, projected consumption and danger. Provide a still alternative to moving fire and drifting smoke. |
| Death, succession and occupation | Add a memorial portrait, successor comparison and replaceable town standards. Ownership changes preserve the building silhouettes used for navigation. |

Animate travel along the existing route with follower spacing based on distance travelled. Stop followers at halts and tighten spacing at bridges. Keep follower animation cosmetic. Do not give trailing figures separate collision or encounters. Test abrupt reversal, high speed and a camera jump. Use short fades between views and preserve instant input under reduced motion.

## Asset acquisition and production queue

Inventory the [characters](../docs/CHARACTER_CONCEPTS.md), [armour](../docs/ARMOUR_CONCEPTS.md), [environment](../docs/ENVIRONMENT_ASSETS.md) and [asset register](../assets/README.md) first. Mark missing source files and questionable rights. Existing concept sheets are candidates for reference only. The current battle rendering remains the baseline for silhouette comparisons. Do not import third-party game screenshots or extracted assets into the build.

These are proposed first-batch quantities, not a count of finished assets. Produce a single representative item from each row before committing the batch.

| Batch | Initial deliverables | Source and preparation | Ready when |
|---|---|---|---|
| A1 · World | 3 traveller silhouettes, 1 banner, 1 wagon, 1 patrol group, 2 settlement landmarks | Draw original miniature figures from approved silhouettes. Reuse current terrain geometry. Prepare 4 directions, 2 idle and 6 walk frames per traveller, 96 frames total. | Walk at 1x and 4x without sliding or changing identity on turns. Distinguish trader, enemy and player in greyscale. |
| A2 · Terrain | 2 ground textures, 3 tree clusters, reeds, rock, bridge, road junction, fog edge | Start with original procedural or hand-painted materials. Derive variants by changing clumps and wear, not only tint. | No obvious seams, misleading routes or unreadable party under canopies. |
| A3 · Town | 2 town paintings, 1 tavern interior, 1 reusable stall, 6 building signs and matching focus masks | Paint original layered scenes over a shared perspective grid. Use separate foreground, lighting, smoke and sign layers. | Every advertised service is selectable by pointer and keyboard with matching focus. |
| A4 · People | 2 recruit identities, 2 merchant portraits, 1 innkeeper and 1 issuer | Test Ines and Beric from the concept register. Draw original portraits and matching roster cutouts. Reuse approved battle gear where compatible. | Hair, scarf, shield and weapon agree across portrait, roster and travel view. No baked-in text. |
| A5 · Inventory | 6 trade icons, 1 parcel, 1 purse, 1 weight symbol, 1 reserved marker | Paint 256px masters with one light direction. Export 64px and inspect at 32px. | Linen and bandages remain distinguishable. Reserved goods cannot be mistaken for saleable stock. |
| A6 · Interface | 1 panel kit, 1 readable font family, 2 quest seals, 5 map markers, 1 camp illustration | Build scalable borders, consistent spacing and hover, focus, selected, pressed and disabled states. Prefer a bundled font with explicit redistribution rights. | Long names, maximum prices, error messages and tooltips fit without covering confirmation buttons. |
| A7 · Expansion | Remaining 4 towns, remaining 6 service signs, camp stations, faction standards, personal quest props and regional variants | Commission or produce only after the first trip passes. Reuse components where orientation and lighting match. | Each town is recognisable without its name. Art reflects control changes and shortages. |

**Cost control** — First use existing cleared project art and original drawing or procedural generation. For missing hero paintings, compare an original in-house concept with a commissioned sample. For generic textures, fonts and interface sounds, consider documented CC0 or commercially licensed sources. Record price, attribution, modification and redistribution terms before purchase. A licence must permit the intended desktop and downloadable web distribution. No purchases, commissions or licence approvals are assumed. Track labour separately from licence cost. Estimate the full batch from actual time on one approved sample including corrections, exports and QA.

**Character expansion** — After the first two identities, review male and female designs for each supported class. Build a fitting matrix across body, facing, gambeson, leather, mail, brigandine, plate and scale. Test a spear grip, a drawn bow and a shield at rest before mass production. Distinct statistics and abilities belong in approved gameplay data. A new portrait or costume must never silently change the rules.

## Files, rights and release

1. **Brief** — Give every asset a stable ID, screen, owner, quantity, target dimensions and reference. Track proposed, blocked, approved concept, production, integrated and verified separately. Record the approval date and reviewer.
2. **Sources** — Keep layered masters, palette and provenance together under the proposed assets/campaign/source folder or a linked private art archive if redistribution is restricted. Store author, source URL or generation record, licence evidence, allowed platforms, attribution and edits. Unknown rights block packaging.
3. **Export** — Use a proposed assets/campaign/runtime tree and a manifest mapping IDs to relative paths, dimensions, pivot, frame duration, facing, hit masks, version and fallback. Use lowercase paths. Start with 2560×1440 layered town masters and 1920×1080 runtime backgrounds. Export transparent sprites as padded PNG sheets. Follow the existing 96×96 frame and (48,80) pivot for battle-compatible tests. Do not rescale a portrait into a marching sprite.
4. **Integration** — Validate missing IDs, path case, duplicate names, out-of-bounds frames, blank sprites and required attribution. Package approved exports and required notices explicitly through tools/build_web.py. Exclude layered masters, review boards and unapproved concepts. Load town backgrounds on demand. Check the browser package independently of the desktop art folders.
5. **Acceptance** — Compare the same save at 800×450, 1280×720 and 1920×1080, mouse and keyboard, daylight and night. Inspect text clipping, pointer alignment, animation seams, contrast, fog leaks and transitions. Record cold download size, peak memory and frame times on desktop and browser. Use 30 FPS minimum and 60 FPS preferred as provisional targets. Mark browser verification pending until a real packaged build runs.
6. **Release evidence** — Archive contact sheets, approved compositions, before/after screenshots, manifest validation, licence notices and a short recording of the end-to-end trip. Reject any missing critical art or misleading placeholder. A clean checkout must reproduce the same package.

## Review schedule

- **Gate 1** — Creative lead selects the world and town compositions. No final painting yet.
- **Gate 2** — Approve four painted frames and one consistent recruit across scales. Lock typography, palette, camera angle and readable sizes.
- **Gate 3** — Play the complete two-town journey using the first asset batch. Fix navigation and performance before multiplying content.
- **Gate 4** — Approve regional expansion only after the repeatable export process, rights review, desktop checks and browser checks pass.
