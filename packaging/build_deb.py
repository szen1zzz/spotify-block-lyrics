#!/usr/bin/env python3
"""Build an architecture independent Debian package without root access."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.3.0"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    if not shutil.which("dpkg-deb"):
        parser.error(
            "dpkg-deb is required. Install the dpkg package on a Debian compatible build system."
        )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir.resolve() / f"spotify-block-lyrics_{VERSION}-1_all.deb"
    with tempfile.TemporaryDirectory(prefix="spotify-block-lyrics-deb-") as folder:
        stage = Path(folder)
        stage.chmod(0o755)
        library = stage / "usr/lib/python3/dist-packages/spotify_block_lyrics"
        shutil.copytree(
            ROOT / "src/spotify_block_lyrics",
            library,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        binary = stage / "usr/bin/spotify-block-lyrics"
        binary.parent.mkdir(parents=True)
        binary.write_text(
            "#!/usr/bin/python3\nfrom spotify_block_lyrics.cli import main\nraise SystemExit(main())\n"
        )
        binary.chmod(0o755)
        desktop = stage / "usr/share/applications/spotify-block-lyrics.desktop"
        desktop.parent.mkdir(parents=True)
        desktop.write_text(
            "[Desktop Entry]\nType=Application\nName=Spotify Block Lyrics\nComment=Individual words in adaptive block lettering\nExec=spotify-block-lyrics --window\nIcon=utilities-terminal\nTerminal=false\nCategories=AudioVideo;Audio;\n"
        )
        docs = stage / "usr/share/doc/spotify-block-lyrics"
        docs.mkdir(parents=True)
        for name in ["README.md", "LICENSE", "CONTRIBUTORS.md"]:
            shutil.copyfile(ROOT / name, docs / name)
        control = stage / "DEBIAN/control"
        control.parent.mkdir()
        control.write_text(f"""Package: spotify-block-lyrics
Version: {VERSION}-1
Section: sound
Priority: optional
Architecture: all
Maintainer: szen1zzz <213203229+szen1zzz@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-pil (>= 10), playerctl, fontconfig, fonts-dejavu-core
Recommends: xterm
Homepage: https://github.com/szen1zzz/spotify-block-lyrics
Description: Individual Spotify lyrics words in terminal block lettering
 Displays timed text from LRCLIB synchronized with local Spotify playback.
 Word timing is estimated when only line timestamps are available.
""")
        subprocess.run(
            ["dpkg-deb", "--root-owner-group", "--build", str(stage), str(output)],
            check=True,
        )
    print(output)


if __name__ == "__main__":
    main()
