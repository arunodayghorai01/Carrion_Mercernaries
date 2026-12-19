import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_profiles():
    profiles = list((ROOT / ".codex/agents").glob("*.toml"))
    assert len(profiles) == 14
    assert (ROOT / ".codex/agents/planner.toml") in profiles
    for path in profiles:
        profile = tomllib.loads(path.read_text(encoding="utf-8"))
        assert profile["name"] == path.stem
        assert profile["description"].strip()
        instructions = profile["developer_instructions"]
        scope = instructions.split("Primary scope: ")[1].splitlines()[0].removesuffix(".")
        for item in scope.split(", "):
            assert (ROOT / item).exists(), item
        assert path.name in (ROOT / "docs/TEAM.md").read_text(encoding="utf-8")


def test_project():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert config["project"]["name"] == "carrion-company"
    assert (ROOT / "src/carrion/__init__.py").exists()


def test_graphics(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    import pygame

    assert pygame.IS_CE
    pygame.display.init()
    try:
        assert pygame.display.set_mode((96, 96)).get_size() == (96, 96)
    finally:
        pygame.display.quit()
