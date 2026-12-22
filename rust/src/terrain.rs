//! Terrain version 1. Consume high bits from the host's seeded MT19937 words.
use super::{id, Board, Cell, Ground, Object};
use carrion_core::distance;
use std::fmt::Write;

struct Tape<'a>(std::str::SplitWhitespace<'a>);
impl Tape<'_> {
    fn below(&mut self, n: usize) -> Option<usize> {
        loop {
            let word = self.0.next()?.parse::<u32>().ok()?;
            let i = (word >> (32 - n.ilog2() - 1)) as usize;
            if i < n {
                return Some(i);
            }
        }
    }
    fn point(&mut self) -> Option<Cell> {
        Some((self.below(20)? as i32, self.below(16)? as i32))
    }
    fn shuffle(&mut self, cells: &mut [Cell]) -> Option<()> {
        for i in (1..cells.len()).rev() {
            cells.swap(i, self.below(i + 1)?);
        }
        Some(())
    }
}

#[derive(Default)]
struct Field {
    board: Board,
    placements: Vec<(Cell, Cell)>,
    fences: Vec<(Cell, Cell)>,
}
impl Field {
    fn place(&mut self, kind: Object, (x, y): Cell, w: i32, h: i32) {
        for i in x..x + w {
            for j in y..y + h {
                let p = (i, j);
                let t = self.board.tiles.get_mut(&p).unwrap();
                assert!(!t.road && matches!(t.object, Object::Empty));
                if w > 1 {
                    t.height = 0;
                    t.ground = Ground::Grass;
                }
                if !matches!(kind, Object::Wreck | Object::Shrub) {
                    t.ground = Ground::Rock;
                }
                t.object = kind;
                self.placements.push((p, (x, y)));
            }
        }
    }
    fn structures(&mut self, k: usize, y: i32) {
        self.place(Object::Cart, (6, y - 1), 2, 1);
        self.place(Object::Wreck, (12, y + 1), 2, 1);
        match k {
            0 => self.place(Object::House, (11, y - 4), 3, 2),
            3 => {
                for x in [4, 8, 11, 15] {
                    for row in [y - 4, y + 2] {
                        self.place(Object::House, (x, row), 2, 2)
                    }
                }
            }
            4 => {
                self.place(Object::House, (6, y - 4), 3, 2);
                self.place(Object::House, (12, y + 3), 3, 2);
            }
            _ => unreachable!(),
        }
        for &x in if k == 4 {
            &[5, 8, 11, 14][..]
        } else {
            &[8, 14][..]
        } {
            for row in y - 4..=y + 4 {
                let a = (x, row);
                for j in row - 1..=row + 1 {
                    let b = (x + 1, j);
                    if distance(a, b) == 1
                        && [a, b].iter().all(|p| {
                            let t = self.board.tiles[p];
                            p.1 != y && p.1 != y + 2 && !t.road && !matches!(t.ground, Ground::Rock)
                        })
                    {
                        self.fences.push((a, b));
                        self.board.fence(a, b);
                    }
                }
            }
        }
    }
    fn encode(&self, deploy: &mut Tape) -> Option<String> {
        let free = self
            .board
            .tiles
            .values()
            .filter(|t| !matches!(t.ground, Ground::Rock))
            .count();
        if self
            .board
            .routes((0, 0), &Default::default(), 9999, 0, false)
            .len()
            != free
        {
            return Some("retry".into());
        }
        let mut out = String::new();
        for t in self.board.tiles.values() {
            write!(out, "{}:{}:{} ", t.ground as u8, t.height, t.road as u8).unwrap();
        }
        write!(out, "{} ", self.placements.len()).unwrap();
        for &(p, a) in &self.placements {
            write!(
                out,
                "{}:{}:{} ",
                id(p),
                id(a),
                self.board.tiles[&p].object as u8
            )
            .unwrap();
        }
        write!(out, "{} ", self.fences.len()).unwrap();
        for &(a, b) in &self.fences {
            write!(out, "{}:{} ", id(a), id(b)).unwrap();
        }
        for x in [1, 15] {
            let mut zone: Vec<_> = self
                .board
                .tiles
                .iter()
                .filter_map(|(&p, t)| {
                    ((x..x + 4).contains(&p.0)
                        && (3..=12).contains(&p.1)
                        && matches!(t.object, Object::Empty)
                        && !matches!(t.ground, Ground::Water))
                    .then_some(p)
                })
                .collect();
            if zone.len() < 8 {
                return Some("retry".into());
            }
            for _ in 0..8 {
                let i = deploy.below(zone.len())?;
                write!(out, "{} ", id(zone.swap_remove(i))).unwrap();
            }
        }
        Some(out)
    }
}

pub fn generate(input: &str) -> Option<String> {
    let (terrain, deployment) = input.split_once(" | ")?;
    let mut rng = Tape(terrain.split_whitespace());
    rng.0.next()?;
    let k: usize = rng.0.next()?.parse().ok()?;
    let fallback = rng.0.next()? == "1";
    let mut f = Field::default();
    let y = 6 + rng.below(4)? as i32;
    for (&p, t) in &mut f.board.tiles {
        t.road = (k != 1 && p.1 == y) || (k >= 3 && p.0 == 10);
    }
    for _ in 0..6 {
        let center = rng.point()?;
        for (&p, t) in &mut f.board.tiles {
            if !t.road && distance(p, center) <= 1 {
                t.height = 1;
            }
        }
    }
    for _ in 0..8 {
        let t = f.board.tiles.get_mut(&rng.point()?)?;
        if !t.road && t.height == 0 {
            if rng.below(2)? == 0 {
                t.ground = Ground::Water;
                t.height = -1;
            } else {
                t.ground = Ground::Mud;
            }
        }
    }
    if matches!(k, 0 | 3 | 4) {
        f.structures(k, y);
    }
    let mut cells: Vec<_> = f
        .board
        .tiles
        .iter()
        .filter_map(|(&p, t)| {
            (!t.road
                && matches!(t.object, Object::Empty)
                && matches!(t.ground, Ground::Grass)
                && (1..19).contains(&p.0)
                && (1..15).contains(&p.1)
                && p.1 != y)
                .then_some(p)
        })
        .collect();
    rng.shuffle(&mut cells)?;
    if fallback {
        f.fences.clear();
        let mut board = Board::default();
        board.tiles = f.board.tiles;
        f.board = board;
        f.place(Object::Tree, cells.pop()?, 1, 1);
    } else {
        let centers = cells[..if k == 2 { 12 } else { 5 }].to_vec();
        cells.sort_by_cached_key(|&p| centers.iter().map(|&c| distance(p, c)).min().unwrap());
        for p in cells.drain(..[19, 8, 64, 10, 12][k]) {
            f.place(Object::Tree, p, 1, 1);
        }
        rng.shuffle(&mut cells)?;
        for _ in 0..5 {
            f.place(Object::Rock, cells.pop()?, 1, 1);
        }
    }
    for _ in 0..22 {
        f.place(Object::Shrub, cells.pop()?, 1, 1);
    }
    f.encode(&mut Tape(deployment.split_whitespace()))
}

/// Classic weighted terrain uses the host's 53-bit random() construction.
pub fn classic(input: &str) -> Option<String> {
    let mut rng = Tape(input.split_whitespace());
    rng.0.next()?;
    for attempt in 0..=12 {
        let mut board = Board::default();
        if attempt < 12 {
            for tile in board.tiles.values_mut() {
                let a = rng.0.next()?.parse::<u32>().ok()? >> 5;
                let b = rng.0.next()?.parse::<u32>().ok()? >> 6;
                let roll = (a as f64 * 67108864.0 + b as f64) / 9007199254740992.0 * 100.0;
                tile.ground = match roll as u32 {
                    0..=58 => Ground::Grass,
                    59..=70 => Ground::Woods,
                    71..=77 => Ground::Mud,
                    78..=86 => Ground::Ridge,
                    87..=91 => Ground::Water,
                    _ => Ground::Rock,
                };
            }
        }
        let free: Vec<_> = board
            .tiles
            .iter()
            .filter_map(|(&p, t)| (!matches!(t.ground, Ground::Rock)).then_some(p))
            .collect();
        if free.is_empty()
            || board
                .routes(free[0], &Default::default(), 9999, 0, false)
                .len()
                != free.len()
        {
            continue;
        }
        let mut zones = [3, 14].map(|x| {
            free.iter()
                .copied()
                .filter(|p| (x..x + 3).contains(&p.0) && (4..=11).contains(&p.1))
                .collect::<Vec<_>>()
        });
        if zones.iter().any(|z| z.len() < 8) {
            continue;
        }
        let mut result = String::new();
        for tile in board.tiles.values() {
            write!(result, "{} ", tile.ground as u8).unwrap();
        }
        for (zone, n) in zones.iter_mut().zip([6, 8]) {
            for _ in 0..n {
                let i = rng.below(zone.len())?;
                write!(result, "{} ", id(zone.swap_remove(i))).unwrap();
            }
        }
        return Some(result);
    }
    unreachable!()
}
