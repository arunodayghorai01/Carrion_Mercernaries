//! Desktop data adapters. No mixer, filesystem or display handles enter the simulation.
use std::fmt::Write;

pub fn tone(hz: i32, rate: usize) -> String {
    let frames = rate / 7;
    let mut pcm = String::with_capacity(frames * 4);
    for i in 0..frames {
        let t = i as f64;
        let envelope = (1.0 - t / frames as f64).powi(2);
        let phase =
            std::f64::consts::TAU * hz as f64 * t / rate as f64 * (1.0 - 0.35 * t / frames as f64);
        let [lo, hi] = ((5600.0 * envelope * phase.sin()) as i16).to_le_bytes();
        write!(pcm, "{lo:02x}{hi:02x}").unwrap();
    }
    pcm
}

const ACTIONS: [&str; 7] = [
    "move_mode",
    "strike",
    "skill",
    "guard",
    "wait",
    "wall",
    "rest",
];

pub fn settings(input: &str) -> Option<String> {
    let mut fields = input.split_whitespace().skip(1);
    let muted = fields.next()?.parse::<bool>().ok()?;
    let speed = fields.next()?.parse::<u8>().ok()?;
    let embers = fields.next()?.parse::<bool>().ok()?;
    if !matches!(speed, 1 | 2 | 4) {
        return None;
    }
    let mut keys = Vec::new();
    let mut seen = std::collections::BTreeSet::new();
    for name in ACTIONS {
        let key = fields.next()?.parse::<u8>().ok()?;
        if !b" aeghijkostuwxyz".contains(&key) || !seen.insert(key) {
            return None;
        }
        keys.push(format!(r#""{name}":{key}"#));
    }
    if fields.next().is_some() {
        return None;
    }
    let bindings = keys.join(",");
    Some(format!(
        r#"{{"muted":{muted},"speed":{speed},"embers":{embers},"keys":{{{bindings}}}}}"#
    ))
}

pub fn point((x, y): super::Cell, height: i32) -> super::Cell {
    (
        173 + 108 * x + 54 * y.rem_euclid(2),
        270 + 60 * y - 19 * height,
    )
}

pub fn pick(board: &super::Board, x: f64, y: f64) -> Option<super::Cell> {
    // Test foreground caps first, including the visible sides down to the foundation.
    let row = ((y - 270.0) / 60.0).round_ties_even() as i32;
    if !(-1..=16).contains(&row) {
        return None;
    }
    for j in ((row - 1).max(0)..=(row + 1).min(15)).rev() {
        let i = ((x - 173.0 - 54.0 * f64::from(j % 2)) / 108.0).round_ties_even() as i32;
        if let Some(tile) = board.tiles.get(&(i, j)) {
            let (a, b) = point((i, j), tile.height);
            let dx = (x - f64::from(a)).abs();
            let reach = 40.0 - dx * 20.0 / 54.0;
            if dx <= 54.0 && f64::from(b) - reach <= y && y <= f64::from(270 + 60 * j + 36) + reach
            {
                return Some((i, j));
            }
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn invalid_bindings() {
        assert!(settings("settings false 1 true 120 97 115 103 32 119 116").is_some());
        assert!(settings("settings false 1 true 120 97 115 103 32 119 119").is_none());
        assert!(settings("settings false 3 true 120 97 115 103 32 119 116").is_none());
    }
}
