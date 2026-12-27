# Campaign progress

25 December 2026 | First two-town prototype verified locally. No active writer. This is the resume point for the scheduled campaign job. Read current code and log.md before changing anything. The working tree contains substantial unrelated work. Preserve it.

## Playable now

Play.cmd -> C -> T in Dunmere. Hire Ines or Beric, trade five goods, take The Sealed Roll, inspect the roster and rest. Return to the map with Esc. X clears the target, Right selects Greyford from Dunmere, Enter starts travel. T at Greyford for turn-in and resale. Test trip in tests/test_town.py reaches 114 crowns and 28 rations at dawn. Rations still use B. Other towns have basic roster and rest only. Art is a local prototype with a map fallback. No web distribution of concept sheets.

## Next development queue

1. Implement SAVE-01 for the existing data, starting with versioned validated snapshot round-trips and migration tests. Include Journey, March partial progress, patrols, company, stock, cash, payroll, deadline and paid flag. Do not serialize pygame objects. Add atomic desktop storage and a tested UI to save and resume paused. Follow with browser parity and recovery cases.
2. Preserve stable fighter identities, injuries, equipment, battle report IDs and roster outcomes across ambushes. Currently hired fighters participate but return fresh. Connect inventory and formation. Validate one-time rewards.
3. Continue plans/CAMPAIGN.md stages 2 through 5 and related content and art plans. Complete each acceptance scenario before marking a package complete. Keep unreleased artwork optional. Record next steps and tests here each run. No automatic publishing, purchases or pushes.

Checks so far: 227 pytest tests passed. Final hint and quote adjustments rechecked with 13 town/atlas tests and Ruff. Visual checks at 800x450 and 1280x720. Live browser and unattended execution not verified.

## SAVE-01 checkpoint - 25 December 2026

Desktop quickslot implemented. On the map outside town panels and encounters use F5 or F9, then Y or Esc. Reopen Campaign with C before loading. The previous valid revision is kept. UI restores paused. Session-only wording above predates this checkpoint. See src/carrion/campaign/snapshot.py, desktop_save.py, src/carrion/ui/atlas.py, tests/test_campaign_save.py, tests/fixtures/blackwater-v1.json and README.md. Local tests passed including the interrupted-write fixture. No active writer.

Next increment: build named desktop slots and metadata alongside the quickslot, including a migration test preserving an existing quicksave database and schema-one fixture. Then title Continue, autosave rotation, browser IndexedDB and portable interchange. Preserve the original slot until a replacement commits. No actual earlier campaign schema existed. Keep battle consequences, broader company persistence and regional work queued as above.

## 2026-12-25 - SAVE-01 named desktop storage

src/carrion/campaign/desktop_save.py adds save_manual(path, state, campaign, name, expected_head=...) and manuals(path, campaign). Caller supplies stable campaign ID and case-sensitive slot name. Creation defaults to no overwrite. Confirm with the listed head revision. SQLite adds manual rows atomically, retains previous readable state and leaves legacy quicksave rows untouched. Listing returns decoded snapshots and UTC timestamps, flags recovery and omits unreadable or incompatible slots. No snapshot schema change.
tests/test_campaign_save.py covers legacy database with schema-one fixture, same name across campaigns, stale confirmations, recovery and unchanged quicksave. 7 save tests and 234 full tests passed, Ruff clean, graphify-out/ refreshed locally. No visual changes or browser checks. Next add campaign identity wiring and a reversible manual slot picker with overwrite confirmation and explicit unavailable-slot feedback before Continue. F5/F9 remain quickslot only.

## 2026-12-25 - SAVE-01 desktop manual picker

src/carrion/ui/atlas.py and src/carrion/ui/save_picker.py add a reversible F6 map panel with named saves, revision checks, paused restore, recovery warning and mouse controls. README.md documents keys. tests/test_campaign_save.py covers a hired companion en route to Greyford, cancellation and mouse loading in a fresh Atlas. 235 pytest tests passed, Ruff clean. Inspected rendered picker at 1280x720 and confirmation at 800x450. graphify-out/ refreshed. Desktop only, single blackwater-vale campaign namespace. Unreadable slots omitted. No browser or live window check. Next add title Continue with reliable ordering across quick and manual saves, then rotating autosaves.

## 2026-12-25 - SAVE-01 Continue, automatic rotation and desktop transfer

main.py, src/carrion/ui/title.py, src/carrion/ui/atlas.py and src/carrion/ui/save_picker.py connect desktop Continue [R], confirmation over a live journey, disabled empty state, paused recovery and read-only F6 autosave browsing. Arrival and successful resupply settle payroll before writing. src/carrion/campaign/desktop_save.py tracks commit order in SQLite history and keeps three automatic snapshots per campaign separately from manual and quick saves. Dated legacy manual saves outrank undated legacy quicksaves. Schema-one JSON unchanged. tools/campaign_transfer.py and README.md cover create-only export and import.
tests/test_title.py and tests/test_campaign_save.py cover keyboard/mouse routing, empty state, rotation, isolation, corrupt heads, arrival, work and older autosave loading. Full suite 238 passed. Added portable test afterwards, passed separately. Ruff clean. Fresh-process fixture import/export and paused resume at 11 with Ines passed in temporary storage. Inspected title and F6 renders at 1280x720 and 800x450. graphify-out/ refreshed. No live browser or interactive window check. Desktop UI still uses a single campaign namespace. Next implement IndexedDB transactions and browser transfer, then campaign management and persistent battle results. No art decisions changed.

## 2026-12-25 - UX-01 A5 roadmap validation

tools/simulation/profile_frames.py now checks actual spectator activity, resets each phase and supports configurable samples and hidden runs. src/carrion/audio/combat.py drops invalid cached sounds on device loss. tests/test_combat_audio.py reproduced the playback exception and now passes. docs/BATTLE_BASELINE.md records Windows 1080p results. Preview, 1x and 4x p95 were 15.20, 17.76 and 20.86 ms over 1200 frames each. Missing SDL driver check passed. Full pytest 240 passed, Ruff clean, graphify-out/ refreshed. No game visuals changed. A5 remains open for visible timings, physical controls and listening. Next profile render and scaling separately. Campaign checkpoint unchanged, browser persistence still pending.

## 2026-12-25 - SAVE-01 isolated browser storage prototype

tools/campaign_store.js exposes openValeStore(validate) with read(campaign), write(campaign, kind, slot, body, expectedRevision) and close(). Validation must return true synchronously. IndexedDB commits newest-first records per campaign, retaining two revisions per quick/manual slot and three autosaves. Expected revision defaults to create-only for quick/manual saves. Success waits for commit.
tests/campaign_store.html passed in isolated headless Edge over loopback with a stub validator. Verified concurrent creation conflict, invalid input rejection, fallback retention, rotation, isolation and reopen. README pytest 240 passed, Ruff clean, graphify-out/ refreshed. No game visuals changed. No gameplay integration or schema change. Next bridge Pygbag to Snapshot.decode, test the actual Greyford fixture and corrupt-head recovery, then wire browser save/resume and portable transfer. Desktop checkpoint unchanged.

## 2026-12-25 - CAM-01 / CAM-05 recruit recovery

main.py and src/carrion/campaign/encounter.py bind available recruits to ally slots, checkpoint desktop encounters before and after combat and apply a company-local battle sequence once. src/carrion/campaign/company.py and src/carrion/ui/town.py keep Fallen or Lost hires on payroll but out of battle until successful town rest. src/carrion/campaign/snapshot.py writes schema 2 and migrates schema 1 with no recovering hires and zero resolved encounters. Withdrawal without a final report applies the existing gold penalty only.
tests/test_encounter.py, tests/test_browser_save.py and tests/test_campaign_save.py cover real reports, migration, duplicate rewards, stale seeds, roster and transfer. 32 focused tests passed including atlas and town. Ruff clean. Inspected build/roster1280.png and build/roster800.png. graphify-out/ refreshed. Automatic approval review blocked full-suite verification due to an external Visual Studio telemetry connection with unknown payload. Do not retry that action without resolving the risk. Founders, equipment and formation remain pending. Next extend stable identity to founders. No permanent deaths, web autosave or art changes.

## 2026-12-25 - CAM-05 founding soldiers and mixed casualties

src/carrion/campaign/company.py defines permanent company-local founder-1, founder-2 and founder-3 (sword, spear and bow). src/carrion/campaign/bandits.py and encounter.py field ready IDs in order and reconcile every ally by frozen slot. src/carrion/campaign/snapshot.py accepts founder IDs in schema 2 recovery lists. Earlier saves imply healthy founders. Older readers cannot load saves with wounded founders. src/carrion/ui/town.py shows readiness and rest status. src/carrion/ui/atlas.py blocks empty fights while preserving Evade. No permanent deaths or changes to automatic testing or manual controls.

tests/test_encounter.py covers mixed casualties through reload, shifted slots, rest and zero-ready keyboard/mouse handling. 38 tests passed across encounter, campaign_save, browser_save, town, atlas and title. Ruff and pip check clean. Graphify updated. Headless main.py (Play.cmd target), simulated C, T and roster click with injected founder injury, inspected scaled build/founders1280.png and build/founders800.png. No physical desktop or WASM playthrough. Full suite still deferred due to prior telemetry review. Next persist equipment by soldier ID with save migration and validation, then formation and reserves.

## 2026-12-25 - CAM-05 Issued gear

src/carrion/campaign/company.py assigns each issued item one owner by permanent ID. src/carrion/ui/town.py lets players swap weapons and armour, stow and transfer shields through Company. Two-handed swaps stow conflicting shields. src/carrion/campaign/snapshot.py upgrades schemas 1 and 2 to 3 with original kits and rejects incomplete or conflicting assignments. bandits.py and encounter.py use these kits and reject stale ownership. Durability remains battle-local.

tests/test_encounter.py covers migration, mixed kit, deployment, withdrawal, reload and malformed owners. tests/test_campaign_save.py and local tests/test_browser_save.py use a future version sentinel. 39 focused tests passed locally and 35 with isolated checkpoint sources. Ruff clean and Graphify updated. Headless main.py C > T > Company > Spearman > Swap weapon > Claymore confirmed shield stowed at build/kit800.png and build/kit1280.png. Full suite deferred due to unresolved telemetry review. No hardware or WASM run. Next persist formation order and reserves.

## 2026-12-25 - CAM-05 Deployment order and reserves

src/carrion/campaign/company.py keeps ordered field slots separate from roster and payroll. Reserves keep their equipment and wages. Recovering members skip combat without losing their place. src/carrion/ui/town.py adds keyboard and mouse slot swaps, reserve and rejoin in Company. src/carrion/campaign/snapshot.py migrates schemas 1 to 3 to schema 4 with original order, preserving existing gear. Deployment uses existing Merchant's Road spawn positions, not custom tile placement.

tests/test_encounter.py checks migration, order, reserve swaps, wounds, payroll, kit, invalid formations, stale reports and distinct non-rock positions. 40 focused local tests passed and 36 isolated checkpoint tests passed. Ruff clean and Graphify updated. Headless main.py C > T > Company mouse swap and reserve, plus keyboard Visit check, confirmed spear first and archer in reserve. Inspected build/formation800.png and build/formation1280.png. No hardware or WASM run. Full suite deferred due to telemetry review. Next verify repeated journeys across desktop and browser saves with gear and reserves, then CAM-06 finite trade.

## 2026-12-25 - CAM-01 Repeated resumes

tests/test_campaign_save.py resumes each boundary twice in SQLite with permanent gear and reserves. Replaying delivery, payroll and victory leaves balances unchanged. The 12-crown toll is paid once and a halted overland march finishes identically. Local tests/test_browser_save.py runs the same journey through Python browser recovery. 42 focused tests passed locally and 37 on isolated checkpoint sources. Ruff clean. Browser runtime, hardware and full suite remain unverified due to missing WASM runtime and earlier telemetry review. Next CAM-06 fixed quotes and load limits.

## 2026-12-25 - CAM-06 Finite town markets

src/carrion/campaign/company.py validates a complete buy or sale before changing either purse or inventory. Quotes bind prices, time, town, stock, cargo, cash and revision. Fixed provisional load limit 20, iron 3, tools 2, all other bundles and sealed parcels 1. Existing overweight cargo may be sold. src/carrion/campaign/snapshot.py migrates schemas 1-4 to 5 with trade revision zero. src/carrion/ui/town.py shows limits, projected load and balance, refusal reasons and maximum purchase. Single-good town UI with multi-good checkout supported in simulation.

tests/test_town.py, tests/test_campaign_save.py and tests/test_encounter.py cover atomic rejection, stale quotes, click confirmation, same-stall losses for every good in both towns, migration, reload and resale. 45 local focused tests and 40 isolated checkpoint tests passed. Python browser recovery twice after a sale rejected its stale quote. Ruff and pip check clean. Graphify refreshed. Headless main.py C > T > Market > Iron > maximum > buy confirmed six iron, 72 crowns and load 18/20. Inspected build/market800.png and build/market1280.png. Full suite deferred per telemetry review. No hardware or live WASM run. Next CAM-06 travelling trader and later regional restocking.

## 2026-12-25 - CAM-06 Travelling trader

src/carrion/campaign/company.py tracks a single trader on the six-hour Dunmere to Greyford road, departing Greyford at 08:00 and reversing at each end. Provisional constants set 45 crowns, 3 of each good and load 32. src/carrion/ui/atlas.py shows T or click during contact. src/carrion/ui/town.py uses the existing quote and market flow, Esc returns to paused travel and Space continues. No combat, rewards or restocking on contact. src/carrion/campaign/snapshot.py adds independent inventory in schema 6.

tests/test_town.py checks contact at 11:00, rejection, return trip, no change in patrol state, reload twice and stale quotes. tests/test_campaign_save.py and tests/test_encounter.py retain legacy migration fixtures. Schema 5 manually upgraded. 47 focused tests passed locally and 42 isolated. Ruff clean, Graphify updated. Inspected simulated main.py road contact and purchase at build/trader2-800.png and build/trader5-1280.png. Live hardware and WASM remain untested. Full suite deferred for prior telemetry review. Next CAM-07 delivery journal and outcomes.

## 2026-12-25 - CAM-07 The Sealed Roll journal

src/carrion/ui/atlas.py and town.py open a paused journal via J or click. It lists issuer, destination, fee, remaining time and return conditions. src/carrion/campaign/company.py records one final outcome. Refusal and early return require confirmation in Dunmere. An overdue parcel still occupies space until returned without payment. src/carrion/campaign/snapshot.py schema 7 preserves existing paid receipts. Older saves cannot distinguish a past unpaid return from a fresh offer.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, journal pause, cancellation, refusal, abandonment, expiry, return, exact deadline payment and two reloads with no extra payout. 51 focused local tests and 46 isolated checkpoint tests passed. Ruff clean and Graphify refreshed. Inspected headless main.py journal click at build/journal-800.png and build/journal-1280.png. Hardware and live WASM untested. Full suite deferred for prior telemetry review. Next separate reusable contract templates from saved instances and extend journal beyond this delivery.

## 2026-12-25 - CAM-07 Contract templates and receipts

src/carrion/campaign/contracts.py separates The Sealed Roll and The Red Sash templates from stable company-local instances. company.py, encounter.py and snapshot.py save issuer, fallback, targets, acceptance, deadline, progress, ending, escrow, events and receipt in schema 8. Older saves preserve delivery outcomes and already defeated targets. src/carrion/ui/town.py offers the bounty at Eastbank and a second journal page. Defeating the Red Sashes credits only the existing 35-crown patrol fee. Live capture and employer clues await prisoner support.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, refusal, abandonment, expiry, pre-cleared targets, victory replay after two loads and inconsistent records. 54 focused tests passed locally and 49 isolated. Ruff clean and Graphify refreshed. Inspected simulated main.py build/sash-800.png and build/sash-1280.png. No hardware or WASM playthrough. Full suite deferred for prior telemetry review. Next CAM-08 split watches and interruption.

## 2026-12-25 - CAM-08 Interruptible town rest

src/carrion/campaign/company.py, src/carrion/ui/town.py and atlas.py preserve one-step rest and add optional split watches with at least three hours to dawn. Pause one hour into the second watch. Only the completed first watch spends a ration. T resumes the decision. Leave early without recovery or finish for one more ration, dawn wages and recovery. Desktop autosaves both transitions. src/carrion/campaign/snapshot.py schema 9 validates paused camp time and location. Earlier saves start outside camp.

tests/test_campaign_save.py and tests/test_encounter.py check migrations, interrupted rest, blocked travel, both exits, two reloads, no repeated healing or wages, low rations and invalid times. 57 focused local tests and 52 isolated checkpoint tests passed. Manual schema 8 migration and Python browser recovery passed. Ruff, pip check and Graphify update passed. Inspected simulated main.py with temporary saves at build/camp4-800.png and build/camp6-1280.png. No physical desktop or live WASM run. Full suite deferred for prior telemetry review. Next assign distinct duties per soldier per watch. This first slice has safe town rest only, no raids or disputes.

## 2026-12-25 - CAM-08 Individual watch duties

src/carrion/ui/town.py offers Watch 1 and Watch 2 assignments under Camp. Select an assigned soldier again to clear. src/carrion/campaign/company.py enforces one duty per present, healthy member per watch, including present reserves. encounter.py removes injured soldiers from planned duties. snapshot.py schema 10 migrates existing saves with empty schedules. A completed watch uses one herb bundle instead of a ration for cooking, converts linen to bandages for crafting and can treat one casualty with bandages already on hand. Missing materials skip work. Inspecting gear and guarding safe towns reserve time only. No persistent gear wear or danger added here.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, assignment conflicts, keyboard controls, early leave, completed work, interrupted saves, repeat loads, single payroll and recovery. 60 focused tests passed locally and 55 isolated. Ruff clean and Graphify refreshed. Inspected headless main.py duty picker at build/duty7-800.png and build/duty7-1280.png. No hardware or live WASM playthrough. Full suite deferred for prior telemetry review. Next safe camp interruptions and disputes before regional economy.

## 2026-12-25 - CAM-08 wage dispute

src/carrion/campaign/company.py previews actual dawn payroll and pauses the second watch for a shortfall when at least three hours remain. src/carrion/ui/town.py previews payment and arrears. Leave to find funds or carry debt to dawn. Shorter rests explicitly show the debt choice up front.

tests/test_campaign_save.py verifies both decisions across repeated desktop reloads, completed work, healing and later debt collection once. 62 focused local tests and 57 isolated passed. Ruff and pip check clean. Graphify refreshed. Inspected headless main.py with temporary saves at build/wages4-800.png and build/wages6-1280.png. Full suite deferred for prior telemetry review. No hardware or live WASM run. Next strengthen interrupted watch handling and regional supply dependencies.

## 2026-12-25 - CAM-08 meal reservations

src/carrion/campaign/company.py, snapshot.py and src/carrion/ui/town.py count only outstanding watches, substituting available herbs for assigned cooks. The preview and save validator now agree when the first watch uses the last ration. tests/test_campaign_save.py checks partial and fully supplied cooks, short stocks, early departure, resume and invalid remaining meals. 65 focused local tests and 60 isolated passed. Ruff and pip check clean, Graphify refreshed. Inspected temporary headless main.py at build/meals4-800.png and build/meals6-1280.png. Hardware, WASM and the full suite remain unverified. Next CAM-09 finite production and shipment accounting.

## 2026-12-26 - CAM-09 finite supply between Dunmere and Greyford

src/carrion/campaign/{supply,company,snapshot}.py and ui/town.py track provisional linen and tools flows, schema 11 and shortage prices. tests/test_campaign_save.py and test_encounter.py cover migration, seven-day disruption, delivery and loss replay, elapsed parity and two profitable trading round trips without patrols. 68 focused local and 63 isolated tests passed, Ruff and pip check passed. Inspected headless main.py shortage list at 800x450 and quote at 1280x720. Full suite, physical display and WASM unverified. Next show inbound cargo and delays. Live raids and war still need event sources.

## 2026-12-26 - CAM-09 market arrival report

src/carrion/ui/town.py shows the inbound load, origin and due time or delay at the two markets. tests/test_town.py verifies both directions, trader exclusion, read-only preview and removal after delivery. 69 focused local and 64 isolated tests passed, Ruff and pip check passed. Inspected main.py at 800x450 with a simulated closure. Full suite, physical display and WASM remain unverified. Next connect road events to shipment losses and delays, then check net trading income with live travel costs and patrols.

## 2026-12-26 - CAM-09 patrol disruptions and trading costs

src/carrion/ui/atlas.py and campaign/company.py delay imports at affected road endpoints for a provisional 72 hours per fresh patrol contact. tests/test_campaign_save.py checks a real Bridge Wolves encounter, shortage and one recovery, plus hourly reload parity with two evasions. Two direct round trips net +8 crowns after Ines and full reprovisioning. The Eastbank detour nets -8 (40 margin less 24 tolls, 4 payroll and 20 provisions). Long-term income remains unproven. 72 focused local and 67 isolated tests passed, Ruff and pip check passed. No layout changes. Full suite, hardware and WASM pending. Next CAM-10 local warrants and restitution. War and direct cargo theft still need event sources.

## 2026-12-26 - CAM-10 local warrant foundation

src/carrion/campaign/{company,snapshot}.py and ui/town.py separate town standing, faction scores and local heat in schema 12. A reported theft with a witness changes local standing and heat. Payment costs a provisional 10 crowns per point. tests/test_campaign_save.py and test_encounter.py cover migration, sale preserving warrant, wrong jurisdiction, insufficient funds, stale amount and reload after payment. 73 local and 68 isolated focused tests passed after correcting legacy migration order. Ruff and pip check passed. Inspected main.py with injected warrant at 800x450 including a contract deadline and payment. Full suite, hardware and WASM pending. Next connect live witnessed choices and faction consequences with previews. No playable theft source yet.

## 2026-12-26 - CAM-10 witnessed market theft

src/carrion/campaign/company.py and ui/town.py offer a provisional guild merchant encounter in Dunmere and Greyford. Inspect before choosing. Taking one herb changes real stock, town standing, local heat and guild reputation. tests/test_campaign_save.py checks preview, transfer, sale, reload, payment and stale replay. 74 focused local and 69 isolated tests passed. Ruff passed after import sorting and targeted retest, pip check passed. Inspected main.py at 800x450 through theft and local payment. Full suite, physical display and WASM pending. Next shared histories. Pursuit and permits remain open.

## 2026-12-26 - CAM-11 first shared treatment and personal favor

src/carrion/campaign/{company,snapshot}.py and ui/town.py record first completed treatment per patient and medic pair in schema 13. The patient can return one bandage for a provisional loyalty point once. tests/test_campaign_save.py and test_encounter.py cover replay, legacy defaults and interrupted versus continuous watch timing. Fixed the initial timestamp mismatch by recording watch boundaries. 75 focused local and 70 isolated tests passed, Ruff and pip check passed. Inspected main.py roster favor and result at 800x450 with seeded memory. Full suite, hardware and WASM pending. Next connect rescues and unpaid wages to relationships. Permanent death and succession remain undecided.

## 2026-12-26 - CAM-11 rescue and payroll memories

src/carrion/campaign/{company,encounter,snapshot}.py and ui/town.py save the first victory rescue per pair (first survivor helps fallen allies, excluding lost soldiers) and first missed payroll per hire in schema 14. Loyalty gains one per rescue pair and loses one while pay remains outstanding. Returning a medic favor can be undone if pack space allows. tests/test_campaign_save.py and test_encounter.py check repeated loads, settlement and undo without duplication. 76 focused local and 71 isolated tests passed, Ruff and pip check passed. Inspected seeded main.py roster rescue and favor undo at 800x450. Full suite, physical display and WASM pending. Next CAM-12 settlement identity. Permits, pursuit, richer rivalries and gated succession remain open.

## 2026-12-26 - CAM-12 settlement identity and control

src/carrion/campaign/{company,snapshot}.py and ui/town.py save control revisions separately from stable town IDs in schema 15. tests/test_campaign_save.py and test_encounter.py cover migration, scripted Greyford transfer mid-delivery, stale takeover rejection, inventory and party preservation, supplies and one payment from the new authority after reload. 77 focused local and 72 isolated tests passed, Ruff and pip check passed. Inspected scripted Greyford and contract screens through main.py at 800x450. Full suite, hardware and WASM pending. Next rival road activity, reports and live changes of control. No autonomous occupation or resident simulation yet. CAM-10 permits and pursuit remain queued.

## 2026-12-26 - CAM-12 autonomous Greyford siege

src/carrion/campaign/{company,snapshot}.py and ui/town.py run one provisional rival campaign from hour 222 with a day of road disruption and two days of occupation. Schema 16 defers it on older saves. tests/test_campaign_save.py and test_encounter.py verify hourly reloads during takeover, one parcel payment, continued provisioning and return to Dunmere, delayed linen delivery and restored council. 78 focused local and 73 isolated tests passed, Ruff and pip check passed. Inspected main.py at 800x450 with accelerated time. No separate Greyford resident roster exists to verify. Full suite, hardware and WASM pending. Next local permits and pursuit. Rival strategy and map heraldry remain open.

## 2026-12-26 - CAM-10 local passage and pursuit

src/carrion/campaign/{company,snapshot}.py and ui/{town,atlas}.py offer a provisional 3-crown local permit or a one-time 2h pursuit on departure per warrant. Only restitution removes heat. Schema 17 saves passage status. tests/test_campaign_save.py and test_encounter.py cover road and cross-country resumes, jurisdiction, permit replay and payment. 81 focused local and 76 isolated tests passed, Ruff and pip check passed. Fixed stale permit warning found at 800x450 and replayed main.py theft through payment. Full suite, physical display and WASM pending. Next standing discounts, resident persistence and rival reports on map. Death, succession and final art decisions deferred.

## 2026-12-26 - CAM-12 merchant records and player relief

src/carrion/campaign/{company,snapshot}.py and ui/{atlas,town}.py add schema 18 merchant IDs with trade counts, a provisional map pennant and a siege response. Net sales of two linen to Greyford before capture repel the rival and grant local and guild standing once. tests/test_campaign_save.py and test_encounter.py cover buyback, both outcomes, preservation and reload. 83 local and 78 isolated focused tests passed, Ruff and pip check passed. Moved the pennant clear of the wagon after main.py inspection at 800x450. Residents limited to two merchants. Next discounts and travel speed parity. Physical display, audio, full suite and WASM pending.

## 2026-12-26 - CAM-10 standing discounts and CAM-02 speed parity

src/carrion/campaign/company.py and ui/town.py offer one crown off with positive guild and local standing and no local warrant. tests/test_campaign_save.py checks stale quotes, same-stall loss, reload and one identical 1x/4x journey including Bridge Wolves at hour 17. 85 local and 80 isolated focused tests passed, Ruff and pip check passed. Inspected accelerated main.py discount at 800x450. Separately 24 local lifecycle, orders and combat audio tests passed with dummy drivers.

Reviewed CAM-01 through CAM-12, ROADMAP, docs/BATTLE_BASELINE and FUTURE_FEATURES. Further acceptance work includes CAM-02 concealment, CAM-03 return selection, CAM-04 hiring capacity, CAM-08 raids and CAM-11 relationships. A5 visible performance, pointer and listening checks, full suite and WASM remain open. Permanent death, succession and final art remain gated.

## 2026-12-26 - CAM-03 return selection

src/carrion/ui/town.py restores the selected product and building on Back. tests/test_town.py checks Herbs to Market to town to the same map state with no clock change or automatic re-entry. Kept confirmation defaults after the initial broad fix broke refusal navigation. 86 local and 81 isolated focused tests passed including refusal, Ruff and pip check passed. Inspected highlighted Market in main.py at 800x450. Next CAM-02 terrain visibility and CAM-04 recruitment limits. Full suite, physical device and browser runtime pending.

## 2026-12-26 - CAM-02 woodland sight and peak obstructions

src/carrion/campaign/{overland,bandits}.py share terrain centers with rendering/vale.py. Woodland and peaks screen patrol markers, alerts and scouting beyond provisional close contact. ui/atlas.py explains rejected peak or water orders. tests/test_atlas.py checks concealed Wolves, rejected crossing preserving orders and identical free-march contacts at 1x and 4x. 88 local and 83 isolated focused tests passed, Ruff and pip check passed. Compared hidden and visible Wolves in main.py at 800x450. No separate ranged patrol targeting exists. Cover uses approximate terrain clusters. Next recruitment capacity. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-04 final recruitment slot

src/carrion/campaign/company.py and ui/town.py use a provisional five-person roster including wounded and reserves. The inn removes hired IDs and displays remaining capacity. tests/test_town.py checks cancellation, full roster rejection, double-click and two reloads. 89 local and 84 isolated focused tests passed, Ruff and pip check passed. Inspected main.py inn before and after hiring Beric at 800x450. Two named candidates only, no rotating pool yet. Next inspect incomplete watch outcomes. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-08 watch supply forecast

src/carrion/campaign/company.py and ui/town.py project watch-start herbs, linen and bandages using an isolated first watch. tests/test_campaign_save.py checks preview purity, paused reload, no same-watch use of freshly crafted bandages and one second-watch treatment. 90 local and 85 isolated focused tests passed, Ruff and pip check passed. Inspected main.py second-watch screen at 800x450. Next assess field-camp danger and guard duties outside town shelter. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-08 halted field camp

src/carrion/campaign/bandits.py and ui/{atlas,town}.py offer T at a cross-country halt. Provisional hourly patrol checks interrupt an unguarded watch. Assigned guards conceal camp. Fight and Evade remain manual. Only completed watches spend supplies or treat injuries, with no free field recovery. Existing contact saves need no schema change. tests/test_campaign_save.py checks first and second watch raids, safe town, guard protection, evasion, reload and one battle payout. 93 local and 88 isolated focused tests passed, Ruff and pip check passed. Inspected accelerated main.py warning and encounter at 800x450. Next audit saved travel and interruption boundaries. Physical display, full suite and WASM pending.

## 2026-12-26 - CAM-01 save after evasion

Reproduced desktop Continue restoring the Bridge Wolves after evading a field raid. src/carrion/ui/atlas.py now checkpoints after Evade. tests/test_campaign_save.py loads the raid, evades through dawn and resumes twice with 86 crowns, 35 rations, 11 movement ticks and no active encounter. 94 local and 89 isolated focused tests passed, Ruff and pip check passed. No UI layout change. Next verify field interruptions through browser persistence. Full suite, physical device and WASM remain open.

## 2026-12-26 - CAM-01 browser interruption recovery

Reviewed local browser slot and transfer code in main.py, ui/{atlas,web_slot}, campaign/browser_save and tools/{campaign_store.js,build_web.py}. A resumes the last autosave with confirmation. S/L quicksave and I/O portable transfer remain separate. tests/test_browser_save.py and test_web.py cover the staged Python entry point, double recovery, evasion through payroll and manual slot isolation. 97 local and 97 isolated focused tests passed, Ruff, pip check and Node syntax passed. tests/web_quickslot.html passed in isolated loopback Edge. Inspected simulated browser controls and resume at 800x450. No local CDN WASM runtime available, existing dist archive untouched. Full suite and hardware remain pending. Next hidden enemy and battle lifecycle audit.

## 2026-12-26 - UX-01 hidden 6v8 battle information

tests/test_lifecycle.py compares standard and tactical six-versus-eight fixtures after relocating and renaming a hidden enemy. No targeting, preview, frame, AI choice, message or journal differences in either case. 58 local and 58 isolated focused tests passed including lifecycle, controls, awareness, orders, skirmish and audio. Ruff and pip check passed. Next isolate drawing, scaling and presentation timings. Physical input, live audio and full-suite review pending.

## 2026-12-26 - UX-01 6v8 performance and eligibility

src/carrion/combat/skirmish.py checks a single enemy for attack eligibility. tests/test_lifecycle.py reconciles against full visibility on both sides. tools/simulation/profile_frames.py separates update, drawing, scaling and flip. docs/BATTLE_BASELINE.md records hidden 1080p runs of 1200 frames per phase per ruleset. 106 local and 106 isolated tests passed, Ruff and pip check passed. Peak phase p95 was 10.08 ms with dummy audio. Live performance, physical controls, full suite and WASM remain unverified. Next release fixtures and launch guidance.

## 2026-12-26 - Desktop release fixture and campaign save guide

Ran main.run in isolated SDL dummy subprocesses at 800x450 and 1280x720. Scaled clicks from title through squad counters, map and deployment produced six allies, eight opponents and no delegated fighters. Inspected both frames. Checked launcher contents and version caption. Updated browser recovery keys and deployment guidance. Release and battle selection passed 61 tests locally and 61 in the review copy. Ruff and pip check passed. Physical display, audio and clean installed launch remain open. Next check market basket acceptance.

## 2026-12-26 - CAM-06 multi-item market checkout

Market > Trade several goods opens a buy or sell basket at town and road stalls. Click or Right adds, right-click or Left removes, Back discards. The projected balance and load use the same validation as confirmation. Tested cancellation, stale balance rejection, double confirmation, snapshot round trip and loss on immediate resale at both markets. Existing stock, merchant, pack and price rejection cases passed. Inspected 800x450 market and purchase frames. Campaign selection 98 passed locally and 98 in the review copy. Ruff and pip check passed. Next audit contract journal acceptance and deadlines.

## 2026-12-26 - CAM-07 overnight cutoff and journal

Dunmere previews the exact delivery day and hour before accepting. The active journal identifies the final hour. Bounty road and fee text now read the target patrol. Tested acceptance at 21:00, arrival and reload at 05:00 versus 06:00 next day, repeated turn-in and two further reloads. Only the on-time branch paid once. Inspected contract and journal at 800x450. Campaign selection 100 passed locally and 100 in review. Ruff and pip check passed. Live prisoner alternative still needs a capture outcome. Next independent check is camp cost preview across dawn.

## 2026-12-26 - CAM-08 field camp preview at first interruption

Field camp distinguishes supplies required to start from meals used before the first unguarded raid. Wages, duration and parcel warnings use the predicted stop hour. Verified a 05:00 raid and guarded 06:00 dawn with a cook, including no preview mutations and displayed costs equal to actual spending. Inspected both at 800x450. Campaign selection 102 passed locally and 102 in review. Ruff and pip check passed. Next check long-run regional stock conservation and recovery.

## 2026-12-26 - CAM-09 seeded active market conservation

Seeds 3, 17 and 41 ran 30 dawn cycles of Dunmere-Greyford trade, road delays, shipment interception, repeated event rejection and provisioning. Checked cash, physical inventory, manifests and company trade counters each day. Daily snapshot reload matched uninterrupted execution. Both shortages cleared after eight quiet days. Campaign selection 105 passed in each copy. Ruff and pip check passed. This fixture drives the market and travel model. Full regional food production remains outside the two goods simulated. Next audit legal passage and local standing under saved jurisdiction changes.

## 2026-12-26 - CAM-10 local passage across changes of ruler

Greyford warrant view names the authority, passage status, remaining balance and standing after payment. Theft shows both standing changes. Tested permits and pursuit through rival occupation and council restoration with SQLite saves at both transitions. No duplicate cost or delay. Local restitution preserved Dunmere heat and guild reputation and restored eligible pricing. Inspected at 1280x720 and 800x450. Campaign and desktop launch selection 110 passed locally and 110 in the review copy. Ruff and pip check passed. Next check CAM-11 personal history under repeated care and roster changes.

## 2026-12-26 - CAM-11 shared history and reserve favors

Company > soldier > Shared history and favors now lists each helper separately, with care time, rescue record, missed pay and individual reversible favors. Reproduced an open visit retaining the old roster during direct restore and cleared the visit when loading. Three treatments by two medics created two memories. Repeated loads preserved the reserve ID, loyalty, one-time repayment and independent undo for the second medic. Inspected at 1280x720 and 800x450. Campaign and desktop selection 111 passed locally and 111 in review. Ruff and pip check passed. Next audit occupation reports and supply timing. Death and succession remain open decisions.

## 2026-12-26 - CAM-12 Greyford road report

Journal > Greyford road report shows authority, linen stock and shortage, relief needs and timing, and both supply lanes. Verified pause and reload across siege, occupation, council restoration and noon delivery. The two delayed units arrived at dawn, then a distinct three-unit dispatch arrived at noon. Inspected 800x450 and 1280x720. Campaign and desktop launch selection passed 112 in each copy. Ruff and pip check passed. Next check scaled controls beyond deployment in normal battle.

## 2026-12-26 - UX-01 scaled controls after deployment

Normal main.run 6v8 at 800x450 and 1280x720 now exercises mouse down and release, pause, 1x/2x/4x cycle, details, action tray paging and movement selection with right-click cancellation. V and D stayed manual. No battle command issued during inspection. 109 focused tests passed locally and 109 in review. Ruff and pip check passed. SDL dummy results do not sign off live input or audio. Next audit both pursuit outcomes and restart effects.

## 2026-12-26 - UX-01 full pursuit lifecycle

Seed 1 Greenfields 6v8 reached the pursuit choice in standard and tactical rules using only the dedicated test harness. Both decisions passed with the modal holding state, no extra hit on release, replay parity for all hits and reports, and fresh restart without flight flags, delegation or pending audio. Battle selection 113 passed locally and 113 in review. Ruff and pip check passed. Live input and audio remain open. Next independent gap is numbered town navigation and return focus.

## 2026-12-26 - CAM-03 numbered service navigation

Number keys open town services only. Repeated digits do not confirm purchases or decisions. Escape restores service, item, roster and duty focus. Fixed a refusal-cancellation regression by retaining the default confirmation return behavior. Checked every listed service at all six towns, no elapsed time, unchanged snapshots and no re-entry. Inspected at 1280x720 and 800x450. Campaign and desktop selection 113 passed in each copy. Ruff and pip check passed. Next audit CAM-04 recruit comparisons.

## 2026-12-26 - CAM-04 recruit comparisons and pay forecast

Use Left and Right or the comparison button at the Black Reed to inspect current equipment, role, recovery, loyalty and daily wage against a candidate. The offer shows the next payroll, remaining funds and shield restriction, with an equipment shortcut after hire. Compared Beric with recovering reserve Ines and confirmed the 24 crown charge once, 10 due, 56 projected balance. Inspected at 1280x720 and 800x450. Campaign and desktop selection 114 passed in each copy. Ruff and pip check passed. No new traits or art assigned. Next check two-handed swaps and shield ownership previews.

## 2026-12-26 - CAM-05 equipment swap preview

Equipment rows simulate the operation on a separate ownership table. Preview names the recipient and warns when either soldier must stow a shield. Verified both directions, already equipped, blocked shield, stash and no snapshot change while browsing. Inspected at 800x450 and 1280x720. Campaign and desktop launch selection 115 passed locally and 115 in review. Ruff and pip check passed. Next audit food trading against the single ration counter and the existing provision action.

## 2026-12-26 - CAM-06 finite ration bundles and schema 19

Added separate finite merchant food stores at both stalls and the travelling trader. The party uses only Journey.food. Provisional six-ration bundle costs four and sells for two. Checked stale quotes, storage bounds, both purses, no same-shop or immediate provision profit, legacy migration and desktop to Python browser to desktop recovery. Inspected at 1280x720 and 800x450. Campaign and desktop selection 119 passed locally and 119 in review. Ruff and pip check passed. No packaged WASM claim. Next review availability and restocking without duplicating the provision action.

## 2026-12-26 - CAM-09 dawn food supply

Each town adds one bundle at dawn up to six, preserving surplus sold by players. Road traders retain their own stocks. An empty Dunmere store replenished once across repeated loads and matched elapsed versus hourly advancement through 30 days. No free company food or cash. Inspected the restock notice at 800x450 and 1280x720. Campaign and desktop selection 120 passed in each copy. Ruff and pip check passed. Next inspect Greyford wagon escort dependencies and existing encounter hooks.

## 2026-12-26 - CAM-07 Charcoal for the Wall and schema 20

Greyford offers an escort on the direct Highwatch road. The journal and encounter preview distinguish provisional intact delivery (30) from recovered cargo (15). Verified victory, defeat, draw, withdrawal and evasion via saved contact and deterministic result fixtures. Repeated report application and browser bridge reloads paid once. Refusal, abandonment, cancellation, no shortcut and missing-arrival rejection passed. Inspected at 1280x720 and 800x450. Campaign and desktop selection 127 passed in both copies. Ruff and pip check passed. Manual combat retained. Next verify the escort through the complete desktop game loop and revisit remaining contract dependencies.

## 2026-12-26 - SAVE-01 checkpoint contract decisions at the gameplay entry point

Reproduced Continue reverting an escort payment to the earlier arrival. Atlas now checkpoints new contract events immediately. In main.run at 800x450 and 1280x720, travelled from Dunmere, accepted at Greyford, evaded the Hill Crows, resumed at hour 21, collected 15 at Highwatch and resumed with 135 crowns and the same receipt. Synthetic keyboard and elapsed time, isolated saves, no forced result. Browser bridge verified delivery payment, repeated restore and no rotation on browsing. Campaign and desktop selection 129 passed locally and 129 in review. Ruff and pip check passed. Next audit save boundaries for town equipment and trade.

## 2026-12-26 - SAVE-01 committed town transactions and visible storage warnings

Automatic saves now follow committed visit changes including hiring, market transactions, equipment swaps and completed rest. Compared snapshots on activation only. Verified desktop Continue after each change, stable rotation while browsing, and browser auto recovery after trade. Simulated storage failure on desktop and browser preserved the purchase in memory and warned on the active screen. 130 campaign and launch tests passed in each copy before adding both error cases. Then all eight browser-save tests passed in both copies. Ruff and pip check passed. Next inspect the remaining campaign menu and save-on-exit requirements.

## 2026-12-26 - SAVE-01 desktop pause menu and exit recovery

M opens the desktop map menu. Esc prompts when the current snapshot differs from the last save. Resume, F6, Save and leave and Leave without saving preserve the quickslot. Simulated disk-full failure stayed on the journey with a visible error. Verified exact road progress after retry. Main loop saved and resumed a changed routing preference after escort payment at both 800x450 and 1280x720. Inspected both sizes. Campaign and launch selection 133 passed locally and 133 in review. Ruff and pip check passed. Next check browser exit parity and error recovery.

## 2026-12-26 - SAVE-01 browser exit parity

Browser Save and leave waits for storage acknowledgement. A simulated quota failure kept the paused journey visible and retry returned to title. Cancelling quickload preserved progress. Checked the staged Python entry point with simulated browser storage and inspected 800x450 and 1280x720 renders. 133 focused tests passed in each working and isolated copy, Ruff and pip check passed. Packaged WASM remains unverified without the runtime. Next check desktop title slot selection.

## 2026-12-26 - SAVE-01 desktop title load

F6 or the Load target opens a load-only slot picker. Continue still selects the latest save. Verified keyboard and mouse write attempts leave named revision unchanged, cancellation and confirmed entry-point load restore the paid escort journey. Inspected title and picker at 800x450. 134 focused tests passed per working and isolated copy, Ruff and pip check passed. Next audit remaining recovery scenarios and battle baseline.

## 2026-12-26 - SAVE-01 quicksave recovery in desktop picker

The picker now lists the Blackwater quicksave even when it is the only slot. A damaged latest revision between preview and confirmation rejected the stale choice. A second confirmation recovered the previous revision without replacing a same-named manual slot. Inspected the recovery notice at 800x450. 135 focused tests passed in each copy including desktop entry and web staging, Ruff and pip check passed. Next review crowded battle scenes.

## 2026-12-27 - MAP-02 fence projection recovery

Recovered the interrupted renderer change. Flat-board fence endpoints match the two shared corners for all six directions on odd and even rows, including reversed endpoints. Inspected synthetic Merchant's Road seed 3 manual 6v8 frames at 800x450 and 1280x720. 139 focused tests passed in both working and isolated copies, including the desktop loop. Ruff and pip check passed. Next verify the separate village crowd and four-Archer interception fixtures. Physical input and audio remain open.

## 2026-12-27 - UX-01 and MAP-02 village replay checks

Seed 3 mixed tactics 6v8 at round six, command count 119. Synthetic scaled input at 800x450 and 1280x720 distinguished Varro (45%) from blocked Kest. Right-click preserved AP, stamina, RNG and commands. Terrain issued nothing and an aimed click fired once. Inspected both sizes. Separately the historical 4v4 default Archer interception did not reproduce. Spectator harness at 1x, 2x and 4x gave identical logs and commands with Varro firing twice at Hilda in round four. Controlled wreck coverage still passes. No combat tuning. 140 focused checks passed per working and isolated copy including desktop launch loop, Ruff and pip check passed. Next check the remaining live fixture and release gaps. No physical input, live audio, visible 1080p or clean installed build claimed.

## 2026-12-27 - MAP-02 current broken-cart replay

Four default Archers per side on Crow's End Village. Seed 19 intercepts Hilda versus Kest in round three in desktop tactics (Long Shot, 86 vs 70%) and round six in standard simulation (Bow, 37 vs 17%). Confirmed feedback timing at contact, no HP loss and equal traces at 1x, 2x and 4x. Inspected synthetic frames at both target sizes. Seed 3 historical mismatch confirmed in both modes. 143 focused tests passed per copy including the desktop loop, Ruff and pip check passed. Next exercise the exact test-harness menu route.

## 2026-12-27 - UX-01 desktop harness cart route

The main.py loop with the dedicated test flag accepted synthetic title, squad editor, village selection, B 19 Enter, V and 4x controls. At both 800x450 and 1280x720 the round-three wreck impact showed COVER and named Kest. Normal entry fixture still rejects automation. 145 focused tests passed in each working and isolated copy, Ruff and pip check passed. Images under build/cartreview800 and build/cartreview1280 are local test output. Physical device, visible 1080p and installed release checks remain outstanding.

## 2026-12-27 - UX-01 pursuit report reconciliation

Seed 1 Greenfields 6v8 with duplicate names. Both pursuit choices in both modes matched fatal hit records, logged losses, roster IDs, HP, damage, kills and displayed side totals. Inspected tactics report at 800x450 for release and 1280x720 for pursuit. Five allies survived and one fell. Five enemies fell and three were lost, explicitly released or routed off map. 145 focused tests passed per working and isolated copy, Ruff and pip check passed. Remaining release evidence includes live hardware, clean installation and full-suite review.

## 2026-12-27 - UX-01 tracked source export

Archived f6e6ae19477aa806bba5f93aaba52607640a95bc into build/source-f6e6ae194. Verified imports inside the extracted tree. 266 distinct focused tests passed (66 + 125 + 75) with Ruff clean. Seed 19 contact frames matched the working copy byte for byte at both play sizes. Selection and version details in plans/UX-01.md. Existing Python environment only. Clean installation, physical devices, packaged WASM, visible 1080p and full-suite review remain open.

## 2026-12-27 - UX-01 fresh Windows source installation

Verified f6e6ae194 from its archive in a new venv under build/source-f6e6ae194/install using Python 3.12.14 directly (py unavailable). pygame-ce 2.5.9. Main campaign entry worked before dev extras. 279 distinct focused tests passed after dev extras, plus Ruff and pip check. Exact groups in plans/UX-01.md. Synthetic SDL only. Physical input, visible 1080p, audio hardware, packaged WASM and full-suite review remain outstanding.

## 2026-12-27 - CAM-02 regional sighting memory / SAVE-01 schema 21

Road and free travel record only visible patrols at simulation steps. Regional hollow markers use historical patrol ticks and expire after a provisional 24 hours. No combat action added. Fixed a banner overlap at Greyford. Checked v20 fixture migration, desktop and browser bridge recovery, invalid tick and ID rejection, woodland concealment, victory removal, expiry, zoom and 1x/4x free march parity. Inspected 800x450 and 1280x720 renders. 138 focused tests passed per working and isolated copy including desktop and staged browser loops. Ruff and pip check passed. The fresh install evidence above predates schema 21. Next check route discovery and overview behavior.

## 2026-12-27 - CAM-02 travelled ground / SAVE-01 schema 22

Regional haze now distinguishes travelled corridors while town labels and route planning remain usable. Sightings dim with age. A version 21 fixture retained sighting times and began with empty travel history. Checked 1x/4x road parity, browser bridge and desktop round trips, malformed cells, and concealment even with the entire grid travelled. Inspected both play sizes. 139 focused tests passed per copy including desktop and staged browser loops, Ruff and pip check passed. Next verify the latest schema from a clean archive. No changes to actual patrol vision or battle rules.

## 2026-12-27 - CAM-04 recruit skill comparison and schema 22 export check

The fresh archive of 9d8a5717d passed 281 distinct focused tests and Ruff under the prior clean environment (Python 3.12.14, pygame-ce 2.5.9). Verified imports in that tree. Separately, recruit comparison now shows equipped skill, range, AP, two-hand restrictions and exact payday. Checked Beric against recovering reserve Ines and the founding swordsman before hiring and opening equipment. Reviewed 800x450 and 1280x720. 139 focused tests passed per copy after the UI change, Ruff and pip check passed. Optional local concept art remains outside the checkpoint. Next audit remaining merchant quote acceptance and display.

## 2026-12-27 - CAM-06 departed merchant recovery

Forced a clock change during road trade and reproduced a Market unavailable exception on confirmation. An expired visit now exits safely to the paused map. Ration previews use the selected quote. Tested single goods, basket and ration screens with unchanged campaign bytes after rejection. Normal visits still pause travel. Inspected 800x450 and 1280x720. 140 focused tests passed per working and isolated copy, Ruff and pip check passed. Next audit remaining campaign content against current contract conditions.

## 2026-12-27 - CAM-07 bounty search road

Accept The Red Sash in Eastbank to mark its public patrol road with dashes on the regional map. The journal explains the search and fee. Verified the active marker survives restore, disappears on abandonment and produces identical frames when a hidden patrol moves elsewhere. Adjusted the visible patrol badge to preserve town labels. Inspected both play sizes. 141 focused tests passed per copy including the desktop and browser entry loops. Ruff and pip check passed. Remaining dependencies include custody outcomes and the rescue contract.

## 2026-12-27 - CAM-05 and CAM-07 battle report validation

Reproduced a contradictory victory with no surviving ally. Campaign settlement now verifies the deployed sides and callsigns against slot IDs, outcome and HP consistency, round bounds and winning side before any state changes. Invalid reports left the snapshot unchanged. A genuine turn-limit draw still settles once. 174 focused campaign and battle checks passed per working and isolated copy including desktop and staged web loops, Ruff and pip check passed. Next distinguish the named Red Sash objective from the general patrol reward.

## 2026-12-27 - CAM-07 named Red Sash report / SAVE-01 schema 23

Rust, the existing first Sash fighter, is the provisional named target. Victory retains the single 35-crown patrol fee. Accepted jobs record fallen, escaped or explicitly released without inferring captivity. The v22 paid fixture migrates with an unknown outcome. Verified repeated load and replay, invalid target event rejection and two journal render sizes. 147 focused tests passed in each copy including desktop and staged web entry, Ruff and pip check passed. Live prisoner and employer information still need an actual custody source. No permanent death rule introduced.

## 2026-12-27 - CAM-07 The Empty Ferry / SAVE-01 schema 24

Eastbank rescue, Saltwick extraction after clearing the Sashes or confirmed ransom, one return receipt and a restored one-way Greyford crossing. Provisional 12 ransom, 20 return, 14 fare and six hours/rations. Tested refusal, abandonment, cancellation, duplicate input, browser recovery, v23 migration, corrupt duplicate events, warrants, insufficient supplies and dawn payroll across repeated SQLite loads. Synthetic Atlas input used staged town positions. Inspected 800x450 journal and offer and 1280x720 crossing. 150 focused tests passed in checkout and review copy including desktop loop, Ruff and pip check passed. Previous 6c57d004c archive passed 289 focused tests. Next verify ferry auto-checkpoints via desktop Continue, then False Weights. Physical controls, live audio, visible 1080p, standalone release, WASM and blanket suite remain open.

## 2026-12-27 - SAVE-01 desktop ferry recovery

From a staged Eastbank return after ransom, synthetic SDL keys in main.run collected the fee and crossed to Greyford. Title Continue restored 128 crowns at Eastbank and then 114 crowns, hour 14 and 30 rations at Greyford. Compared each displayed campaign snapshot to the latest SQLite record without manual saves. Both 800x450 and 1280x720 passed. All nine release tests passed separately in checkout and review copy, Ruff and pip check clean. Road journey to Saltwick and hardware input were outside this fixture. Next CAM-07 investigation leads.

## 2026-12-27 - CAM-07 False Weights / SAVE-01 schema 25

Greyford slot 2 offers the two-ledger investigation after delivery or via a delayed rumour after closing unpaid. Provisional day two minimum and 24 hours from acceptance. Exposure records a town hall lead. A confirmed bribe gives 16 crowns and costs one local standing with a fence lead. Tested four paths, migration from v24, interrupted reading, missing evidence, cancellation, duplicate confirmation and repeat SQLite loads. Fixed a regression where a second delivery click intercepted the first journey market sequence. Original journey test unchanged. Synthetic UI reviewed at 800x450 and 1280x720. 156 focused checks passed per checkout and review copy, including desktop loops. Ruff and pip check clean. Next implement Two Banks, One Ford and Silk Under Salt. Neither lead yet starts its follow-up quest.

## 2026-12-28 - SAVE-01 private packaged browser recovery

Built archived d68d145 schema 25 via tools/build_web.py and Pygbag 0.9.3. Served only on 127.0.0.1 in isolated headless Chrome. Synthetic C and S/Y saved 120 crowns, hiring Ines left 90. After refresh and browser leave confirmation, C then A/Y resumed 90 paused. O/Y downloaded 2691 bytes. L/Y separately restored 120. On fresh browser launch I/Y plus the campaign file chooser imported that JSON at 90 paused with an explicit save prompt. Local evidence build/source-d68d145ca/tree/dist/{hired,auto,loaded,restored}.png. Stopped server. No deployment or physical input. Upcoming schema 26 requires separate coverage. Earlier archive pytest run interrupted without a result.

## 2026-12-28 - CAM-07 Two Banks, One Ford and Silk Under Salt / SAVE-01 schema 26

Campaign contracts, company, snapshot and Atlas/town UI now follow the saved Greyford case. Same v25 evidence fixture branches exclusively to town hall or fence. Reopened before contact, after acceptance and twice after settlement. Guild favour gives +1 guild reputation and six back from each bridge toll. A six-crown truce refunds the full toll for 24 hours. Full toll due up front. Silk uses one slot. Travelled via Bridge Wolves evasion to Eastbank customs. Confession adds no heat. Smuggling pays 22, costs one standing and adds one heat. Numbers provisional. Tests cover delayed rumour, capacity, insufficient funds, duplicate confirmations, invalid branches, expiry and ordinary travel and trade. Reviewed synthetic 800x450 and 1280x720 screens. 303 focused tests passed in each of checkout and review tree, Ruff and pip check clean. Next desktop title Continue on both contact routes. Packaged schema 26, hardware and blanket suite unverified.

## 2026-12-28 - CAM-07 / SAVE-01 contact recovery on both entry points

tests/test_release.py drives main.run from a shared migrated v25 fixture. Title Continue before contact and after acceptance matched SQLite in both decisions at 800x450 and 1280x720. All 13 release tests passed in each tree. Ruff and pip check clean. Built 8b4aac967 via tools/build_web.py and Pygbag 0.9.3, served only on loopback in isolated headless Chrome. Imported v25 through the file chooser twice. Both evidence frames were identical. Quicksave and load returned byte-identical accepted screens per branch at 144 and 160 crowns respectively. Local images build/source-8b4aac967/tree/dist/{accepted,reload}{ford,silk}.png. Server stopped. Synthetic input only. Next journal objectives and abandonment costs for both contacts.

## 2026-12-28 - CAM-07 contact journal and return / SAVE-01 schema 27

Town and journal show issuer, objective, no deadline and current settlement including truce time. Provisional confirmed abandonment at Greyford closes the job without pay or penalty, preserving the earlier case. Company, contract and snapshot tests start from v25 evidence and v26 hidden cargo. Checked cancellation, wrong town, one freed slot, repeated restore, no second acceptance and invalid downgrade. Reviewed journal, confirmation and closed job at synthetic 800x450. Both checkout and review passed 167 focused tests including 13 desktop release fixtures. Ruff and pip check clean. Packaged browser evidence remains on schema 26. Next exploration contract Ash Beneath the Pines.

## 2026-12-28 - CAM-07 Ash Beneath the Pines / SAVE-01 schema 28

Provisional Ashmill survey with gold search ring at existing pines. Campaign contracts/company/snapshot and Atlas/town journal track an off-road discovery and single route sale (18 crowns) or disclosure (+1 standing). From v27 Ashmill, synthetic map orders at 1x and 4x met the Ash Hounds, evaded and found the ruins. SQLite discovery autosave resumed mid-march to byte-identical arrival, then returned at 19:00 with 28 rations. Confirmed each outcome once, rejected missing evidence, reviewed map, journal and return at 800x450. 313 focused tests per tree passed, including 13 desktop release tests. Ruff and pip check clean. The survey used Atlas controls, no physical input. Next The Third Bell at Saltwick. No new artwork or deployment.

## 2026-12-28 - CAM-07 The Third Bell / SAVE-01 schema 29

Voluntary Saltwick defence uses the existing two watches, no automatic combat or change to peaceful rest. Campaign company/contracts/snapshot and town controls support holding with guards on both shifts or escorting residents to Ashmill for four extra rations. Provisional 26 crowns and one local standing. Tests start from v28 with Ines. Interrupted second watch reload, early exit, missing guard and low food, dawn payroll and repeat settlement passed. Evasion on the Salt Knives road reached Ashmill before, exactly at and after dawn. Expiry fixed to dawn plus one regardless of elapsed step. Inspected 800x450 guard preview, interruption, evacuation and arrival screens. 320 focused tests passed in each tree including 13 desktop fixtures. Ruff and pip check clean. Packaged browser last checked at schema 26. Next A Ring in the Mud.

## 2026-12-28 - CAM-07 A Ring in the Mud / SAVE-01 schema 30

Campaign company/contracts/snapshot and town UI now support a provisional Highwatch request, Eastbank quay recovery and a choice of 20 crowns or one Highwatch standing. Filing evidence leaves guilt and succession unresolved. Tests from v29 travelled both road legs, cancelled then confirmed each handover, rejected missing evidence and repeated settlement, and checked full and final pack slots with hidden silk. Tightened crowded menus and matched pointer to numeric shortcut 7. Inspected 800x450 warrant, customs and recovery together and the evidence confirmation. 323 focused checks passed per tree, Ruff and pip check clean. Next audit Greyford siege grain against existing finite food stores. Physical and blanket-suite gates remain.

## 2026-12-28 - CAM-07 / CAM-09 Grain Through the Lines, SAVE-01 schema 31

Campaign contracts, company, snapshot and town UI support Dunmere relief during the Greyford siege. Provisional one grain bundle uses six company rations. Giving adds one local bundle and standing. Occupiers can instead pay 12 from local cash for a separate reserved bundle, costing one standing. v30 migration, six hourly reloads through capture, stale terms, full stock, insufficient funds, cancellation, normal and early relief expiry, repeat settlement and corrupted bundle count tested. Cash and food conserved, no linen credit. Inspected synthetic 800x450 sale preview. Both trees passed 326 focused tests. Ruff and pip check clean. Next direct journal navigation for newer reports.

## 2026-12-28 - CAM-07 / UX-01 direct campaign reports

src/carrion/ui/town.py adds a nine-entry journal index with numbered shortcuts and pointer targets. Existing arrow and Enter paths remain. tests/test_town.py exercises both paths for all entries during active travel and checks unchanged encoded state and paused exit. Inspected 800x450 grain and siege reports. 185 focused checks passed in each tree, Ruff and pip check clean. Next packaged browser migration and end-to-end relief check on schema 31.

## 2026-12-28 - SAVE-01 / UX-01 schema 31 packaged recovery

Exported tracked 8df4f3b09 into build/source-8df4f3b09/tree. Python 3.12.14 and pygame-ce 2.5.9 imported that archive's main and carrion. Ruff and 327 focused tests passed. Built via tools/build_web.py and Pygbag 0.9.3. Private headless Chrome at 127.0.0.1 imported a real schema 25 browser export (90 crowns) and quicksaved. Imported schema 30 siege, accepted in Dunmere, crossed into occupied Greyford and sold grain. After page refresh A/Y restored the closed report with 132 crowns and 24 rations. J/9 matched byte for byte before and after refresh. L/Y restored the distinct 90-crown quicksave. Local dist/{migrated,grainpaid,ledger31,resumedledger,loaded31}.png. Server stopped. No deployment. Visible 1080p, physical input, live audio, standalone release and blanket suite remain open.
