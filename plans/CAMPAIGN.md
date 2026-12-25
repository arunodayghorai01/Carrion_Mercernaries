# Blackwater Vale campaign plan

25 December 2026 · Proposal for review · No implementation or art approval implied

**First playable goal** — Leave Dunmere with a new recruit and a paid delivery, reach Greyford, collect the fee, rest and reload with the same people, goods and money. A player should be able to tell whether the trip was worth taking.

Read the [town, trade and quest brief](CAMPAIGN-CONTENT.md) for playable examples and the [visual production plan](CAMPAIGN-ART.md) for the art queue and review gates. CAM numbers below index this proposal. The existing feature tracker IDs remain authoritative. This sequence describes dependencies within the campaign and does not reschedule battle milestones.

## Starting point

The current preview has six towns and eight roads in campaign/travel.py. The campaign also has free movement, camera follow, scouting, patrol encounters and an atlas UI. Preserve that work. The current preview lasts one session. Settings storage is separate. Recheck the preview before development, especially battle return, food rounding and the web build. Treat every feature below as proposed unless explicitly identified as existing.

## Delivery sequence

| Stage | Playable result | Prerequisite and exit check |
|---|---|---|
| 0 · Visual review | Compare travel, arrival, hiring and trade at actual play size | Approve the four compositions in the art plan before making variants. Use labelled placeholders for all logic work. |
| 1 · Persistence | Save and resume at a town, midway along a road and in open country | Pass SAVE-01 journey fixtures plus the off-road checks below. Bind persistent people and equipment to an encounter. |
| 2 · First journey | Dunmere tavern, two recruits, roster, two merchants, six goods, one delivery, one camp action and Greyford payment | Run the worked trip below. Repeat with cancellation, insufficient money, late arrival and reload. No dynamic pricing yet. |
| 3 · Dangerous work | Patrols, merchant meeting, pursuit, escort and bounty, lasting wounds and camp roles | Win, evade, retreat and lose with the same starting party. Verify the ledger and map after each outcome. |
| 4 · Regional trade | All six towns, production, caravans, shortages, guild standing and a branching quest chain | Compare fixed-seed simulations, including a week with one road closed. A penniless company must still have a recovery route. |
| 5 · Company history | Relationships, personal quests, leadership transfer, rival companies and local wars | Resolve a death, a change of ruler and a contract with a missing issuer. Confirm prior saves still load. |

## Twelve work packages

| Package / tracker | Build and player-facing decisions | Acceptance scenario |
|---|---|---|
| CAM-01 · SAVE-01 | Extend the [save plan](SAVE-01.md). Persist company, world clock, seed, route, exploration, pending decisions and unique transaction IDs. Support desktop and browser import/export. | Save just before a toll, after payment, during an off-road halt and after a reward. Resume each twice. No repeated cost, reward or lost distance. |
| CAM-02 · WORLD-01 | Keep click steering and the existing overview. At travel zoom show a marching group and pack animals. At regional zoom show discovered roads, settlements and last-known sightings. Use terrain for concealment, blocked passes and bridge choices. | A patrol behind trees cannot be targeted through fog. A trader can be intercepted and left unharmed. At 1x and 4x the same orders produce the same encounters. |
| CAM-03 · WORLD-01 / JOB-01 | Arrival opens an illustrated town with labelled buildings, a keyboard list, local news and a clear Leave action. Prices and services belong to that town. | Back out of a shop to the same building, then leave to the same map position. No clock advance from browsing and no immediate re-entry loop. |
| CAM-04 · CAMP-01 | Generate a stable local hiring pool. Compare fee, wage, kit, traits, wounds and loyalty. Hire to roster, with later sources including prisoners, rescued travellers, defeated survivors, wandering recruits, villagers and quest allies. | Reopening or reloading cannot reroll recruits. Filling the final slot, cancelling or double-clicking cannot duplicate a fighter or charge twice. |
| CAM-05 · GEAR-01 / CAMP-01 | Maintain the company roster, stash, equipment, skill choices, injuries, duties, formation and accounts. Keep skirmish setup independent. | Equip a two-handed weapon, resolve the shield conflict, deploy, withdraw and reload. Every surviving item has exactly one owner. |
| CAM-06 · JOB-01 | Start with finite local stock, fixed quotes, shops and a travelling trader. Show count, load, balance and sale restrictions before confirming. | A stale price, full pack, empty shelf or broke merchant rejects the whole cart. An immediate round trip at one stall cannot mint crowns. |
| CAM-07 · JOB-01 | Add a journal, issuer, conditions, deadlines, alternatives, rewards and a durable outcome record. Use the contract catalogue in the content brief. | Test acceptance, refusal, expiry, early abandonment and repeat turn-in. Journal, world and company agree after reload. |
| CAM-08 · CAMP-01 | Preview elapsed hours, food, wages and danger. Assign watches, cooking, repairs, crafting, medical care and rest. Resolve disputes or raids at specific hours. | Interrupt the second watch. Only completed work consumes supplies. Resume or leave without repeating wages or healing. |
| CAM-09 · JOB-01 / WORLD-01 | Introduce local production and demand after static shops work. Dispatch finite cargo between settlements. Change prices in response to deliveries, raids, war and shortages. | A delayed caravan causes a visible shortage. One delivery reduces it once. Log each stock source and sink and test a trading-only livelihood. |
| CAM-10 · JOB-01 / POL-01 | Separate town standing, faction reputation and criminal heat. Show consequences before a public choice. Add permits, discounts, pursuit and restitution. | A legal sale does not clear a warrant. A local theft affects witnesses and their jurisdiction. Provide an accessible way to pay restitution. |
| CAM-11 · MEM-01 | Record shared events between people. Use unpaid wages, rescues, deaths and promises to trigger friendships, rivalries, personal work, desertion and succession. | A rescue creates one memory. The same event cannot be farmed by loading. A captain's death leads to a successor choice or an explicit company ending. |
| CAM-12 · POL-01 | Simulate rival companies, contested roads, sieges, relief and occupation. Keep settlement identity independent of ruler. Announce changes through reports and map heraldry. | A town changes hands mid-delivery. Preserve inventory and residents, replace the payee or offer compensation, and retain a viable route to supplies. |

## Company records and battle return

- **Roster** — Show fielded, reserve, wounded and unavailable members. First prototype uses the existing eight-fighter deployment ceiling. Keep total roster capacity configurable. Display portrait, name, background, class, wage, readiness and days served. Confirm dismissal with gear disposition and quest warnings.
- **Equipment and skills** — Split carried stacks from unique weapons and armour. Compare before/after stats, reach, vision and load. Preview the next skill and its prerequisites. Require an explicit commit before spending a point. Prevent one item appearing on two people or in a shop and a pack.
- **Formation and professions** — Drag or keyboard-swap deployment slots. Validate against the destination board. Keep a travelling order separate from deployment. Start with cook, scout and physician, then add smith, thief and fisher. Injured or absent people cannot fill conflicting assignments.
- **Company ledger** — Show daily payroll, next collection, days of food, debts, recent payments and projected balance. Medical records show the cause, penalties, treatment and recovery time. A history page records relationships, battles, kills, retirement and deaths.
- **Encounter bridge** — On contact pause the clock, show visible opposition and withdrawal costs, then create a battle ID and a mapping from combat slots to permanent member IDs. Snapshot before deployment. Apply casualties, injuries, equipment recovery, morale, loot and contract events together after resolution. Returning to title or closing the app must never grant a win. Defer mid-battle saves to SAVE-01.
- **Rest and survival** — First camp offers a confirmed rest and one ration preview. Later split a night into watches. Each person can undertake one duty per watch. On a failed watch show the threat before tactical deployment. A missed payday generates arrears and a visible loyalty warning before desertion. Preserve the preview's emergency work/forage options until replacements pass a no-money test.

## Shared simulation rules

Keep campaign state in src/carrion/campaign and views in src/carrion/ui. Reuse travel.py, overland.py, bandits.py and atlas.py. Keep clocks, pricing and combat outcomes independent of frame rate, artwork and audio. Use integer crowns, hours and quantities. Keep distinct seeded streams for recruits, encounters, trade and politics. UI previews must never consume a random draw.

For each simulated hour, advance movement and detect interceptions, settle due consumption and wages, apply completed deliveries and production, then evaluate deadlines and record notifications. Halt before continuing past a decision. Arrival exactly at the deadline counts if the requested goods are presented before the next tick. Freeze time in shops, journals and negotiations. Never run catch-up simulation while the app is closed.

Save free-travel coordinates, remaining waypoints, partial distance toward the next food charge, halted state, sightings and patrol progress in addition to road legs. Record schema and content versions. Derive camera and animation state on load. Validate foreign keys and preserve the last good slot on failed migration. Every stage adds old-save fixtures and a deterministic replay.

## Worked acceptance trip

Use a fixed test fixture, not final balance. Start in Dunmere at 08:00 with 120 crowns and 36 rations. Hire one recruit for 30 with a daily wage of 4 due next dawn. Buy two linen bundles for 5 each. Accept a sealed parcel for delivery by 16:00. Parcel weight counts but its contents cannot be sold.

1. Depart with 80 crowns, 36 rations, two linen bundles and one parcel. Save at 11:00 with 33 rations. Reload paused.
2. Reach Greyford after six toll-free road hours at 14:00 with 30 rations under the current travel rule. Deliver once for 24 crowns. Sell both bundles at 7 each. Expect 118 crowns, no parcel, no linen and the same recruit.
3. Save, quit and restore. Repeat the turn-in attempt. Balance stays 118. Preview a rest until dawn and cancel it. No cost. Confirm the same rest with a fixture charging two rations and only that recruit on payroll. Expect 114 crowns and 28 rations at dawn.
4. Repeat without loading, compare the event ledger, then try a late delivery and verify no success payment. If travel consumption changes, version the fixture rather than silently changing the expected results.

## Decisions for creative review

The first review compares a close marching party with the regional view, illustrated town navigation with its compact list, and recruit portraits with the current tabletop fighters. The next review covers permanent death, reserve size, wage pressure, rest interruptions and campaign failure. Keep these adjustable until the first trip has been played.
