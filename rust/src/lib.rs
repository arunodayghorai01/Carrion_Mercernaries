use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, BinaryHeap};

pub type Cell = (i32, i32);
pub type Cells = BTreeSet<Cell>;

pub fn vision(kind: &str, suit: &str, custom: bool) -> i32 {
    let base = match kind {
        "Peasant" | "Axeman" => 6,
        "Archer" => 9,
        "Swordsman" | "Spearman" => 7,
        _ if custom => 8,
        _ => 7,
    };
    base + match suit {
        "Unarmoured" => 1,
        "Chainmail" | "Brigandine" => -1,
        "Plate" => -2,
        _ => 0,
    }
}

fn cube((col, row): Cell) -> [i32; 3] {
    let x = col - row.div_euclid(2);
    [x, row, -x - row]
}

pub fn distance(a: Cell, b: Cell) -> i32 {
    cube(a)
        .into_iter()
        .zip(cube(b))
        .map(|(x, y)| (x - y).abs())
        .max()
        .unwrap()
}

pub fn ray(a: Cell, b: Cell) -> Vec<Cell> {
    if b < a {
        return ray(b, a).into_iter().rev().collect();
    }
    if a == b {
        return vec![a];
    }
    let n = distance(a, b);
    let (start, end) = (cube(a), cube(b));
    (0..=n)
        .map(|k| {
            let mut r = [0; 3];
            let mut axis = 0;
            let mut error = -1;
            for j in 0..3 {
                let v = start[j] * (n - k) + end[j] * k;
                r[j] = (2 * v + n).div_euclid(2 * n);
                // Keep the first axis on ties, matching Python's max.
                let delta = (r[j] * n - v).abs();
                if delta > error {
                    axis = j;
                    error = delta;
                }
            }
            let sum: i32 = r.iter().sum();
            r[axis] -= sum;
            (r[0] + r[1].div_euclid(2), r[1])
        })
        .collect()
}

#[derive(Clone, Copy, Default)]
pub enum Ground {
    #[default]
    Grass,
    Woods,
    Ridge,
    Water,
    Mud,
    Rock,
}

#[derive(Clone, Copy, Default)]
pub enum Object {
    #[default]
    Empty,
    Tree,
    House,
    Cart,
    Rock,
    Shrub,
    Wreck,
}

#[derive(Clone, Copy, Default)]
pub struct Tile {
    pub ground: Ground,
    pub object: Object,
    pub height: i32,
    pub road: bool,
}

pub struct Board {
    pub tiles: BTreeMap<Cell, Tile>,
    fences: BTreeSet<(Cell, Cell)>,
}

impl Default for Board {
    fn default() -> Self {
        let tiles = (0..20)
            .flat_map(|x| (0..16).map(move |y| ((x, y), Tile::default())))
            .collect();
        Self {
            tiles,
            fences: BTreeSet::new(),
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub enum Cover {
    Fence(i32),
    Wreck(i32),
    None,
}

impl Board {
    pub fn fence(&mut self, a: Cell, b: Cell) {
        self.fences.insert((a.min(b), a.max(b)));
    }

    fn fenced(&self, a: Cell, b: Cell) -> bool {
        self.fences.contains(&(a.min(b), a.max(b)))
    }

    pub fn cover(&self, a: Cell, b: Cell) -> Cover {
        if a == b {
            return Cover::None;
        }
        let divisor = if self.tiles[&a].height > self.tiles[&b].height {
            2
        } else {
            1
        };
        if matches!(self.tiles[&b].object, Object::Wreck) {
            return Cover::Wreck(20 / divisor);
        }
        let line = ray(a, b);
        if self.fenced(line[line.len() - 2], b) {
            Cover::Fence(10 / divisor)
        } else {
            Cover::None
        }
    }

    pub fn clear(&self, a: Cell, b: Cell, units: &Cells, melee: bool) -> bool {
        let line = ray(a, b);
        if melee && line.windows(2).any(|w| self.fenced(w[0], w[1])) {
            return false;
        }
        let n = distance(a, b);
        for (i, p) in line
            .iter()
            .enumerate()
            .skip(1)
            .take(line.len().saturating_sub(2))
        {
            let Some(tile) = self.tiles.get(p) else {
                return false;
            };
            let top = tile.height
                + match tile.object {
                    Object::Tree | Object::House => 4,
                    Object::Cart | Object::Rock => 2,
                    _ => 0,
                };
            let i = i as i32;
            if units.contains(p)
                || top * n
                    >= (self.tiles[&a].height + 1) * (n - i) + (self.tiles[&b].height + 1) * i
            {
                return false;
            }
        }
        true
    }

    pub fn sight(&self, a: Cell, radius: i32) -> Cells {
        let empty = Cells::new();
        self.tiles
            .keys()
            .copied()
            .filter(|&b| distance(a, b) <= radius && self.clear(a, b, &empty, false))
            .collect()
    }

    /// Returns AP and stamina charged for a single adjacent move.
    pub fn step(&self, a: Cell, b: Cell) -> Option<(i32, i32)> {
        let from = self.tiles.get(&a)?;
        let to = self.tiles.get(&b)?;
        if distance(a, b) != 1 || self.fenced(a, b) {
            return None;
        }
        let (mut ap, mut stamina) = match to.ground {
            Ground::Grass => (2, 4),
            Ground::Ridge => (3, 4),
            Ground::Mud => (3, 8),
            Ground::Woods => (3, 6),
            Ground::Water => (4, 10),
            Ground::Rock => return None,
        };
        if from.road && to.road {
            (ap, stamina) = (1, 2);
        }
        let extra = match to.object {
            Object::Empty => 0,
            Object::Shrub => 1,
            Object::Wreck => 2,
            _ => return None,
        };
        ap += extra;
        stamina += 2 * extra;
        if to.height > from.height {
            return Some((2 * ap, 2 * stamina));
        }
        if to.height < from.height {
            stamina = (3 * stamina + 2) / 4;
        }
        Some((ap, stamina))
    }

    /// Exclusions combine occupied cells and optional known danger cells.
    pub fn routes(
        &self,
        start: Cell,
        excluded: &Cells,
        budget: i32,
        stamina: i32,
        wall: bool,
    ) -> BTreeMap<Cell, Vec<Cell>> {
        self.ordered_routes(start, excluded, budget, stamina, wall)
            .into_iter()
            .collect()
    }

    /// Match Python dictionary insertion order for tactical tie breaks.
    pub fn ordered_routes(
        &self,
        start: Cell,
        excluded: &Cells,
        budget: i32,
        stamina: i32,
        wall: bool,
    ) -> Vec<(Cell, Vec<Cell>)> {
        let mut order = vec![start];
        let mut paths = BTreeMap::from([(start, Vec::new())]);
        if wall {
            return vec![(start, Vec::new())];
        }
        let mut costs = BTreeMap::from([(start, 0)]);
        let mut queue = BinaryHeap::from([Reverse((0, start, 0))]);
        while let Some(Reverse((cost, p, spent))) = queue.pop() {
            if costs[&p] != cost {
                continue;
            }
            let (x, y) = p;
            for d in [-1, 1] {
                for q in [(x + d, y), (x, y + d), (x + 2 * (y % 2) - 1, y + d)] {
                    let Some((ap, sta)) = self.step(p, q) else {
                        continue;
                    };
                    let next = cost + ap;
                    if excluded.contains(&q)
                        || next > budget
                        || next >= *costs.get(&q).unwrap_or(&9999)
                        || (budget != 9999 && spent + sta > stamina)
                    {
                        continue;
                    }
                    let mut path = paths[&p].clone();
                    path.push(q);
                    if !paths.contains_key(&q) {
                        order.push(q);
                    }
                    paths.insert(q, path);
                    costs.insert(q, next);
                    queue.push(Reverse((next, q, spent + sta)));
                }
            }
        }
        order
            .into_iter()
            .map(|p| (p, paths.remove(&p).unwrap()))
            .collect()
    }
}
