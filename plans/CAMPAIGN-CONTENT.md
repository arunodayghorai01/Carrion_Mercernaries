# Towns, trade and contracts

Proposed content for [Blackwater Vale](CAMPAIGN.md) · 25 December 2026

The town names and roads are existing campaign data. Industries, characters, buildings, prices and stories below are proposals. Prototype two contrasting towns first. Each settlement must support arrival, a supply fallback and departure even during a crisis.

## Six settlements

| Place | Approach and town identity | Services to feature | Produces / needs |
|---|---|---|---|
| Dunmere | Low reed roofs, wet causeway, black raven inn sign | Tavern, market, apothecary | Linen, herbs / tools |
| Greyford | Stone bridge, tollhouse, charcoal smoke | Market, smith, guild hall | Tools, charcoal / linen, food |
| Highwatch | Wind-scoured ramparts, striped standards | Armourer, prison, town hall | Armour, permits / grain, iron |
| Eastbank | Broad quays, river barges, ropewalk | Warehouse, market, underground den | Rope, imported luxuries / timber |
| Saltwick | Salt pans, smokehouses, beached skiffs | Fish market, tavern, temple | Salt, dried fish / medicine |
| Ashmill | Timber flumes, waterwheel, sawdust yard | Stable, smith, warehouse | Timber, horses / cloth, salt |

## Town mode

At arrival show a single painted location with identifiable doors and signs. Hover, focus or select a building to reveal its name, opening status and principal service. Keep a parallel numbered list for small screens and keyboard play. Selecting a closed business gives the reason and next opening. Waiting previews food, danger, wages and deadlines. Back closes a transaction before leaving the building. Leave returns to the approach point and waits for movement input.

| Building | Primary interaction | Failure or consequence |
|---|---|---|
| Tavern | Recruit, ask for rumours, hear local work | Candidates leave at stated times. Rumours may be incomplete. |
| Marketplace | Buy and sell staples in quantities | Quotes expire when stock or time changes. |
| Blacksmith | Repair weapons, commission tools | Show ingredients, deposit and collection hour. |
| Armourer | Compare fitted protection and encumbrance | Explain slot conflicts and lost vision before equipping. |
| Apothecary | Buy dressings or treat a selected wound | Distinguish immediate stabilisation from full recovery. |
| Stable | Buy mounts and pack animals | Show fodder, additional load and speed effects. |
| Guild hall | Review formal contracts and collect fees | State rank, deadline, collateral and issuer. |
| Town hall | Negotiate permits and settle disputes | Apply local standing and flag political consequences. |
| Prison | Deliver captives and negotiate release or recruitment | Captive must be present and eligible. Resolve custody once. |
| Temple | Memorials, blessings and morale support | Display duration and prevent duplicate effects. |
| Warehouse | Store goods locally and recover consignments | Show the owning town and storage fees. No remote withdrawal. |
| Underground den | Fence stolen goods and take covert jobs | Require discovery and show legal risks before commitment. |

## Tavern to company

Use a common-room view with a short list of available people. Select one to inspect the portrait, age, origin, background, class, level, attributes, equipment condition, skills, traits, health and loyalty. Compare with a current member. Pin the fee, daily wage, next payday and cash remaining beside Hire. On success move the candidate into the roster and offer Equip or Return. Keep a reason visible when hiring is unavailable.

First two candidate briefs use proposed designs from the existing character catalogue.

- **Ines Vale** — Spear infantry, former ferry guard. A reliable front-line option with a battered shield. Her ferry knowledge can reveal a patrol schedule. Use the 30-crown / 4-per-day fixture for the first test.
- **Beric Fenward** — Archer, former gamekeeper. Lower initial fee but higher upkeep. Comes with a bow and a rumour about poachers. Preview the impact of losing the ability to equip a shield.

Generate identities once per settlement refresh using stable IDs, not each time a panel opens. A hire removes the candidate from every source. Show the next refresh. Later, give rescue, prison and defeated-survivor recruitment different conditions and reactions from existing members.

## Goods and merchant behaviour

Launch the first trip with six saleable goods — rations, linen, herbs, iron, tools and bandages. The sealed parcel is separate quest cargo. Keep the existing ration counter as the single food balance until inventory migration. Do not debit both a stack and a counter.

| Expansion family | Examples | Primary decision |
|---|---|---|
| Food | Bread, meat, fish, grain, cheese | Eat or sell. Show edible yield before conversion. |
| Raw materials | Iron, timber, leather, coal | Trade or reserve for crafting. |
| Luxuries | Wine, spices, silk, jewellery | Large capital commitment and theft exposure. |
| Medical | Herbs, dressings, medicine | Trade profit versus keeping treatment available. |
| Military | Weapons, arrows, shields, armour | Condition, equipment compatibility and repair value. |
| Livestock | Horses, sheep, cattle | Load capacity or resale versus feed costs. |
| Contraband | Stolen goods, forbidden relics | Provenance, inspections and a smaller buyer pool. |

**Shop flow** — Choose Buy or Sell, select a row, adjust quantity, compare current and projected cash/load, then confirm. Show buy and sell prices from the player's perspective. Separate equipped, reserved and stolen items. Provide a maximum affordable quantity, an empty state and a reason for refused sales. Use the same interface for road traders, with limited cash and cargo. A dismissed caravan continues its route.

**Pricing prototype** — Store item ID, unit weight, base value, legal tags, stack limits and icon ID. Keep separate merchant stock, cash, target supply, restock schedule and quote revision. Begin with fixed quotes. Later use a scarcity multiplier bounded to 0.75–1.50 based on stock relative to target. Adjust for reputation within a smaller range. Round a merchant's asking price up and buying price down, with a minimum one-crown spread for ordinary saleable goods. Display the total for the full quantity. Recheck the quote revision and eligibility before debiting either side.

**World response** — At dawn produce and consume finite quantities. Reserve outbound cargo at dispatch, credit the destination on arrival and record losses on interception. A shortage raises demand and can generate one relief contract. Close it when fulfilled or no longer needed. A siege limits deliveries rather than applying the same shortage twice. Track cash, inventories, losses and production over 30 seeded days. Reject negative stock, duplicate cargo, infinite same-shop profits and permanent food starvation across the region.

## Quest journal and production order

Each entry needs an issuer, place, eligibility, objective, time limit or explicit absence of one, reward, failure condition and consequence. Show what is known, including the cost of abandoning a job. Mark a search area when the exact target is unknown. Never reveal hidden patrol positions through the journal.

| Order | Contract | Player task and alternate outcome |
|---|---|---|
| 1 · Delivery | The Sealed Roll | Deliver Dunmere's parcel to Greyford by 16:00 for 24 crowns. If late, return it without the fee. |
| 2 · Bounty | The Red Sash | Find a named raider on a patrolled road. A live prisoner can reveal the employer. A dead target earns the base fee. |
| 3 · Escort | Charcoal for the Wall | Guard a Greyford wagon to Highwatch. Recover surviving cargo after a raid for partial payment. |
| 4 · Rescue | The Empty Ferry | Extract the ferryman or negotiate ransom. His return restores a local service. |
| 5 · Investigation | False Weights | Compare two merchants' ledgers. Expose the guild or accept hush money and lose local trust. |
| 6 · Exploration | Ash Beneath the Pines | Find a ruined watchtower. Sell the route or disclose it to travellers. |
| 7 · Defence | The Third Bell | Hold Saltwick until dawn or escort the residents out at the cost of supplies. |
| 8 · Recovery | A Ring in the Mud | Return a family seal or surrender it as evidence against the heir. |
| 9 · Smuggling | Silk Under Salt | Cross an inspection point with hidden silk. Confess to avoid escalating the warrant. |
| 10 · Diplomacy | Two Banks, One Ford | Secure a toll agreement. Favour a faction or fund a short truce. |
| 11 · Assassination | A Quiet Succession | Accept a covert commission or warn the intended target and expose the patron. |
| 12 · Siege | Grain Through the Lines | Supply the besieged or sell to the occupying force. Change local stock and standing. |
| 13 · Monster hunt | The Fen Maw | Track a marsh predator. Drive it away or hunt it for a trophy. Hold creature art until the fantasy tone is approved. |
| 14 · Personal | Ines and the Last Boat | Follow up on the missing ferry guard. Resolve the debt or risk losing Ines. Offer a memorial ending if she dies. |

**First connected story** — The Sealed Roll introduces Greyford's guild. The receipt points to False Weights. Exposing the fraud opens Two Banks, One Ford through the town hall. Taking the bribe instead opens Silk Under Salt through a fence. A missed delivery leaves a slower rumour route to the investigation. Do not gate the entire region on one contract.

**Implementation contract** — Keep templates separate from instances. Each instance saves its ID, issuer and fallback, target IDs, accepted hour, absolute deadline, objective progress, branch, escrow, consumed event IDs and payout receipt. Move from offered to active, then ready to claim and paid. Expiry, failure and abandonment are explicit endings with cargo and deposit rules. Deduplicate battle and delivery events. Test target death before acceptance, missing companions, changed settlement ownership, simultaneous expiry and arrival, full inventory at payout, and loading immediately before and after every ending.
