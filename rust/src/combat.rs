//! Integer combat rules. Apply rounding once at each boundary used by the replay format.
pub fn attack(
    source: i64,
    target: i64,
    base: i64,
    guard: i64,
    height: i64,
    percent: i64,
) -> (i64, i64) {
    let woods = i64::from(target == 1);
    let chance = 85 + 10 * height.signum()
        - match source {
            4 => 5,
            3 => 10,
            _ => 0,
        }
        - 15 * woods;
    let raw = (base * percent * if height > 0 { 3 } else { 2 } + 100).div_euclid(200);
    (chance, (raw - woods - 3 * guard).max(0))
}

pub fn mitigate(
    raw: i64,
    resistance: i64,
    penetration: i64,
    durability: i64,
    remaining: i64,
    shield: i64,
    blunt: bool,
) -> (i64, i64, i64) {
    let stopped = raw.min(shield);
    let force = raw - stopped;
    if force == 0 || remaining == 0 {
        return (force, 0, stopped);
    }
    let reduction = resistance * (100 - penetration) * (durability + remaining);
    let scale = 20000 * durability;
    let absorbed = (force - 1)
        .min(remaining)
        .min((force * reduction + scale / 2) / scale);
    (
        force - absorbed,
        remaining.min(force * if blunt { 2 } else { 1 }),
        stopped,
    )
}

/// Expected tactical value, including kills, wear and disrupted formations.
pub fn value(
    [hit, block, hp, wear, blocked_hp, blocked_wear, health, morale, disrupt]: [i64; 9],
) -> f64 {
    let mut result = 0.0;
    for (damage, loss, chance) in [(hp, wear, 100 - block), (blocked_hp, blocked_wear, block)] {
        let mut utility = 0.2 * loss as f64;
        if damage != 0 {
            utility += health.min(damage) as f64;
            if damage >= health {
                utility += 5.0;
            } else {
                utility += morale as f64 / 10.0;
                utility += disrupt as f64;
            }
        }
        result += utility * chance as f64 * hit as f64 / 10000.0;
    }
    result
}

/// Keep names and translated labels on the host. Credit hits by deployment index.
pub fn report(mut arg: impl FnMut() -> i64) -> String {
    use std::fmt::Write;
    let round = arg();
    let count = arg() as usize;
    let mut rows = Vec::new();
    let mut survivors = std::collections::BTreeSet::new();
    for _ in 0..count {
        let (side, hp, lost, fled, routed) = (arg(), arg(), arg(), arg(), arg());
        let status = if hp == 0 {
            1
        } else if lost != 0 {
            2
        } else {
            survivors.insert(side);
            0
        };
        let condition = if fled != 0 {
            1
        } else if lost != 0 {
            2
        } else if routed != 0 && hp != 0 {
            3
        } else {
            0
        };
        rows.push((status, condition, 0_i64, 0_i64, -1_i64));
    }
    for i in 0..arg() {
        let (source, victim, damage, fatal) = (arg(), arg(), arg(), arg());
        if fatal != 0 {
            rows[victim as usize].4 = i;
        }
        if source >= 0 {
            let row = &mut rows[source as usize];
            row.2 += damage;
            row.3 += fatal;
        }
    }
    let outcome = if round > 100 || survivors.len() != 1 {
        "Draw"
    } else if survivors.contains(&0) {
        "Victory"
    } else {
        "Defeat"
    };
    let mut result = format!("{} {}", outcome, round.min(100));
    for (status, condition, damage, kills, fatal) in rows {
        write!(result, " {status},{condition},{damage},{kills},{fatal}").unwrap();
    }
    result
}

/// Rank by base threat first so cover ties retain the original stable ordering.
pub fn targets(mut arg: impl FnMut() -> i64) -> String {
    let mut rows = Vec::new();
    for _ in 0..arg() {
        let (id, hp, armour, distance, morale) = (arg(), arg(), arg(), arg(), arg());
        let (tired, focus, bow, cover) = (arg(), arg(), arg(), arg());
        let score = 2 * hp + armour.div_euclid(5) + 2 * distance + morale.div_euclid(20)
            - 4 * tired
            - 5 * focus
            - 4 * bow;
        rows.push((score + cover / 5, score, id));
    }
    rows.sort_by_key(|&(adjusted, base, _)| (adjusted, base));
    rows.iter()
        .map(|row| row.2.to_string())
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn initiative(mut arg: impl FnMut() -> i64) -> String {
    let mut rows = Vec::new();
    for _ in 0..arg() {
        let (id, resolve, penalty, morale, roll, stamina) =
            (arg(), arg(), arg(), arg(), arg(), arg());
        let score = resolve - penalty + (morale - 75).div_euclid(5) + roll;
        rows.push((score, stamina, id));
    }
    rows.sort_by_key(|&(score, stamina, _)| std::cmp::Reverse((score, stamina)));
    rows.iter()
        .map(|(score, _, id)| format!("{id},{score}"))
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn forecast(
    [hit, raw, morale, aim, damage, block, angle, melee, cover]: [i64; 9],
) -> (i64, i64, i64, i64) {
    let hit = ((hit + morale).clamp(0, 100) - aim).max(0);
    let raw = (raw * (100 - damage) + 50) / 100;
    let block = if raw == 0 || angle == 2 {
        0
    } else if angle == 1 {
        block / 2
    } else {
        block
    };
    let hit = (hit + melee).min(100);
    let prevented = hit.min(cover);
    (hit - prevented, block, raw, prevented)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn height_woods_and_guard() {
        assert_eq!(attack(3, 1, 7, 1, 1, 100), (70, 7));
        assert_eq!(attack(4, 0, 2, 1, -1, 100), (70, 0));
    }
    #[test]
    fn shield_and_wear() {
        assert_eq!(mitigate(7, 50, 0, 20, 20, 3, true), (2, 8, 3));
        assert_eq!(mitigate(4, 50, 0, 20, 20, 5, false), (0, 0, 4));
    }
}
