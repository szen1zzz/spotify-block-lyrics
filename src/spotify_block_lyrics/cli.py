"""Command line entry point and normal terminal window launcher."""

import argparse
import curses
import locale
import os
import shutil
import sys

from . import __version__, renderer


def terminal_command(command):
    """Return a normal window command without changing desktop configuration."""
    choices = [
        (
            "urxvt",
            [
                "-title",
                "Spotify Block Lyrics",
                "-geometry",
                "110x32",
                "+sb",
                "-bg",
                "#090909",
                "-fg",
                "#eeeeee",
                "-fn",
                "xft:Noto Sans Mono:size=10",
                "-e",
            ],
        ),
        ("kitty", ["--title", "Spotify Block Lyrics", "--"]),
        ("alacritty", ["--title", "Spotify Block Lyrics", "-e"]),
        ("konsole", ["--separate", "-e"]),
        (
            "xterm",
            [
                "-title",
                "Spotify Block Lyrics",
                "-bg",
                "#090909",
                "-fg",
                "#eeeeee",
                "-e",
            ],
        ),
    ]
    for binary, options in choices:
        path = shutil.which(binary)
        if path:
            return [path, *options, *command]
    raise RuntimeError(
        "No supported terminal found. Run this command inside an existing terminal."
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Display Spotify lyrics as individual words in block lettering."
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--window", action="store_true", help="Open a normal resizable terminal window."
    )
    args = parser.parse_args(argv)
    if args.window or not (sys.stdin.isatty() and sys.stdout.isatty()):
        try:
            command = terminal_command([sys.executable, "-m", "spotify_block_lyrics"])
            os.execv(command[0], command)
        except (OSError, RuntimeError) as error:
            print(str(error), file=sys.stderr)
            return 1
    if not shutil.which("playerctl"):
        print(
            "playerctl is required. Install it through your Linux package manager.",
            file=sys.stderr,
        )
        return 1
    try:
        locale.setlocale(locale.LC_ALL, "")
        curses.wrapper(renderer.main)
    except KeyboardInterrupt:
        return 0
    except (curses.error, locale.Error) as error:
        print(
            "A terminal with UTF 8 support is required: " + str(error), file=sys.stderr
        )
        return 1
    return 0
