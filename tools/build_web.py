"""Stage runtime files in isolation, then build a static Pygbag site."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def stage(target: Path) -> None:
    files = [
        "main.py",
        "tools/campaign_store.js",
        "data/fen_warden.json",
        "assets/ui/raven.png",
        "assets/characters/company-busts.png",
        "assets/characters/recruits.png",
        "assets/characters/weapons.png",
        "assets/environment/battlefield.png",
        "assets/icons/skills.png",
        "assets/environment/models/anchors.json",
    ]
    sources = [ROOT / name for name in files]
    sources.extend((ROOT / "assets/audio/combat").glob("*.wav"))
    sources.extend((ROOT / "assets/environment/models").glob("*.png"))
    sources.extend((ROOT / "src/carrion").rglob("*.py"))
    for source in sources:
        dest = target / source.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        app = Path(tmp) / "carrion"
        stage(app)
        # The combat mixer loads the original PCM WAV files by name.
        command = [sys.executable, "-m", "pygbag", "--no_opt", "--disable-sound-format-error"]
        if not args.serve:
            command.append("--build")
        subprocess.run([*command, app.name], cwd=tmp, check=True)
        if not args.serve:
            site = app / "build/web"
            if not (site / "index.html").is_file():
                raise SystemExit("Pygbag did not produce index.html")
            output = ROOT / "dist"
            output.mkdir(exist_ok=True)
            print(shutil.make_archive(str(output / "carrion-web"), "zip", site))


if __name__ == "__main__":
    main()
