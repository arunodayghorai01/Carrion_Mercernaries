use carrion_core::{ray, vision, Board, Cells, Cover, Ground, Object};
use std::fmt::Write;
use std::process::Command;

#[test]
fn compare_python() {
    let python = std::env::var("CARRION_PYTHON").unwrap_or_else(|_| "python".into());
    let output = Command::new(python)
        .arg("reference.py")
        .env_remove("CARRION_RUST")
        .env("PYTHONPATH", "../src")
        .output()
        .expect("Set CARRION_PYTHON to the project Python executable");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let expected = String::from_utf8(output.stdout).unwrap();
    let mut board = Board::default();
    let tiles = &mut board.tiles;
    tiles.get_mut(&(4, 3)).unwrap().object = Object::Tree;
    tiles.get_mut(&(3, 4)).unwrap().object = Object::Shrub;
    tiles.get_mut(&(5, 4)).unwrap().object = Object::Wreck;
    tiles.get_mut(&(3, 4)).unwrap().height = 1;
    tiles.get_mut(&(2, 4)).unwrap().height = -1;
    tiles.get_mut(&(2, 4)).unwrap().ground = Ground::Water;
    tiles.get_mut(&(3, 3)).unwrap().road = true;
    tiles.get_mut(&(3, 2)).unwrap().road = true;
    board.fence((3, 3), (2, 3));
    let mut actual = String::new();
    for start in [(3, 3), (0, 0), (19, 15), (3, 4)] {
        for &target in board.tiles.keys() {
            writeln!(actual, "{:?}", ray(start, target)).unwrap();
        }
        writeln!(
            actual,
            "{:?}",
            board.sight(start, 7).into_iter().collect::<Vec<_>>()
        )
        .unwrap();
        for (budget, stamina, wall) in [(8, 14, false), (9999, 0, false), (8, 14, true)] {
            for (cell, path) in board.routes(start, &Cells::from([(4, 4)]), budget, stamina, wall) {
                writeln!(actual, "{:?} {:?}", cell, path).unwrap();
            }
        }
    }
    assert_eq!(actual.lines().count(), expected.lines().count());
    for (i, (a, b)) in actual.lines().zip(expected.lines()).enumerate() {
        assert_eq!(a, b, "reference line {}", i + 1);
    }
}

#[test]
fn cover_and_visibility() {
    let mut board = Board::default();
    board.fence((1, 0), (2, 0));
    assert_eq!(board.cover((0, 0), (2, 0)), Cover::Fence(10));
    assert!(!board.clear((0, 0), (2, 0), &Cells::new(), true));
    assert!(board.clear((0, 0), (2, 0), &Cells::new(), false));
    board.tiles.get_mut(&(2, 0)).unwrap().object = Object::Wreck;
    board.tiles.get_mut(&(0, 0)).unwrap().height = 1;
    assert_eq!(board.cover((0, 0), (2, 0)), Cover::Wreck(10));
    assert_eq!(vision("Archer", "Plate", false), 7);
}

#[test]
fn seeded_battle_reports() {
    let python = std::env::var("CARRION_PYTHON").unwrap_or_else(|_| "python".into());
    let status = Command::new(python)
        .arg("battles.py")
        .arg(env!("CARGO_BIN_EXE_carrion_core"))
        .env("PYTHONPATH", "../src")
        .env_remove("CARRION_RUST")
        .status()
        .expect("Set CARRION_PYTHON to the project Python executable");
    assert!(status.success(), "seeded battle comparison failed");
}
