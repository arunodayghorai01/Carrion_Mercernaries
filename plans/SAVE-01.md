# SAVE-01 - Campaign saves

Proposed for v0.3 on 23 December 2026. Blackwater Vale currently lasts one session. Each phase below has its own release checks.

## 1. Resume a journey

- Add Continue and Load Game to the title screen. Keep Campaign as the entry to a new game once Continue exists. Confirm before discarding unsaved progress. Disable Continue when no compatible save exists.
- Pause travel while the campaign menu is open. Offer Resume, Save Game, Load Game and Return to Title. Show Save and Leave, Leave Without Saving and Cancel when progress has changed. A failed save keeps the player in the campaign.
- Offer named manual slots, a separate quicksave and three rotating autosaves per campaign. Show company, day, hour, location or next stop, crowns, rations, save type and last saved time. Confirm overwrites and deletions. Continue opens the most recent valid compatible save across campaigns. Show a recovery notice if a newer save was skipped.
- Autosave after arrival and after resupply, once costs and time have settled. Allow manual saves on the road. Load paused at the last completed simulation hour. Discard fractional animation time and never advance time while the game is closed.

### State and storage

Persist campaign and slot IDs, schema and rules versions, world ID and road data version, absolute hour, food, crowns, last town, ordered remaining stops, hours into the current leg, stop-next request, selected destination and toll preference. Give towns stable IDs independent of display names and list order. Keep the original itinerary when a stop is pending. Derive the banner position from leg progress. A paid toll must never be charged again on resume.

Use per-user SQLite on desktop. Commit the snapshot, slot metadata and autosave rotation together. Keep a previous valid revision for recovery. On the web, use an IndexedDB transaction with the same logical fields and validation. Report success only after commit. Explain browser storage limits and offer validated portable export and import. Keep preferences independent of campaign slots.

Validate versions, route adjacency, leg progress, resource bounds and ID references before replacing live state. Preserve the original during migrations and reject unsupported newer versions with a clear message. Retain the active game on read errors. If storage is unavailable, warn the player and allow session play.

### Release checks

1. Depart Dunmere at 08:00 with 120 crowns and 36 food. Save seven hours into the fast Eastbank route. Restart and load paused at 15:00 with 108 crowns, 29 food and five hours left. Arrive at 20:00 with 108 crowns and 24 food. Compare against uninterrupted play.
2. Repeat on the toll-free route. Verify 18 hours, 18 food used and no toll. Save with Stop Next active and verify the company stops at the next town. Reload and cancel the stop to check the original itinerary.
3. Test empty slots, cancelled overwrite, two campaigns, four autosaves, quicksave isolation and resupply by work. Verify Continue after restart and browser refresh. Inspect keyboard and mouse navigation at 1280x720 and 800x450.
4. Interrupt a write, simulate full storage, corrupt the latest revision and try a newer schema. Verify recovery without losing the last valid save. Require a previous-version fixture and migration test for every schema change. Round-trip desktop and browser exports.

## 2. Persistent company and battle results

Add stable fighter and item IDs, equipment ownership, stash, formation, skills, wounds, morale, wages and casualties as those systems land. Save before battle and after resolution. Commit outcomes and a unique battle report ID together. Reload before and after combat and replay the same report twice. Verify one set of rewards, deaths and equipment transfers. Mid-battle saves require a separate decision.

## 3. Living world

Persist the generation seed, named random stream states, faction relations, moving parties, prices, active contracts, deadlines and event history. Compare an uninterrupted seven-day run against one reloaded midway. Require identical events, positions, balances and contract outcomes.


## Schema 19 merchant ration bundles

The company stores ration_lots in the same order as merchant purses (Dunmere, Greyford, road trader). Each store holds zero to twelve bundles. Migration through schema 18 initializes six, six and three bundles respectively without changing the party's food or regular cargo. Journey.food remains the only party ration counter. A successful trade updates food, merchant stores, both purses and the trade revision together. Older builds cannot load schema 19. Use a separate slot to retain a save for an older build.

The schema 18 fixture in tests/fixtures/blackwater-v18.json covers migration, desktop export, browser recovery and desktop reimport.


## Schema 20 wagon escort

Schema 19 and earlier receive an unaccepted Charcoal for the Wall offer. The stable charcoal:1 record preserves acceptance, optional raid, road arrival and receipt in order. A raid halves the provisional delivery fee. Only Highwatch pays, once. Decline and abandonment close the offer without a reward. Migration tests use tests/fixtures/blackwater-v19.json. Keep a separate older save for use in older builds.

## Schema 21 - regional patrol sightings

Store the last visible simulation tick per patrol ID during road and free travel. Reconstruct the historical location using the deterministic patrol route at that tick. Hidden patrols never update the record. Reject unknown IDs, defeated patrols and future ticks. A hollow regional marker lasts 24 hours (provisional) and has no combat action. Older saves start without observations. See tests/fixtures/blackwater-v20.json. Keep a copy of saves for older builds.

## Schema 22 - travelled ground

Keep a sorted set of travelled grid cells (20 columns and 12 rows, 48 map units per side). Older saves retain any sightings and start without a reconstructed route history. Reject duplicate, noninteger or out-of-bounds cells. This overview shading never changes live vision or patrol contact. See tests/fixtures/blackwater-v21.json.

## Schema 23 - Red Sash report

For accepted contracts record Rust's battle outcome immediately before the one-time patrol receipt. Distinguish fallen, routed off the field and explicitly allowed to flee. None grants custody or a second reward. Older paid jobs migrate to an unknown target outcome without changing the ledger. Test fixture tests/fixtures/blackwater-v22.json contains an actual prior receipt.

## Schema 24 - The Empty Ferry

Older saves start with an unaccepted Eastbank rescue (fixture tests/fixtures/blackwater-v23.json). Save extraction or ransom separately from the return receipt. Only a paid return unlocks the crossing. Restore time, supplies and payroll from the arrival checkpoint without replaying the trip.

## Schema 25 - False Weights

Migrate earlier campaigns with the investigation unopened. The v24 fixture contains a delivery receipt. Validate the receipt or delayed rumour at acceptance, both ledger entries in order and a single confirmed resolution. The saved purse and local standing already include any bribe.

## Schema 26 - Greyford contacts

The v25 fixture stops before deciding False Weights. Earlier saves gain two empty offers. Only the contact supported by the saved decision can accept. Store resolution time in progress for the truce boundary. Bridge refunds accompany the first paid road tick, never a resumed leg. One pack space is reserved until customs resolves the silk job. No payment, heat or standing changes are replayed on restore.

## Schema 27 - Closing a Greyford commission

Migrate active jobs unchanged (v26 fixture carries hidden silk). Only schema 27 supports the abandoned outcome. Keep its closing hour and one event. The earlier investigation decision, money and standing remain intact. Derive pack occupancy from the open job.

## Schema 28 - Tower survey

Migrate older campaigns with an unopened survey. Persist the first off-road discovery as a single surveyed event. A sale or public disclosure requires that event. The v27 fixture starts at Ashmill. Desktop recovery tests resume a partial march from the discovery autosave.

## Schema 29 - The Third Bell

Migrate the v28 Saltwick fixture with an unaccepted job. An open gate defence requires the corresponding interrupted Saltwick camp and a guard on each shift. Arrival at dawn qualifies for payment. Record escort expiry at dawn plus one hour even across larger updates. Never reapply the resident provisions, meals, wages or final payment on load.

## Schema 30 - Family seal

Earlier saves receive an unopened recovery request. Test fixture v29 starts at Highwatch. Count one recovered seal in pack space until handover. Validate that both return and evidence require one recovery, reject competing outcomes and keep silk occupancy separate.

## Schema 31 - Siege grain

The v30 fixture begins before capture. Preserve the issuer through occupation and record one delivery hour or the actual relief boundary on expiry. The escrow field counts a single bundle retained by the occupying force. Town donations enter the ration ledger only. Neither can be applied again after reload.
