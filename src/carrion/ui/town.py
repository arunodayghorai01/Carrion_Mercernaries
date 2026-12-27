"""Town visit with live controls over optional local concept artwork."""

from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import pygame as pg

from carrion.campaign.bandits import Patrols
from carrion.campaign.company import (
    BUNDLE_BUY,
    BUNDLE_SELL,
    BUNDLE_SIZE,
    CANDIDATES,
    CAPACITY,
    DAWN_BUNDLES,
    DUTIES,
    FOUNDERS,
    GUILD_LOSS,
    OCCUPATION_HOURS,
    PASS_COST,
    PRICES,
    PURSUIT_HOURS,
    RELIEF_LOAD,
    REPORTS,
    RESTITUTION_PER_POINT,
    RULERS,
    SIEGE_HOURS,
    TOWN_FOOD_TARGET,
    TOWN_IDS,
    TRADER,
    WEIGHT,
    Company,
    Quote,
    item_name,
    market_id,
)
from carrion.campaign.contracts import (
    BELL,
    EVAC_FOOD,
    FERRY,
    FERRY_FARE,
    FERRY_HOURS,
    FORD,
    GRAIN,
    PINES,
    RANSOM,
    RING,
    ROLL,
    SASH,
    SASH_LEADER,
    SILK,
    TRUCE_COST,
    TRUCE_HOURS,
    WAGON,
    WEIGHTS,
    lead,
)
from carrion.campaign.snapshot import GANG_IDS
from carrion.campaign.supply import ORIGINS
from carrion.campaign.travel import TOWNS, Journey
from carrion.combat.duel import SKILLS
from carrion.combat.gear import DEFAULTS, WEAPONS

ART = Path(__file__).resolve().parents[3] / "assets/campaign/concepts/blackwater-vale"
GOLD, PAPER, INK = "#e6bb75", "#f2e5cd", "#191b1b"
ENTER = pg.Rect(977, 660, 267, 44)
BACK = pg.Rect(804, 633, 425, 48)
REPORT_PAGES = {
    "journal": ROLL,
    "ledger": SASH,
    "region": None,
    "ferry_log": FERRY,
    "wagon_log": WAGON,
    "survey_log": PINES,
    "bell_log": BELL,
    "ring_log": RING,
    "grain_log": GRAIN,
}


def report_row(index: int) -> pg.Rect:
    return pg.Rect(56, 167 + index * 54, 515, 46)


def draw_index(surface: pg.Surface, page: str, company: Company, hour: int) -> None:
    panel = pg.Rect(34, 99, 559, 589)
    pg.draw.rect(surface, INK, panel, 0, 8)
    pg.draw.rect(surface, GOLD, panel, 1, 8)
    text(surface, "Campaign reports", 56, 116, 28, GOLD)
    text(surface, "Keys 1-9", 460, 123, 18)
    for i, (key, template) in enumerate(REPORT_PAGES.items()):
        rect = report_row(i)
        active = key == page
        title = template.title if template else "Greyford road report"
        button(surface, rect, f"{i + 1}.   {title}", active)
        status = "Region"
        if template:
            job = company.contracts[template.key]
            if key == "journal":
                if company.contact_job:
                    job = company.contact_job
                elif company.investigation.accepted is not None:
                    job = company.investigation
            status = "Closed" if job.branch else "Active" if job.accepted is not None else ""
            if job.stage(hour) == "expired":
                status = "Expired"
            elif key == "journal" and not job.branch and job.accepted is None and lead(company.roll, hour):
                status = "Lead"
        text(surface, status, rect.right - 88, rect.y + 12, 17, INK if active else GOLD)



@lru_cache(5)
def backdrop(scene: str) -> pg.Surface | None:
    name, region = {
        "inn": ("tavern", (135, 72, 1010, 865)),
        "stall": ("market", (1260, 0, 405, 350)),
        "ford": ("greyford", (0, 439, 510, 437)),
        "road": ("dunmere-road", (372, 308, 627, 537)),
        "village": ("dunmere-road", (0, 256, 560, 480)),
    }[scene]
    try:
        image = pg.image.load(ART / (name + ".png"))
        return pg.transform.smoothscale(image.subsurface(region), (754, 648))
    except (OSError, ValueError, pg.error):
        return None


@lru_cache(64)
def _font(size: int) -> pg.font.Font:
    return pg.font.SysFont("georgia", size)


def font(size: int) -> pg.font.Font:
    face = _font(size)
    try:
        face.get_height()
    except pg.error:
        _font.cache_clear()
        return _font(size)
    return face


def text(
    s: pg.Surface, value: str, x: int, y: int, size: int = 21, color: str = PAPER, width: int = 430
) -> None:
    while size > 14 and font(size).size(value)[0] > width:
        size -= 1
    s.blit(font(size).render(value, True, color), (x, y))


def button(s: pg.Surface, r: pg.Rect, name: str, active: bool = False) -> None:
    pg.draw.rect(s, "#d7ab62" if active else "#302e29", r, border_radius=4)
    pg.draw.rect(s, GOLD if active else "#94784f", r, 1, 4)
    text(s, name, r.x + 16, r.y + 10, 20, INK if active else PAPER, r.w - 28)


def row(i: int, count: int = 0) -> pg.Rect:
    if count > 6:
        step = 342 // count
        return pg.Rect(804, 229 + i * step, 425, step - 4)
    return pg.Rect(804, 229 + i * 57, 425, 47)


def inbound(company: Company, market: int) -> str:
    for item, origin in ORIGINS.items():
        if market != 1 - origin:
            continue
        lane = company.supply[item]
        route = f"{item} from {TOWNS[origin]}"
        if not lane.cargo:
            return f"{route}   /   No shipment in transit"
        due = max(lane.arrival, lane.closed_until)
        status = "Delayed until" if due > lane.arrival else "Due"
        return f"{lane.cargo} {route}   /   {status} day {1 + due // 24}, {due % 24:02}:00"
    return ""


def equipment_preview(c: Company, soldier: str, item: str) -> tuple[str, str]:
    """Run the swap against an isolated ownership table."""
    preview = replace(c, owners=c.owners.copy())
    note = preview.equip(soldier, item)
    if preview.owners == c.owners:
        if note == "Two hands required":
            return "Cannot equip a shield", "Choose a one-handed weapon first."
        return "Already equipped", "No change"
    slot = int(item[-1])
    name = member_name(soldier)
    owner = c.owners[item]
    result = f"{name} takes {item_name(item)}"
    if owner == soldier:
        return f"{name} stows {item_name(item)} shield", "Shield returns to the stash."
    for key in (soldier, owner):
        if key != "stash" and slot == 0 and c.kit(key)[2] != preview.kit(key)[2]:
            return result, f"{member_name(key)} stows a shield to use the {preview.kit(key)[0]}."
    if owner == "stash":
        return result, "Replaced shield goes to the stash." if c.kit(soldier)[2] != "None" else "From the stash"
    received = preview.kit(owner)[slot]
    if received == "None":
        return result, f"{member_name(owner)} loses their shield."
    return result, f"{member_name(owner)} takes {received}"


def contact_report(c: Company, hour: int) -> list[str]:
    job = c.contact_job
    if job is None:
        return []
    ford = job.template == FORD.key
    name = FORD.title if ford else SILK.title
    issuer = "Greyford town hall" if ford else "Greyford fence"
    if job.branch:
        remaining = max(0, job.progress + TRUCE_HOURS - hour)
        return [name, issuer, {
            "guild": f"Guild +1   /   {FORD.reward} back each bridge entry.",
            "truce": f"Truce   /   {remaining} hours of toll refunds left.",
            "confess": "Silk surrendered. No extra warrant.",
            "smuggle": f"Paid {SILK.reward}. Eastbank heat +1, standing -1.",
            "abandoned": "Abandoned without reward or penalty.",
        }[job.branch]]
    objective = "Choose bridge terms." if ford else "Take silk to Eastbank customs."
    if job.accepted is None:
        objective = "Meet the issuer at Greyford."
    return [name, issuer + "   /   No deadline", objective, "Abandon in Greyford without pay or fine."]


def regional_report(c: Company) -> list[str]:
    """Show only announced events and current shipment estimates."""
    phase = c.rival_phase
    capture = c.rival_start + SIEGE_HOURS
    details = [REPORTS[phase] or "No siege reported."]
    if phase == 1:
        need = max(0, RELIEF_LOAD - c.relief_stock)
        details += [
            f"Relief needed before day {1 + capture // 24}, {capture % 24:02}:00",
            f"Sell {need} more linen in Greyford." if need else "Enough linen. Leave it in Greyford.",
            "Buying linen back reduces relief.",
        ]
    elif phase == 2:
        end = capture + OCCUPATION_HOURS
        details.append(f"Council relief expected day {1 + end // 24}, {end % 24:02}:00")
    details += [inbound(c, 1), inbound(c, 0)]
    return details


def kit_summary(weapon: str, suit: str, shield: str) -> tuple[str, str]:
    offhand = "Two hands / no shield" if weapon in ("Claymore", "Bow") else f"Shield {shield}"
    skill = SKILLS[WEAPONS[weapon].style]
    reach = str(skill.reach) if skill.minimum == skill.reach else f"{skill.minimum}-{skill.reach}"
    return (
        f"{weapon}   /   {suit}   /   {offhand}",
        f"{skill.name}   /   {skill.ap} AP   /   Range {reach}",
    )


def member_name(key: str) -> str:
    if key == "stash":
        return "Stash"
    return FOUNDERS[key] if key in FOUNDERS else CANDIDATES[key].name


class Visit:
    def __init__(self, trip: Journey, company: Company, patrols: Patrols | None = None):
        self.patrols = patrols
        self.t = trip
        self.c = company
        self.market = market_id(trip)
        self.road = self.market == TRADER
        self.field: tuple[Patrols, tuple[float, float]] | None = None
        self.checkpoint_on_exit = False
        self.shift = 0
        self.role = ""
        self.page = "watch" if company.camp is not None else "market" if self.road else "town"
        self.index = 0
        self.notice = ""
        self.qty = 1
        self.selected = ""
        self.compare_index = 0
        self.cart: dict[str, int] = {}
        self.quote: Quote | None = None

    @property
    def market_closed(self) -> bool:
        trading = self.page in PRICES or self.page in ("market", "basket", "purchase", "sale", "food")
        return trading and (self.market < 0 or market_id(self.t) != self.market)

    @property
    def road_clear(self) -> bool:
        return self.patrols is not None and GANG_IDS[SASH.target] in self.patrols.defeated

    def memories(self) -> list[str]:
        pairs = self.c.care.keys() | self.c.rescues.keys()
        return sorted(pair for pair in pairs if pair.startswith(self.selected + ":"))

    def options(self) -> list[tuple[str, str]]:
        t, c, p = self.t, self.c, self.page
        if p == "party":
            return [
                (
                    "member:" + key,
                    (f"{i + 1}. " if key in c.formation else "Reserve / ")
                    + member_name(key)
                    + " / "
                    + c.kit(key)[0]
                    + (" / Needs rest" if key in c.recovering else ""),
                )
                for i, key in enumerate((*c.formation, *c.reserves))
            ]
        if p == "slots":
            return [
                (f"slot:{i}", f"{i + 1}. {member_name(key)}") for i, key in enumerate(c.formation)
            ]
        if p == "history":
            rows = []
            for pair in self.memories():
                name = member_name(pair.split(":")[1])
                if pair in c.care:
                    if c.care[pair][1]:
                        rows.append(("undo:" + pair, f"{name}   /   Undo favor   /   -1 loyalty"))
                    else:
                        rows.append(("favor:" + pair, f"{name}   /   Give 1 bandage   /   +1 loyalty"))
                else:
                    rows.append(("rescue", f"{name}   /   Rescue in battle {c.rescues[pair]}"))
            return rows + [("kit", "Return to equipment")]
        if p == "kit":
            extra = []
            if self.memories() or self.selected in c.missed_pay:
                extra.append(("history", "Shared history and favors"))
            return [
                ("weapons", "Swap weapon"),
                ("suits", "Swap armour"),
                ("shields", "Manage shields"),
                ("slots", "Swap deployment slot"),
                (
                    "reserve",
                    "Join formation" if self.selected in c.reserves else "Move to reserves",
                ),
            ] + extra
        if p in ("weapons", "suits", "shields"):
            slot = ("weapons", "suits", "shields").index(p)
            return [
                (
                    "item:" + item,
                    item_name(item)
                    + " / "
                    + member_name(owner)
                    + (" / Stow" if slot == 2 and owner == self.selected else ""),
                )
                for item, owner in sorted(c.owners.items())
                if int(item[-1]) == slot
            ]
        if p == "town":
            items = []
            if t.town == 0:
                items.append(("inn", "The Black Reed   /   Recruit"))
            if t.town == 3:
                items.append(("bounty", "Bounty   /   " + SASH.title))
            if t.town < 2:
                items.extend(
                    [
                        ("market", "Market   /   Trade goods"),
                        ("weights", "Investigation   /   False Weights")
                        if t.town == 1 and lead(c.roll, t.hour)
                        else ("job", "Contract   /   The Sealed Roll"),
                    ]
                )
            if due := c.restitution(t):
                items.append(("warrant", f"Local warrant   /   {due} crowns due"))
            items += [
                ("party", "Company   /   Roster"),
                ("rest", "Camp   /   Rest until dawn"),
            ]
            if t.town in (1, 2):
                items.append(("escort", "Escort   /   " + WAGON.title))
            if t.town in (0, 1) and not c.heat[t.town]:
                items.append(("theft", "Merchant's herbs   /   Inspect"))
            if t.town in (3, 4):
                items.append(("ferry", "Ferry   /   " + FERRY.title))
            if t.town == 5:
                items.append(("pines", "Survey   /   " + PINES.title))
            if t.town == 4 or (t.town == 5 and "evacuate" in c.bell.events):
                items.append(("bell", "Defence   /   " + BELL.title))
            silk = c.contracts[SILK.key]
            if t.town == 3 and silk.accepted is not None and not silk.branch:
                items.append(("contact", "Customs   /   Inspect salt cargo"))
            if t.town == 2 or (t.town == 3 and c.ring.accepted is not None and not c.ring.branch):
                items.append(("ring", "Recovery   /   " + RING.title))
            if t.town in (0, 1) and (c.rival_phase in (1, 2) or c.grain.accepted is not None):
                items.append(("grain", "Relief   /   " + GRAIN.title))
            return items
        if p == "grain":
            if c.grain.branch:
                return []
            if c.grain.accepted is None:
                return [("grain:accept", "Accept relief request")] if t.town == 0 else []
            if t.town == 0:
                return [("quit_grain", "Abandon without pay")]
            choices = [("feed", "Give one bundle to residents")]
            if c.rival_phase == 2 and c.ruler(1) == "rival":
                choices.append(("sell_grain", "Sell to the occupiers"))
            return choices
        if p in ("feed", "sell_grain", "quit_grain"):
            action = {"feed": "town", "sell_grain": "occupiers", "quit_grain": "abandoned"}[p]
            return [("grain:" + action, "Confirm decision")]
        if p == "ring":
            if c.ring.branch:
                return []
            if c.ring.accepted is None:
                return [("seal:accept", "Accept the family request")]
            if t.town == 3:
                if "recovered" in c.ring.events:
                    return []
                return [("seal:search", "Search the mud at Eastbank quay")]
            if "recovered" in c.ring.events:
                return [("family", "Return seal to the family"), ("proof", "Submit evidence against the heir")]
            return [("end_ring", "Abandon without pay")]
        if p in ("family", "proof", "end_ring"):
            action = {"family": "return", "proof": "evidence", "end_ring": "abandoned"}[p]
            return [("seal:" + action, "Confirm decision")]
        if p == "survey_log":
            return [
                ("bell_log", "View The Third Bell"),
                ("ring_log", "View " + RING.title),
                ("grain_log", "View " + GRAIN.title),
            ]
        if p == "bell":
            if c.bell.branch:
                return []
            if c.bell.accepted is None:
                return [("hold_gate", "Hold Saltwick until dawn"), ("evac", "Escort residents to Ashmill")]
            if t.town == 5:
                return [("bell:arrive", "Report arrival and collect payment")]
            return [("leave_bell", "Abandon escort without pay")]
        if p in ("hold_gate", "evac", "leave_bell"):
            action = {"hold_gate": "guard", "evac": "evacuate", "leave_bell": "abandon"}[p]
            return [("bell:" + action, "Confirm   /   " + action)]
        if p == "pines":
            if c.survey.branch:
                return []
            if c.survey.accepted is None:
                return [("survey:accept", "Accept survey")]
            choices = [("quit_survey", "Abandon without pay")]
            if "surveyed" in c.survey.events:
                return [("sell_map", "Sell the route"), ("share_map", "Tell travellers")] + choices
            return choices
        if p in ("quit_survey", "sell_map", "share_map"):
            action = {"quit_survey": "abandon", "sell_map": "sell", "share_map": "share"}[p]
            return [("survey:" + action, "Confirm   /   " + action)]
        if p == "contact":
            job = c.contact_job
            if not job or job.branch:
                return []
            if job.accepted is None:
                return [("follow:accept", "Accept commission")]
            leave = ("abandon", "Abandon without pay or penalty")
            if job.template == FORD.key:
                return [("guild", "Favour the guild"), ("truce", "Fund a short truce"), leave]
            if t.town == 3:
                return [("confess", "Confess and surrender silk"), ("smuggle", "Cross with hidden silk")]
            return [leave]
        if p in ("guild", "truce", "confess", "smuggle", "abandon"):
            return [("follow:" + p, "Confirm decision")]
        if p == "ferry":
            job = c.ferry
            if job.branch:
                return [("sail", "Ferry to Greyford")] if job.receipt and t.town == 3 else []
            if t.town == 3:
                if job.rescue:
                    return [("rescue:return", f"Return ferryman   /   +{FERRY.reward} crowns")]
                if job.accepted is None:
                    return [("rescue:accept", "Accept rescue"), ("end_ferry", "Refuse rescue")]
                return [("end_ferry", "Abandon rescue")]
            if job.accepted is not None and not job.rescue:
                if self.road_clear:
                    return [("rescue:extract", "Extract ferryman   /   No ransom")]
                return [("negotiate", "Negotiate release")]
            return []
        if p == "negotiate":
            return [("rescue:ransom", f"Pay {RANSOM} crowns to free the ferryman")]
        if p == "end_ferry":
            return [("rescue:close", "Confirm closure without reward")]
        if p == "sail":
            return [("board", "Confirm crossing to Greyford")]
        if p == "escort":
            job = c.escort
            if job.branch:
                return []
            if "arrived" in job.events:
                if t.town == 2:
                    action = "Recover cargo" if "raided" in job.events else "Deliver wagon"
                    return [("wagon:deliver", f"{action}   /   Collect {job.escort_fee} crowns")]
                return []
            if t.town != 1:
                return []
            if job.accepted is None:
                return [("wagon:accept", "Accept escort"), ("close_escort", "Refuse escort")]
            return [("close_escort", "Abandon escort")]
        if p == "close_escort":
            return [("wagon:close", "Confirm   /   Close escort without pay")]
        if p == "wagon_log":
            return [("journal", "View " + ROLL.title)]
        if p == "warrant":
            due = c.restitution(t)
            choices = [("town", "Return to town"), (f"pay:{due}", f"Clear warrant   /   {due} crowns")]
            if TOWN_IDS[t.town] not in c.passage:
                choices.append(("permit", f"Travel permit   /   {PASS_COST} crowns"))
            return choices
        if p == "theft":
            return [("town", "Leave the herbs"), ("take", "Steal one bundle")]
        if p == "inn":
            return [
                (k, f"{CANDIDATES[k].name}   /   {CANDIDATES[k].fee} crowns")
                for k in c.hiring_pool
            ]
        if p in CANDIDATES:
            recruit = CANDIDATES[p]
            if p in c.hired:
                return [("joined", "Hired"), ("equip_hire", "Manage equipment")]
            label = "Hire   /   " + recruit.name
            if not c.openings:
                label = "Roster full"
            elif t.gold < recruit.fee:
                label = f"Need {recruit.fee - t.gold} more crowns"
            return [("hire", label), ("compare", "Compare with next member   [Right]")]
        if p == "market":
            return [
                (
                    k,
                    f"{k}     ·     {c.cargo[k]} held     /     {c.stalls[self.market][k]} in stock"
                    + (" / Shortage" if c.shortage(k, self.market) else ""),
                )
                for k in PRICES
            ] + [("basket", "Baskets and rations")]
        if p == "basket":
            return [("purchase", "Buy goods"), ("sale", "Sell goods"), ("food", "Trade rations")]
        if p == "food":
            return [
                ("buy_food", f"Buy {BUNDLE_SIZE} rations   /   Pay {BUNDLE_BUY} crowns"),
                ("sell_food", f"Sell {BUNDLE_SIZE} rations   /   Receive {BUNDLE_SELL} crowns"),
            ]
        if p in ("purchase", "sale"):
            buy = p == "purchase"
            source = c.stalls[self.market] if buy else c.cargo
            return [
                (
                    k,
                    (f"{k}   {self.cart.get(k, 0)}/{source[k]}   "
                    f"at {c.price(k, self.market)[0 if buy else 1]} crowns each     +"),
                )
                for k in PRICES
            ] + [("checkout", "Confirm purchase" if buy else "Confirm sale")]
        if p in PRICES:
            ask, bid = c.price(p, self.market)
            maximum, sale = c.limits(t, p)
            return [
                ("plus", f"Increase quantity   +    /    Buy up to {maximum}"),
                ("minus", f"Decrease quantity   -    /    Sell up to {sale}"),
                ("buy", f"Buy {self.qty}   /   Pay {ask * self.qty} crowns"),
                ("sell", f"Sell {self.qty}   /   Receive {bid * self.qty} crowns"),
                (
                    "maximum",
                    f"Set maximum purchase   /   {maximum}" if maximum else "No purchase available",
                ),
            ]
        if p == "rest":
            hours = (6 - t.hour) % 24 or 24
            food, herbs = c.meals()
            cost = f"Rations {food}   /   Herbs {herbs}"
            if self.field:
                return [
                    ("field_rest", f"Camp requires   /   {cost}"),
                    ("shift:0", f"Watch 1 duties   /   {len(c.duties[0])} assigned"),
                    ("shift:1", f"Watch 2 duties   /   {len(c.duties[1])} assigned"),
                ]
            if c.shortfall(t):
                label = "Rest to wage dispute" if hours >= 3 else "Accept arrears and rest"
                choices = [("sleep", f"{label}   /   {cost}")]
            else:
                choices = [("sleep", f"Confirm rest   /   {cost}")]
            if hours >= 3 and not c.shortfall(t):
                choices.append(("start_watch", "Pause one hour into second watch"))
            choices.extend(
                (f"shift:{i}", f"Watch {i + 1} duties   /   {len(c.duties[i])} assigned")
                for i in range(2)
            )
            return choices
        if p == "duties":
            roles = c.duties[self.shift]
            return [
                (
                    "role:" + role,
                    role + "   /   " + (member_name(roles[role]) if role in roles else "Open"),
                )
                for role in DUTIES
            ]
        if p == "worker":
            roles = c.duties[self.shift]
            return [
                (
                    "worker:" + key,
                    member_name(key)
                    + "   /   "
                    + (
                        "Recovering"
                        if key in c.recovering
                        else "Clear assignment"
                        if roles.get(self.role) == key
                        else next((r for r, worker in roles.items() if worker == key), "Available")
                    ),
                )
                for key in c.members
            ]
        if p == "watch":
            return [
                (
                    "resume_watch",
                    ("Carry debt to dawn   /   " if c.shortfall(t) else "Resume until dawn   /   ")
                    + (
                        "1 herb bundle"
                        if "Cook" in c.duties[1] and c.cargo["Herbs"]
                        else "1 ration"
                    ),
                ),
                ("leave_watch", "Leave early   /   No recovery"),
            ]
        if p == "journal":
            return [
                ("ledger", "View " + SASH.title),
                ("region", "Greyford road report"),
                ("ferry_log", "View " + FERRY.title),
                ("wagon_log", "View " + WAGON.title),
            ]
        if p == "ledger":
            return [("journal", "View " + ROLL.title), ("region", "Greyford road report")]
        if p == "region":
            return [
                ("journal", "View " + ROLL.title),
                ("ledger", "View " + SASH.title),
                ("survey_log", "View " + PINES.title),
            ]
        if p == "bounty" and not c.bounty.branch:
            if c.bounty.accepted is None:
                return [("accept", "Accept bounty"), ("close_bounty", "Refuse bounty")]
            return [("close_bounty", "Abandon bounty")]
        if p == "close_bounty":
            return [("end_bounty", "Confirm / Close contract permanently")]
        if p == "decline":
            return [("confirm_decline", "Confirm / Close this contract permanently")]
        if p == "weights":
            job = c.investigation
            if job.branch:
                return [("contact", "Town hall   /   Two Banks, One Ford" if "expose" in job.events
                         else "Fence   /   Silk Under Salt")]
            if job.accepted is None:
                return [("case:start", "Investigate the guild")]
            if "supplier" not in job.events:
                return [("case:supplier", "Read supplier ledger")]
            if "buyer" not in job.events:
                return [("case:buyer", "Read buyer ledger")]
            return [("expose", "Expose the guild"), ("bribe", "Take hush money")]
        if p in ("expose", "bribe"):
            return [("case:" + p, "Confirm decision")]
        if p == "job" and not c.parcel_end:
            if c.deadline is None:
                return (
                    [("parcel", "Accept sealed parcel"), ("decline", "Refuse job")]
                    if not t.town
                    else []
                )
            if t.hour > c.deadline:
                return [("parcel", "Return late parcel")] if not t.town else []
            if not t.town:
                return [("decline", "Abandon and return parcel")]
            if t.town == 1:
                return [("parcel", f"Deliver to {RULERS[c.ruler(1)]}   /   24 crowns")]
            return []
        return []

    def adjust_cart(self, item: str, step: int) -> None:
        count = max(0, min(99, self.cart.get(item, 0) + step))
        if count:
            self.cart[item] = count
        else:
            self.cart.pop(item, None)
        self.notice = ""

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> bool:
        key = e.key if e.type == pg.KEYDOWN else None
        click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
        p, t, c = self.page, self.t, self.c
        if self.market_closed:
            self.notice = "Quote expired. Market no longer available."
            return key is not None or click
        if p in REPORT_PAGES:
            for i, page in enumerate(REPORT_PAGES):
                if key == pg.K_1 + i or (click and report_row(i).collidepoint(pos)):
                    self.page, self.index = page, 0
                    return False
        if key == pg.K_ESCAPE or (click and BACK.collidepoint(pos)):
            if self.field and p == "rest":
                return True
            if p in REPORT_PAGES or p in ("town", "watch") or (self.road and p == "market"):
                return True
            self.page = "inn" if p in CANDIDATES else "market" if p in PRICES else "town"
            if p in ("purchase", "sale", "food"):
                self.cart.clear()
                self.page = "basket"
            if p == "basket":
                self.page = "market"
            if p in ("weapons", "suits", "shields", "slots", "history"):
                self.page = "kit"
            if p == "kit":
                self.page = "party"
            if p == "worker":
                self.page = "duties"
            if p == "duties":
                self.page = "rest"
            if p in ("negotiate", "end_ferry", "sail"):
                self.page = "ferry"
            if p == "close_escort":
                self.page = "escort"
            if p == "close_bounty":
                self.page = "bounty"
            if p in ("feed", "sell_grain", "quit_grain"):
                self.page = "grain"
            if p in ("family", "proof", "end_ring"):
                self.page = "ring"
            if p in ("hold_gate", "evac", "leave_bell"):
                self.page = "bell"
            if p in ("sell_map", "share_map", "quit_survey"):
                self.page = "pines"
            if p == "contact" and t.town == 1:
                self.page = "weights"
            if p in ("guild", "truce", "smuggle", "confess", "abandon"):
                self.page = "contact"
            if p in ("expose", "bribe"):
                self.page = "weights"
            if p == "decline":
                self.page = "job"
            previous = {
                "kit": "member:" + self.selected,
                "worker": "role:" + self.role,
                "duties": f"shift:{self.shift}",
                "close_escort": "",
                "close_bounty": "",
                "decline": "",
            }.get(p, p)
            self.index = next(
                (i for i, (action, _) in enumerate(self.options()) if action == previous), 0
            )
            self.notice = ""
            return False
        opts = self.options()
        if not opts:
            return False
        if p in CANDIDATES and p not in c.hired and key in (pg.K_LEFT, pg.K_RIGHT):
            self.compare_index = (self.compare_index + (1 if key == pg.K_RIGHT else -1)) % len(c.members)
            return False
        if p == "town" and key is not None and pg.K_1 <= key <= pg.K_9:
            if key - pg.K_1 >= len(opts):
                return False
            self.index = key - pg.K_1
            key = pg.K_RETURN
        if key in (pg.K_UP, pg.K_DOWN, pg.K_TAB):
            self.index = (self.index + (-1 if key == pg.K_UP else 1)) % len(opts)
            return False
        editing = p in ("purchase", "sale")
        remove = editing and e.type == pg.MOUSEBUTTONDOWN and e.button == 3
        if click or remove or e.type == pg.MOUSEMOTION:
            for i in range(len(opts)):
                if row(i, len(opts)).collidepoint(pos):
                    self.index = i
                    break
            else:
                return False
        if editing and (remove or key in (pg.K_LEFT, pg.K_RIGHT)):
            item = opts[self.index][0]
            if item in PRICES:
                self.adjust_cart(item, 1 if key == pg.K_RIGHT else -1)
            return False
        if not click and key not in (pg.K_RETURN, pg.K_KP_ENTER):
            return False
        action = opts[self.index][0]
        self.notice = ""
        if action in ("purchase", "sale"):
            self.page, self.index, self.quote = action, 0, c.quote(t)
            self.cart.clear()
        elif editing and action in PRICES:
            self.adjust_cart(action, 1)
        elif action in ("buy_food", "sell_food"):
            if self.quote is not None:
                self.notice = c.ration_trade(t, buy=action == "buy_food", quote=self.quote)
            self.quote = c.quote(t)
        elif action == "checkout":
            if self.cart and self.quote is not None:
                revision = c.trade_revision
                self.notice = c.checkout(t, self.cart, buy=p == "purchase", quote=self.quote)
                if revision != c.trade_revision:
                    self.cart.clear()
                    self.index = 0
                self.quote = c.quote(t)
            else:
                self.notice = "Choose goods first"
        elif action.startswith("grain:"):
            self.notice = c.grain_action(t, action[6:], self.quote)
            self.page, self.index = "grain", 0
        elif action.startswith("seal:"):
            if not c.seal_action(t, action[5:]):
                self.notice = "Make room for the seal."
            self.page, self.index = "ring", 0
        elif action.startswith("bell:"):
            self.notice = c.bell_action(t, action[5:])
            self.page, self.index = "bell", 0
            self.checkpoint_on_exit = c.camp is not None
            return self.checkpoint_on_exit
        elif action.startswith("survey:"):
            c.survey_action(t, action[7:])
            self.page, self.index = "pines", 0
        elif action.startswith("follow:"):
            if not c.contact_action(t, action[7:]):
                self.notice = "Check pack space, funds and location."
            self.page, self.index = "contact", 0
        elif action.startswith("case:"):
            c.investigate(t, action[5:])
            self.page, self.index = "weights", 0
        elif action == "rescue":
            self.notice = "Rescue remembered. Loyalty already counted."
        elif action.startswith("undo:"):
            self.notice = "Bandage returned" if c.undo_favor(action[5:]) else "Check pack space"
            self.page, self.index = "kit", 0
        elif action.startswith("favor:"):
            done = c.repay_care(action[6:])
            self.notice = "Favor returned. Loyalty +1" if done else "Need a bandage"
            self.page, self.index = "kit", 0
        elif action == "theft":
            self.quote = c.quote(t)
            self.page, self.index = "theft", 0
        elif action == "take":
            self.notice = c.take_herbs(t, self.quote)
            self.page, self.index, self.quote = "town", 0, None
        elif action == "permit":
            self.notice = "Pass granted. Warrant remains." if c.buy_pass(t) else "Check funds"
            self.page, self.index = "town", 0
        elif action.startswith("pay:"):
            self.page = "town"
            paid = c.pay_restitution(t, int(action[4:]))
            self.index = 0
            self.notice = "Warrant cleared. Standing unchanged." if paid else "Not enough crowns"
        elif action.startswith("shift:"):
            self.shift = int(action[-1])
            self.page, self.index = "duties", 0
        elif action.startswith("role:"):
            self.role = action[5:]
            self.page, self.index = "worker", 0
        elif action.startswith("worker:"):
            key = action[7:]
            try:
                c.plan_watch(
                    self.shift,
                    self.role,
                    None if c.duties[self.shift].get(self.role) == key else key,
                )
            except ValueError as error:
                self.notice = str(error)
            else:
                self.page, self.index = "duties", list(DUTIES).index(self.role)
        elif action.startswith("member:"):
            self.selected = action.split(":")[1]
            self.page, self.index = "kit", 0
        elif action == "reserve" or action.startswith("slot:"):
            self.notice = c.assign(self.selected, None if action == "reserve" else int(action[5:]))
            self.page, self.index = "party", 0
        elif action.startswith("item:"):
            self.notice = c.equip(self.selected, action[5:])
            self.page, self.index = "kit", 0
        elif action.startswith("rescue:"):
            self.notice = c.rescue_action(t, action[7:], cleared=self.road_clear)
            self.page, self.index = "ferry", 0
        elif action == "board":
            self.notice = c.ferry_block(t)
            if not self.notice and c.cross_river(t):
                self.notice = "Arrived in Greyford by ferry."
                self.checkpoint_on_exit = True
                return True
        elif action.startswith("wagon:"):
            self.notice = c.escort_action(t, action[6:])
            self.page, self.index = "escort", 0
        elif action == "compare":
            self.compare_index = (self.compare_index + 1) % len(c.members)
        elif action == "joined":
            return False
        elif action == "equip_hire":
            self.selected, self.page, self.index = p, "kit", 0
        elif action == "hire":
            self.notice = c.hire(t, p)
        elif action in ("accept", "end_bounty"):
            choice = (
                "accept"
                if action == "accept"
                else ("refuse" if c.bounty.accepted is None else "abandon")
            )
            self.notice = c.bounty_action(t, choice)
            self.page, self.index = "bounty", 0
        elif action == "confirm_decline":
            self.notice = c.decline(t)
            self.page, self.index = "job", 0
        elif action == "parcel":
            self.notice = c.parcel(t)
        elif action in ("plus", "minus"):
            self.qty = max(1, min(99, self.qty + (1 if action == "plus" else -1)))
        elif action == "maximum":
            self.qty = max(1, c.limits(t, p)[0])
        elif action in ("buy", "sell"):
            if self.quote is None:
                self.notice = "Review the new quote"
            else:
                self.notice = c.trade(t, p, self.qty, buy=action == "buy", quote=self.quote)
            self.quote = c.quote(t)
        elif action == "start_watch":
            self.notice = c.start_watch(t)
            self.checkpoint_on_exit = c.camp is not None
            return self.checkpoint_on_exit
        elif action in ("resume_watch", "leave_watch"):
            self.notice = c.end_watch(t, leave=action == "leave_watch")
            self.checkpoint_on_exit = c.camp is None
            return self.checkpoint_on_exit
        elif action == "field_rest" and self.field:
            patrols, point = self.field
            start = t.hour
            self.notice = patrols.field_rest(point, t, c)
            self.checkpoint_on_exit = t.hour != start
            return self.checkpoint_on_exit
        elif action == "sleep":
            self.notice = c.rest(t)
            if c.camp is not None:
                self.checkpoint_on_exit = True
                return True
            self.page, self.index = "town", 0
        else:
            self.page, self.index, self.qty = action, 0, 1
            self.quote = c.quote(t) if action in PRICES or action in ("food", "feed", "sell_grain") else None
        return False

    def draw(self, s: pg.Surface, world: pg.Surface) -> None:
        p, t, c = self.page, self.t, self.c
        if self.market_closed:
            pg.transform.smoothscale(world, s.get_size(), s)
            s.fill((66, 66, 66), special_flags=pg.BLEND_RGB_MULT)
            panel = pg.Rect(382, 242, 516, 236)
            pg.draw.rect(s, INK, panel, border_radius=10)
            pg.draw.rect(s, GOLD, panel, 2, border_radius=10)
            text(s, "Quote expired", 428, 275, 30, GOLD)
            text(s, "Market no longer available. No trade made.", 428, 326, 20)
            button(s, pg.Rect(428, 390, 424, 48), "Return to map   [Esc]", True)
            return
        scene = "village" if t.town == 0 else "ford" if t.town == 1 else "road"
        title = TOWNS[t.town]
        if p == "town" and c.ruler(t.town) != "local":
            title += " / " + RULERS[c.ruler(t.town)]
        lines = [f"Local standing  {c.standing[t.town]}", "Time stands still while you browse."]
        if p == "town":
            if c.rival_phase:
                lines[1] = REPORTS[c.rival_phase]
                if c.rival_phase == 1:
                    need = max(0, RELIEF_LOAD - c.relief_stock)
                    lines[1] = f"Greyford siege   /   Sell {need} more linen there" if need else "Greyford supplied. Await relief."
            if c.restitution(t):
                lines[1] = {
                    "permit": "Permit valid. Warrant remains.",
                    "pursued": "Guards evaded. Warrant remains.",
                }.get(c.passage.get(TOWN_IDS[t.town], ""), f"Guards will pursue on departure (+{PURSUIT_HOURS}h).")
            if c.deadline is not None and not c.paid and len(self.options()) == 6:
                left = c.deadline - t.hour
                lines[0] += "   /   Roll " + (f"{left}h left" if left >= 0 else "overdue")
        if p == "warrant":
            title = f"Warrant / {TOWNS[t.town]}"
            lines = ["Restitution clears local heat only.", "Standing remains unchanged."]
            if TOWN_IDS[t.town] not in c.passage:
                lines[1] = f"Permit avoids pursuit (+{PURSUIT_HOURS}h). Debt stays."
        elif p == "theft":
            title, scene = "The merchant sees you", "stall"
            guild = c.reputation.get("guild", 0)
            lines = [
                f"Standing {c.standing[t.town]} to {c.standing[t.town] - 1}   /   Guild {guild} to {guild - GUILD_LOSS}",
                f"Local warrant   /   {RESTITUTION_PER_POINT} crowns to clear",
            ]
        elif p == "inn":
            title, scene = "The Black Reed", "inn"
            lines = [
                f"Roster openings   /   {c.openings}" if c.openings else "Roster full",
                "Inspect a recruit before paying." if c.hiring_pool else "No recruits remain here.",
            ]
        elif p in CANDIDATES:
            r = CANDIDATES[p]
            title, scene = r.name, "inn" if p == "ines" else "road"
            lines = [
                r.kind + "   /   " + r.story,
                f"Fee  {r.fee}     ·     Daily wage  {r.wage}     ·     "
                + ("Hired" if p in c.hired else f"After hire  {t.gold - r.fee}"),
            ]
        elif p == "food":
            title, scene = "Ration bundles", "stall"
            lines = [
                f"Food {t.food}/36   /   Merchant bundles {c.ration_lots[self.market]}",
                f"Merchant purse {c.cash[self.market]}   /   Separate food storage",
            ]
        elif p == "basket":
            title, scene = "Baskets and rations", "stall"
            lines = ["Choose one side of the trade.", "Back discards unconfirmed goods."]
        elif p in ("purchase", "sale"):
            buy = p == "purchase"
            title, scene = ("Buy goods" if buy else "Sell goods"), "stall"
            summary = f"Pack {c.load}/{CAPACITY}   /   Merchant has {c.cash[self.market]} crowns"
            if self.cart and self.quote is not None:
                total = c.cart_total(t, self.cart, buy=buy, quote=self.quote)
                if isinstance(total, str):
                    summary = total
                else:
                    weight = sum(WEIGHT[k] * n for k, n in self.cart.items())
                    load = c.load + (weight if buy else -weight)
                    summary = f"{-total:+d} crowns   /   Balance {t.gold - total}   /   Pack {load}/{CAPACITY}"
            lines = ["Click to add, right-click to remove. Or use Left / Right.", summary]
        elif p == "market" or p in PRICES:
            title, scene = ("Market" if p == "market" else p), "stall"
            lines = [
                f"Merchant purse   /   {c.cash[self.market]} crowns"
                + (f"   /   Free load {c.trader_room}" if self.road else ""),
                f"Pack   {c.load}/{CAPACITY}    /    "
                + (f"Guild discount {c.discount(self.market)} per unit"
                   if c.discount(self.market) else "Select goods to trade"),
            ]
            if p in PRICES:
                lines = [
                    f"Company  {c.cargo[p]}    /    Merchant  {c.stalls[self.market][p]}",
                    f"Pack {c.load}/{CAPACITY}  /  Unit load {WEIGHT[p]}  /  Merchant has {c.cash[self.market]} crowns",
                ]
        elif p in ("ferry", "ferry_log", "negotiate", "end_ferry", "sail"):
            title, scene = FERRY.title, "road"
            job = c.ferry
            status = "Accept at Eastbank. No deadline."
            if job.receipt:
                status = f"Ferry restored   /   Paid {FERRY.reward} crowns"
            elif job.branch:
                status = job.branch.capitalize() + "   /   Ferry closed"
            elif job.rescue:
                status = job.rescue.capitalize() + "   /   Return to Eastbank"
            elif job.accepted is not None:
                status = "Find the ferryman in Saltwick."
            if p == "negotiate":
                status = f"After payment {t.gold - RANSOM} crowns" if t.gold >= RANSOM else "Not enough crowns."
            if p == "end_ferry":
                status = "Close permanently? Esc cancels."
            lines = ["Eastbank quays   /   Rescue", status]
            if p == "sail":
                arrive = t.hour + FERRY_HOURS
                lines = [
                    f"Greyford   /   Day {1 + arrive // 24} at {arrive % 24:02}:00",
                    c.ferry_block(t) or f"{FERRY_FARE} crowns   /   {FERRY_HOURS} rations   /   Payroll {c.payroll_at(arrive)}",
                ]
        elif p in ("escort", "wagon_log", "close_escort"):
            title, scene = WAGON.title, "road"
            job = c.escort
            status = "Accept at Greyford. No deadline."
            if job.branch:
                status = f"Paid {job.escort_fee} crowns" if job.branch == "paid" else job.branch.capitalize()
            elif "arrived" in job.events:
                status = f"Collect {job.escort_fee} crowns at Highwatch."
            elif job.accepted is not None:
                status = "Guard the wagon on the Highwatch road."
                if "raided" in job.events:
                    status = "Raided. Recover the load at Highwatch."
            if p == "close_escort":
                status = "Close permanently? Esc cancels."
            lines = ["Greyford to Highwatch   /   Wagon escort", status]
        elif p in ("grain", "grain_log", "feed", "sell_grain", "quit_grain"):
            title = GRAIN.title
            status = "Accept in Dunmere. Supply Greyford." if c.rival_phase in (1, 2) else "No current siege."
            if c.grain.accepted is not None:
                status = "Supply Greyford before relief arrives."
            if p == "feed":
                status = "Give to residents for +1 standing?"
            if p == "sell_grain":
                status = f"Take {GRAIN.reward} crowns and lose 1 standing?"
            if c.grain.branch:
                status = {
                    "town": "Town fed   /   Standing +1",
                    "occupiers": f"Sold for {GRAIN.reward} crowns   /   Standing -1",
                    "expired": "Siege lifted. Contract expired.",
                    "abandoned": "Closed without payment.",
                }[c.grain.branch]
            lines = ["Dunmere   /   Greyford siege", status]
        elif p in ("ring", "ring_log", "family", "proof", "end_ring"):
            title, scene = RING.title, "road"
            status = "Meet the family in Highwatch."
            if c.ring.accepted is not None:
                status = "Search the mud at Eastbank quay."
            if "recovered" in c.ring.events:
                status = "Seal in pack. Hand over in Highwatch."
            if c.ring.branch:
                status = {
                    "return": f"Returned   /   Paid {RING.reward} crowns",
                    "evidence": "Evidence filed   /   Highwatch standing +1",
                    "abandoned": "Closed without pay.",
                }[c.ring.branch]
            lines = ["Highwatch family   /   No deadline", status]
        elif p in ("bell", "bell_log", "hold_gate", "evac", "leave_bell"):
            title, scene = BELL.title, "road"
            dawn = c.bell.deadline or t.hour + ((6 - t.hour) % 24 or 24)
            status = "Choose a defence plan."
            if c.bell.accepted is not None:
                status = "Hold both watches." if "guard" in c.bell.events else "Report at Ashmill by dawn."
            if c.bell.branch:
                status = {
                    "held": "Gate held. Payment received.",
                    "escorted": "Escorted. Payment received.",
                    "expired": "Missed dawn. No payment.",
                    "abandoned": "Closed without payment.",
                }[c.bell.branch]
            lines = [f"Saltwick   /   Day {1 + dawn // 24} at 06:00", status]
        elif p in ("pines", "survey_log", "sell_map", "share_map", "quit_survey"):
            title, scene = PINES.title, "road"
            status = "Accept the survey in Ashmill."
            if c.survey.accepted is not None:
                status = "Walk to the pines northeast of Ashmill."
            if "surveyed" in c.survey.events:
                status = "Tower found. Return to Ashmill." if p == "survey_log" else "Choose who receives the route."
            if c.survey.branch:
                status = {
                    "sell": f"Route sold   /   Received {PINES.reward} crowns",
                    "share": "Route shared   /   Ashmill standing +1",
                    "abandon": "Abandoned without payment.",
                }[c.survey.branch]
            if p == "quit_survey":
                status = "Close permanently without pay?"
            lines = ["Ashmill   /   No deadline", status]
        elif p == "region":
            title, scene = "Greyford road report", "road"
            lines = [
                f"Greyford   /   {RULERS[c.ruler(1)]}",
                f"Linen in stock {c.stalls[1]['Linen']}   /   Shortage {c.shortage('Linen', 1)}",
            ]
        elif p in ("contact", "guild", "truce", "confess", "smuggle", "abandon"):
            job = c.contact_job
            ford = job.template == FORD.key
            title, scene = (FORD if ford else SILK).title, "road"
            status = "Confirm   /   " + p if p != "contact" else "No deadline. Review terms first."
            if p == "abandon":
                status = "End permanently? Esc cancels."
            if job.accepted is not None and p == "contact":
                status = "Agree bridge terms." if ford else "Take the silk to Eastbank customs."
            if job.branch:
                status = "Settled   /   " + job.branch
                if job.branch == "truce":
                    status = f"Truce   /   {max(0, job.progress + TRUCE_HOURS - t.hour)} hours left"
            lines = ["Greyford town hall" if ford else "Fence   /   Eastbank customs", status]
        elif p in ("weights", "expose", "bribe"):
            title, scene = WEIGHTS.title, "road"
            source = "Delivery receipt" if c.paid else "Market rumour"
            status = {
                "expose": "Confirm exposure   /   No payment",
                "bribe": "Confirm bribe   /   Lose local trust",
            }.get(p, "Compare both ledgers.")
            if c.investigation.branch:
                status = "Fraud exposed" if "expose" in c.investigation.events else "Hush money received"
            lines = ["Greyford   /   " + source, status]
        elif p in ("job", "journal", "decline"):
            title = ROLL.title
            lines = [f"Dunmere to Greyford   /   {ROLL.reward} crowns", c.journal(t)]
            if not c.parcel_end and c.deadline is None and p == "job" and t.town == 0:
                due = t.hour + ROLL.hours
                lines[1] = f"Accept now / Due day {1 + due // 24} at {due % 24:02}:00"
            if p == "decline":
                lines = [
                    "Close the job without payment?",
                    "Esc cancels. Any parcel returns to Dunmere.",
                ]
        elif p in ("bounty", "ledger", "close_bounty"):
            title = SASH.title
            gang = GANG_IDS[SASH.target]
            status = c.bounty.stage(t.hour).capitalize()
            lines = [
                f"Issuer   /   Eastbank    /    {status}",
                f"No deadline / Patrol fee {gang.reward} crowns",
            ]
            if p == "close_bounty":
                lines = ["Close the bounty permanently?", "Esc cancels. No penalty."]
        elif p in ("duties", "worker"):
            title = f"Watch {self.shift + 1}   /   " + ("Duties" if p == "duties" else self.role)
            role = list(DUTIES)[self.index] if p == "duties" else self.role
            lines = [
                "Conceal camp from patrols" if self.field and role == "Watch" else DUTIES[role],
                "One duty each. Unassigned soldiers rest."
                if p == "duties"
                else "Select the assigned soldier again to clear.",
            ]
        elif p == "watch":
            title = "Wage dispute" if c.shortfall(t) else "Second watch"
            if "guard" in c.bell.events and not c.bell.branch:
                title = "The Third Bell   /   Leave forfeits pay"
            hours = c.camp["dawn"] - t.hour
            lines = [
                f"{hours}h to dawn   /   Wages due {c.dawn_payroll(t)}",
                f"Pay {t.gold} at dawn   /   Owe {c.shortfall(t)} crowns"
                if c.shortfall(t)
                else "First watch complete   /   Town shelter",
            ]
        elif p == "rest":
            title = "Plan field camp" if self.field else "Rest until dawn"
            hours = (6 - t.hour) % 24 or 24
            end, finished = t.hour + hours, 2
            if self.field:
                patrols, point = self.field
                risks = patrols.camp_risks(point, t.hour)
                for i, risk in enumerate(risks):
                    if risk and "Watch" not in c.duties[i]:
                        end, finished = risk[0], i
                        break
            due = c.payroll_at(end)
            outcome = f"Raid at {end % 24:02}:00" if finished < 2 else "Wake at 06:00"
            if not c.paid and c.deadline is not None and end > c.deadline:
                outcome += " / Parcel overdue"
            lines = [f"Rest {end - t.hour} hours   /   Wages due  {due}", outcome]
            if self.field and (hours < 3 or t.food < c.meals()[0]):
                lines = ["Cannot make camp", "Need three hours and supplies for both watches"]
                finished, end, due, risks = 0, t.hour, 0, []
        elif p == "slots":
            title = "Deployment order"
            lines = [
                member_name(self.selected) + " / Choose a slot",
                "Wounded soldiers sit out until rested.",
            ]
        elif p in ("kit", "weapons", "suits", "shields"):
            title = member_name(self.selected)
            weapon, suit, shield = c.kit(self.selected)
            lines = [
                f"{weapon}   /   {suit}   /   Shield: {shield}",
                "Choose another owner to swap."
                if p != "kit"
                else "Two-handed weapons stow shields.",
            ]
            if p == "kit" and (self.memories() or self.selected in c.missed_pay):
                lines[1] = f"Loyalty {c.loyalty(self.selected):+d}   /   See shared history"
        elif p == "history":
            title = member_name(self.selected)
            wages = ""
            if self.selected in c.missed_pay:
                day = 1 + c.missed_pay[self.selected] // 24
                status = "Overdue" if c.arrears else "Settled"
                wages = f"Missed pay day {day}   /   {status}"
            lines = [
                f"Loyalty {c.loyalty(self.selected):+d}   /   Bandages {c.cargo['Bandages']}",
                wages or "Select a companion to review shared events.",
            ]
        elif p == "party":
            title = "The company"
            lines = [
                f"{len(c.available)} ready    /    {c.wages} crowns daily",
                f"Unpaid wages    {c.arrears} crowns",
            ]
            scene = "road"
        s.fill(INK)
        art = backdrop("road" if self.field else scene)
        s.blit(art if art is not None else pg.transform.smoothscale(world, (754, 648)), (0, 72))
        if p in REPORT_PAGES:
            draw_index(s, p, c, t.hour)
        pg.draw.line(s, GOLD, (754, 72), (754, 720))
        pg.draw.line(s, GOLD, (0, 71), (1280, 71))
        heading = "ROAD TRADER" if self.road else TOWNS[t.town].upper()
        if self.field:
            heading = "FIELD CAMP"
        text(s, "JOURNAL" if p in REPORT_PAGES else heading, 36, 19, 26, GOLD)
        text(s, f"Day {1 + t.hour // 24}    /    {t.hour % 24:02}:00", 440, 22)
        text(s, f"{t.gold} crowns      /      {t.food} rations", 804, 20, 23, GOLD)
        text(s, title, 804, 95, 36, GOLD)
        for i, line in enumerate(lines):
            text(s, line, 804, 152 + 31 * i, 20)
        if p == "market" and (report := inbound(c, self.market)):
            text(s, report, 804, 207, 16, GOLD)
        options = self.options()
        for i, (_, name) in enumerate(options):
            label = f"{i + 1}.  {name}" if p == "town" else name
            button(s, row(i, len(options)), label, i == self.index)
        if p in ("weapons", "suits", "shields") and self.options():
            item = self.options()[self.index][0].removeprefix("item:")
            first, second = equipment_preview(c, self.selected, item)
            text(s, first, 804, 519, 18, GOLD)
            text(s, second, 804, 546, 18)
        if p in CANDIDATES:
            joined = p in c.hired
            kit, skill = kit_summary(*(c.kit(p) if joined else DEFAULTS[r.kind]))
            text(s, kit, 804, 344, 18, GOLD)
            text(s, skill, 804, 370, 18)
            pay = c.dawn_payroll(t) + (0 if joined else r.wage)
            remaining = t.gold - (0 if joined else r.fee) - pay
            result = f"{remaining} left" if remaining >= 0 else f"short by {-remaining}"
            text(s, f"Day {1 + c.next_pay // 24} at {c.next_pay % 24:02}:00   /   Payroll {pay}   /   {result}", 804, 396, 18)
            if not joined:
                text(s, "Fit for duty   /   Starting loyalty +0", 804, 422, 18)
                other = c.members[self.compare_index]
                status = "Reserve" if other in c.reserves else "Formation"
                text(s, f"{member_name(other)}   /   {status}", 804, 460, 19, GOLD)
                kit, skill = kit_summary(*c.kit(other))
                text(s, kit, 804, 488, 18)
                text(s, skill, 804, 514, 18)
                health = "Recovering" if other in c.recovering else "Fit"
                wage = CANDIDATES[other].wage if other in CANDIDATES else 0
                text(s, f"{health}   /   Loyalty {c.loyalty(other):+d}   /   Daily wage {wage}", 804, 540, 18)
        if p in PRICES:
            ask, bid = c.price(p, self.market)
            maximum, sale = c.limits(t, p)
            for i, (label, price, limit, change) in enumerate(
                [("Buy", ask, maximum, self.qty), ("Sell", bid, sale, -self.qty)]
            ):
                if self.qty <= limit:
                    result = f"{t.gold - change * price} crowns  /  Load {c.load + change * WEIGHT[p]}/{CAPACITY}"
                elif (
                    i
                    and self.road
                    and self.qty <= c.cargo[p]
                    and self.qty * WEIGHT[p] > c.trader_room
                ):
                    result = "Trader has no room"
                elif i:
                    result = (
                        "Not enough goods" if self.qty > c.cargo[p] else "Merchant lacks crowns"
                    )
                elif self.qty > c.stalls[self.market][p]:
                    result = "Not enough stock"
                elif self.qty * ask > t.gold:
                    result = "Not enough crowns"
                else:
                    result = "Pack capacity exceeded"
                text(s, f"{label} at {price}  /  {result}", 804, 516 + i * 28, 18, GOLD)
        if p in ("duties", "worker"):
            herbs, linen, bandages = c.watch_stock(t, self.shift)
            text(
                s,
                f"At start   /   Herbs {herbs}   /   Linen {linen}   /   Bandages {bandages}",
                804,
                522,
                18,
                GOLD,
            )
            text(s, "Missing materials skip that task.", 804, 548, 17)
        if p == "rest" and self.field:
            for i, risk in enumerate(risks):
                detail = "No nearby patrol"
                if risk:
                    hour, gang = risk
                    if "Watch" in c.duties[i]:
                        detail = f"Guard conceals camp   /   {gang.name}"
                    else:
                        detail = f"Raid at {hour % 24:02}:00   /   Assign a guard"
                if i > finished:
                    detail = "Cancelled by raid"
                text(s, f"Watch {i + 1}   /   {detail}", 804, 414 + 30 * i, 18, GOLD)
            herbs = min(c.cargo["Herbs"], sum("Cook" in d for d in c.duties[:finished]))
            used = f"Used by {end % 24:02}:00 / Rations {finished - herbs} / Herbs {herbs}"
            text(s, used, 804, 482, 18)
            text(s, "Medic care only. No town recovery.", 804, 510, 18)
            if due > t.gold:
                text(s, f"Unpaid wages: {due - t.gold} crowns", 804, 538, 18, GOLD)
        elif p == "rest":
            lack = max(0, c.meals()[0] - t.food)
            shelter = f"Need {lack} more rations" if lack else "Town shelter   /   No raid risk"
            text(s, shelter, 804, 468, 18, GOLD)
            if hours >= 3:
                cost = "1 herb bundle" if "Cook" in c.duties[0] and c.cargo["Herbs"] else "1 ration"
                text(s, f"Pause after {hours // 2 + 1}h   /   {cost}", 804, 502, 18)
            warning = (
                f"Short by {c.shortfall(t)} crowns. Unpaid wages carry over."
                if c.shortfall(t)
                else "Treatment each watch. Full recovery at dawn."
            )
            text(s, warning, 804, 536, 18)
        if p == "watch":
            for i, roles in enumerate(c.duties):
                text(
                    s,
                    ("Watch 1" if i == 0 else "Pending")
                    + "   /   "
                    + (", ".join(sorted(roles)) or "Rest"),
                    804,
                    380 + i * 38,
                    18,
                    GOLD,
                )
            text(
                s,
                "Leave to raise funds before payday."
                if c.shortfall(t)
                else "Only finished watches spend supplies.",
                804,
                470,
                18,
            )
            if c.deadline is not None and not c.paid and t.hour + hours > c.deadline:
                text(s, "Parcel overdue by dawn", 804, 510, 19, GOLD)
        if p == "history" and self.index < len(self.memories()):
            pair = self.memories()[self.index]
            if pair in c.care:
                hour, returned = c.care[pair]
                status = "Favor returned" if returned else "Favor pending"
                text(s, f"Treated day {1 + hour // 24} at {hour % 24:02}:00 / {status}", 804, 515, 18)
                if returned:
                    text(s, "Undo returns one bandage to the pack.", 804, 542, 18)
            if pair in c.rescues:
                text(s, f"Rescued in battle {c.rescues[pair]}   /   +1 loyalty", 804, 487, 18, GOLD)
        if p == "warrant":
            authority = RULERS[c.ruler(t.town)]
            passage = {
                "permit": "Permit valid",
                "pursued": "Guards evaded",
            }.get(c.passage.get(TOWN_IDS[t.town]), "Pursuit on departure")
            text(s, f"{authority}   /   {passage}", 804, 421, 19, GOLD)
            standing = c.standing[t.town]
            guild = c.reputation.get("guild", 0)
            text(s, f"After payment   /   Standing {standing}   /   Guild {guild}", 804, 459, 18)
            balance = t.gold - c.restitution(t)
            result = f"Balance after payment   /   {balance} crowns" if balance >= 0 else (
                f"Need {-balance} more crowns to clear the warrant"
            )
            text(s, result, 804, 494, 18)
        if p == "food":
            schedule = (
                "Road trader / Stock changes through trade only"
                if self.road
                else f"Dawn restock +{DAWN_BUNDLES} / Target {TOWN_FOOD_TARGET} bundles"
            )
            text(s, schedule, 804, 472, 18)
            for i, buy in enumerate((True, False)):
                outcome = c.ration_preview(t, buy=buy, quote=self.quote or c.quote(t))
                if not isinstance(outcome, str):
                    _, food, total = outcome
                    outcome = f"{food} rations / {t.gold - total} crowns left"
                label = "Buy" if buy else "Sell"
                text(s, f"{label}   /   {outcome}", 804, 381 + 36 * i, 19, GOLD)
        if p in ("ferry", "ferry_log", "negotiate", "end_ferry", "sail"):
            details = [
                f"Defeat the Red Sashes or pay {RANSOM} crowns.",
                f"Return him to Eastbank for {FERRY.reward} crowns.",
                "No deposit. No fee if abandoned.",
                "His return restores the Greyford ferry.",
            ]
            if c.ferry.rescue:
                details[0] = (
                    "Ransom paid. The ferryman is free."
                    if c.ferry.rescue == "ransomed" else "Ferryman extracted without ransom."
                )
            if c.ferry.branch:
                details = ([
                    f"Eastbank to Greyford   /   {FERRY_HOURS} hours",
                    f"Fare {FERRY_FARE} crowns and {FERRY_HOURS} rations.",
                    "Wages and deadlines still apply.",
                    "No road patrols during the crossing.",
                ] if c.ferry.receipt else ["No payment. The ferry remains closed."])
            for i, line in enumerate(details):
                text(s, line, 804, 402 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("escort", "wagon_log", "close_escort"):
            details = [
                "Take the direct road from Greyford.",
                "Cross-country travel leaves the wagon behind.",
                f"Intact delivery earns {WAGON.reward} crowns.",
                "Only victory protects the full load in a raid.",
                f"Recover surviving cargo for {WAGON.reward // 2} crowns.",
            ]
            for i, line in enumerate(details):
                text(s, line, 804, 361 + i * 37, 18, GOLD if not i else PAPER)
        if p in ("grain", "grain_log", "feed", "sell_grain", "quit_grain"):
            end = c.rival_start + SIEGE_HOURS + (OCCUPATION_HOURS if c.rival_phase == 2 else 0)
            details = [
                f"One grain bundle   /   {BUNDLE_SIZE} carried rations",
                "Residents   /   +1 Greyford standing",
                f"Occupiers only   /   {GRAIN.reward} crowns, -1 standing",
                f"Review day {end // 24 + 1}, {end % 24:02}:00. Ends at relief.",
                "Abandon in Dunmere. Keep your food.",
            ]
            if p == "quit_grain":
                details = ["Close permanently? No payment or penalty."]
            if c.rival_phase not in (1, 2):
                details = ["Available during a Greyford siege."]
            if c.grain.branch:
                details = ["Relief contract closed."]
            for i, line in enumerate(details):
                text(s, line, 804, 401 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("ring", "ring_log", "family", "proof", "end_ring"):
            details = [
                "The seal takes one pack space.",
                f"Family   /   {RING.reward} crowns on return",
                "Town hall   /   Evidence, +1 local standing",
                "The seal identifies the heir. Guilt is unproven.",
                "Abandon before recovery at no cost.",
            ]
            if p in ("family", "proof", "end_ring"):
                details[0] = {
                    "family": "Return it and forgo the evidence claim?",
                    "proof": "Submit the seal and forgo payment?",
                    "end_ring": "Close permanently without pay?",
                }[p]
            if c.ring.branch:
                details = ["Recovery closed."]
            for i, line in enumerate(details):
                text(s, line, 804, 401 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("bell", "bell_log", "hold_gate", "evac", "leave_bell"):
            details = [
                f"Reward   /   {BELL.reward} crowns, +1 Saltwick standing",
                "Hold   /   Set a guard on both camp watches.",
                f"Escort   /   Spend {EVAC_FOOD} rations plus 7h travel.",
                "Delays can cost the fee. Report by dawn.",
                "Leaving early forfeits pay and spent food.",
            ]
            if p == "hold_gate":
                food, herbs = c.meals()
                details[1:4] = [
                    "Set both guards in Camp. Allow at least 3h.",
                    f"Meals   /   {food} rations and {herbs} herbs",
                    f"Payroll {c.dawn_payroll(t)}   /   Pause in watch two.",
                ]
            if c.bell.branch:
                details = [details[0]] if c.bell.branch in ("held", "escorted") else ["Spent supplies are not returned."]
            for i, line in enumerate(details):
                text(s, line, 804, 401 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("pines", "survey_log", "sell_map", "share_map", "quit_survey"):
            details = [
                "Search the gold ring off the road.",
                "Reach the ruins and return to Ashmill.",
                f"Sell the route   /   {PINES.reward} crowns",
                "Tell travellers   /   +1 local standing",
                "Abandon in Ashmill without pay or fine.",
            ]
            if "surveyed" in c.survey.events:
                details[0:2] = ["Survey complete   /   Choose one outcome."]
            if c.survey.branch:
                details = ["Survey closed."]
            for i, line in enumerate(details):
                text(s, line, 804, 401 + i * 33, 18, GOLD if not i else PAPER)
        if p == "region":
            for i, line in enumerate(regional_report(c)):
                text(s, line, 804, 401 + i * 29, 18, GOLD if not i else PAPER)
        if p in ("ledger", "bounty"):
            details = [
                f"Find {SASH_LEADER} with the {gang.name} on the road",
                f"between {TOWNS[gang.a]} and {TOWNS[gang.b]}.",
                "Victory pays the patrol fee once.",
                {
                    "paid": f"Receipt   /   {gang.reward} crowns",
                    "offered": "Visit Eastbank for the contract.",
                    "active": "Search the dashed road on the overview.",
                    "unavailable": "The patrol was already defeated.",
                }.get(c.bounty.stage(t.hour), "Contract closed without payment."),
            ]
            if c.bounty.branch:
                details[0] = f"{gang.name}   /   {SASH_LEADER}"
                details[1] = f"{TOWNS[gang.a]} to {TOWNS[gang.b]}"
                details[2] = "Patrol fee settled." if c.bounty.receipt else "Contract closed."
            if c.bounty.target_report:
                details.append(f"{SASH_LEADER}   /   {c.bounty.target_report}")
            for i, line in enumerate(details):
                text(s, line, 804, 364 + i * 36, 18, PAPER)
        if p in ("contact", "guild", "truce", "confess", "smuggle", "abandon"):
            details = [
                "Greyford to Eastbank   /   Either direction",
                "Pay the toll first. Refund on road entry.",
                f"Guild   /   +1 reputation, {FORD.reward} back each time.",
                f"Truce   /   Spend {TRUCE_COST} for full refunds for {TRUCE_HOURS}h.",
            ] if c.contact_job.template == FORD.key else [
                "Silk under salt takes one pack space.",
                "Confess   /   No fee or added warrant.",
                f"Smuggle   /   +{SILK.reward} crowns, +1 local heat.",
                "Smuggling costs 1 Eastbank standing.",
                "Existing warrants remain either way.",
            ]
            if p == "abandon":
                details = ["No payment, fine or change to standing.", "The job cannot be accepted again."]
                if c.contact_job.template == SILK.key:
                    details.append("Return the silk and free one pack space.")
            elif c.contact_job.branch:
                details = contact_report(c, t.hour)
            for i, line in enumerate(details):
                text(s, line, 804, 402 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("weights", "expose", "bribe"):
            events = c.investigation.events
            details = [
                "Lot 7   /   Salt sold through the guild",
                "Supplier shipped 8 sacks." if "supplier" in events else "Supplier ledger unread.",
                "Buyer billed for 10 sacks." if "buyer" in events else "Buyer ledger unread.",
                "Expose   /   Report fraud to the town hall.",
                f"Bribe   /   +{WEIGHTS.reward} crowns, -1 Greyford standing.",
            ]
            if c.investigation.branch:
                details[3:] = ["Lead   /   Town hall"] if "expose" in events else [
                    f"Received {WEIGHTS.reward} crowns. Greyford standing -1.", "Lead   /   Fence",
                ]
            for i, line in enumerate(details):
                text(s, line, 804, 402 + i * 33, 18, GOLD if not i else PAPER)
        if p in ("journal", "job"):
            due = f"Within {ROLL.hours} hours of acceptance"
            if c.paid:
                due = f"Receipt   /   {ROLL.reward} crowns"
            elif c.deadline is not None and t.hour > c.deadline:
                due = f"Due day {1 + c.deadline // 24} at {c.deadline % 24:02}:00"
            details = [
                "Issuer   /   Dunmere",
                "Deliver the sealed roll to Greyford.",
                due,
                "Late or leaving early? Return it to Dunmere.",
                "No fee for refusal, abandonment or late return.",
            ]
            if c.parcel_end:
                details[1:] = [
                    due if c.paid else "Closed without payment.",
                    "False Weights   /   Greyford contract desk",
                    "Receipt leads to the guild." if c.paid else "A market rumour takes time to spread.",
                    "Compare two ledgers." if lead(c.roll, t.hour) else "Check again later.",
                ]
                if c.investigation.branch:
                    details = [details[1], *contact_report(c, t.hour)]
            for i, line in enumerate(details):
                y = 450 + i * 24 if p == "journal" else 402 + i * 33
                text(s, line, 804, y, 18, GOLD if not i else PAPER)
        if c.deadline is not None and not c.paid and p == "town" and len(self.options()) < 6:
            text(
                s,
                "The Sealed Roll   /   "
                + (f"{c.deadline - t.hour}h left" if t.hour <= c.deadline else "Overdue"),
                804,
                531,
                19,
                GOLD,
            )
        text(
            s,
            self.notice
            or (
                "1-9   /   View report     Travel paused"
                if p in REPORT_PAGES
                else "Number   Open service     /     Esc   Leave"
                if p == "town"
                else "Up / Down   Choose      Enter   Select"
            ),
            804,
            580,
            19,
            GOLD,
        )
        back = "Leave town   [Esc]" if p == "town" else "Back   [Esc]"
        if p in REPORT_PAGES:
            back = "Close journal   [Esc]"
        if self.road and p == "market":
            back = "Return to road   [Esc]"
        button(s, BACK, back)
