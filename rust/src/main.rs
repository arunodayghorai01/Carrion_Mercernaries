//! Private desktop worker. Reuse the last board until a replacement arrives.
mod combat;
mod desktop;
mod terrain;
use carrion_core::{Board, Cell, Ground, Object, Tile};
use std::io::{self, BufRead, Write};

fn cell(id: i32) -> Cell {
    assert!((0..320).contains(&id));
    (id / 16, id % 16)
}
fn id((x, y): Cell) -> i32 {
    x * 16 + y
}

fn main() -> io::Result<()> {
    let mut out = io::stdout().lock();
    let mut board = Board::default();
    for line in io::stdin().lock().lines() {
        let line = line?;
        let mut fields = line.split_whitespace();
        let op = fields.next().unwrap();
        if matches!(op, "attack" | "mitigate") {
            let mut arg = || fields.next().unwrap().parse::<i64>().unwrap();
            if op == "attack" {
                let (hit, raw) = combat::attack(arg(), arg(), arg(), arg(), arg(), arg());
                writeln!(out, "{hit} {raw}")?;
            } else {
                let (hp, wear, shield) =
                    combat::mitigate(arg(), arg(), arg(), arg(), arg(), arg(), arg() != 0);
                writeln!(out, "{hp} {wear} {shield}")?;
            }
            out.flush()?;
            continue;
        }
        if op == "value" || op == "report" {
            let mut arg = || fields.next().unwrap().parse::<i64>().unwrap();
            if op == "value" {
                writeln!(out, "{}", combat::value(std::array::from_fn(|_| arg())))?;
            } else {
                writeln!(out, "{}", combat::report(arg))?;
            }
            out.flush()?;
            continue;
        }
        if matches!(op, "initiative" | "targets" | "forecast") {
            let mut arg = || fields.next().unwrap().parse::<i64>().unwrap();
            match op {
                "initiative" => writeln!(out, "{}", combat::initiative(arg))?,
                "targets" => writeln!(out, "{}", combat::targets(arg))?,
                _ => {
                    let (hit, block, raw, prevented) =
                        combat::forecast(std::array::from_fn(|_| arg()));
                    writeln!(out, "{hit} {block} {raw} {prevented}")?;
                }
            }
            out.flush()?;
            continue;
        }
        if op == "tone" || op == "settings" {
            if op == "tone" {
                let hz = fields.next().unwrap().parse().unwrap();
                let rate = fields.next().unwrap().parse().unwrap();
                writeln!(out, "{}", desktop::tone(hz, rate))?;
            } else {
                writeln!(out, "{}", desktop::settings(&line).unwrap_or_default())?;
            }
            out.flush()?;
            continue;
        }
        if op == "generate" || op == "classic" {
            writeln!(
                out,
                "{}",
                (if op == "classic" {
                    terrain::classic(&line)
                } else {
                    terrain::generate(&line)
                })
                .unwrap_or_else(|| "more".into())
            )?;
            out.flush()?;
            continue;
        }
        if op == "vision" {
            let kind = fields.next().unwrap();
            let suit = fields.next().unwrap();
            writeln!(
                out,
                "{}",
                carrion_core::vision(kind, suit, fields.next() == Some("1"))
            )?;
            out.flush()?;
            continue;
        }
        let mut next = || fields.next().unwrap().parse::<i32>().unwrap();
        if op == "points" {
            let height = next();
            for i in 0..320 {
                let (x, y) = desktop::point(cell(i), height);
                write!(out, "{x},{y} ")?;
            }
            writeln!(out)?;
            out.flush()?;
            continue;
        }
        if op == "ray" {
            for (x, y) in carrion_core::ray((next(), next()), (next(), next())) {
                write!(out, "{x},{y} ")?;
            }
            writeln!(out)?;
            out.flush()?;
            continue;
        }
        let start = cell(next());
        let limit = next();
        if next() != 0 {
            board = Board::default();
            for tile in board.tiles.values_mut() {
                let ground = [
                    Ground::Grass,
                    Ground::Woods,
                    Ground::Ridge,
                    Ground::Water,
                    Ground::Mud,
                    Ground::Rock,
                ][next() as usize];
                let object = [
                    Object::Empty,
                    Object::Tree,
                    Object::House,
                    Object::Cart,
                    Object::Rock,
                    Object::Shrub,
                    Object::Wreck,
                ][next() as usize];
                *tile = Tile {
                    ground,
                    object,
                    height: next(),
                    road: next() != 0,
                };
            }
            for _ in 0..next() {
                board.fence(cell(next()), cell(next()));
            }
        }
        match op {
            "pick" => {
                let x = fields.next().unwrap().parse().unwrap();
                let y = fields.next().unwrap().parse().unwrap();
                if let Some(p) = desktop::pick(&board, x, y) {
                    write!(out, "{}", id(p))?;
                }
            }
            "clear" => {
                let melee = next() != 0;
                let units = (0..next()).map(|_| cell(next())).collect();
                write!(
                    out,
                    "{}",
                    board.clear(start, cell(limit), &units, melee) as u8
                )?;
            }
            "cover" => {
                use carrion_core::Cover;
                match board.cover(start, cell(limit)) {
                    Cover::None => (),
                    Cover::Fence(n) => write!(out, "Fence {n}")?,
                    Cover::Wreck(n) => write!(out, "Wreck {n}")?,
                }
            }
            "sight" => {
                for p in board.sight(start, limit) {
                    write!(out, "{} ", id(p))?;
                }
            }
            "routes" => {
                let stamina = next();
                let wall = next() != 0;
                let excluded = (0..next()).map(|_| cell(next())).collect();
                for (p, path) in board.ordered_routes(start, &excluded, limit, stamina, wall) {
                    write!(out, "{}", id(p))?;
                    for q in path {
                        write!(out, ",{}", id(q))?;
                    }
                    write!(out, " ")?;
                }
            }
            _ => panic!("unknown operation"),
        }
        writeln!(out)?;
        out.flush()?;
    }
    Ok(())
}
