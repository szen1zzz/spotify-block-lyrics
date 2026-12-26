"""Terminal color presets and application scoped preferences."""

import curses
import json
import re
from pathlib import Path

PRESETS = [
    ("White", "#e6e6e6"),
    ("Silver", "#a8b0bb"),
    ("Ice blue", "#8fc7ff"),
    ("Mint", "#91d6ac"),
    ("Amber", "#eab96a"),
    ("Rose", "#e6a1ac"),
    ("Violet", "#b8a2e3"),
    ("Red", "#ef7777"),
]
DEFAULT = PRESETS[0][1]


def valid_color(value):
    return (
        isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None
    )


def load_color():
    try:
        value = json.loads(
            (Path.home() / ".config/spotify-block-lyrics/appearance.json").read_text()
        ).get("foreground")
        return value.lower() if valid_color(value) else DEFAULT
    except (OSError, ValueError, TypeError, AttributeError):
        return DEFAULT


def save_color(value):
    if not valid_color(value):
        raise ValueError("A color must use the #RRGGBB format.")
    path = Path.home() / ".config/spotify-block-lyrics/appearance.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        json.dump({"foreground": value.lower()}, handle)
        handle.write("\n")
    temporary.replace(path)


def terminal_index(value, colors):
    rgb = tuple(int(value[index : index + 2], 16) for index in [1, 3, 5])
    basic = [
        (0, 0, 0),
        (205, 0, 0),
        (0, 205, 0),
        (205, 205, 0),
        (0, 0, 238),
        (205, 0, 205),
        (0, 205, 205),
        (229, 229, 229),
    ]
    if colors >= 256:
        levels = [0, 95, 135, 175, 215, 255]
        entries = [
            (16 + 36 * r + 6 * g + b, (levels[r], levels[g], levels[b]))
            for r in range(6)
            for g in range(6)
            for b in range(6)
        ]
        entries += [(232 + i, (8 + 10 * i,) * 3) for i in range(24)]
    else:
        entries = list(enumerate(basic[: min(colors, 8)]))
    if not entries:
        return 0
    return min(
        entries, key=lambda item: sum((a - b) ** 2 for a, b in zip(rgb, item[1]))
    )[0]


def color_attribute(value):
    attribute = curses.A_BOLD
    try:
        if curses.has_colors():
            curses.init_pair(1, terminal_index(value, curses.COLORS), -1)
            attribute |= curses.color_pair(1)
    except curses.error:
        pass
    return attribute


class ColorMenu:
    def __init__(self):
        self.active = False
        self.selection = 0
        self.custom = None

    def handle(self, key):
        if self.custom is not None:
            if key == 27:
                self.custom = None
            elif key in [10, 13, curses.KEY_ENTER]:
                value = "#" + self.custom.lstrip("#")
                if valid_color(value):
                    self.active = False
                    self.custom = None
                    return value.lower()
            elif key in [8, 127, curses.KEY_BACKSPACE]:
                self.custom = self.custom[:-1]
            elif (
                0 <= key < 128
                and chr(key) in "0123456789abcdefABCDEF#"
                and len(self.custom) < 7
            ):
                self.custom += chr(key)
            return None
        if key in [27, ord("c"), ord("C")]:
            self.active = False
        elif key in [curses.KEY_UP, ord("k"), ord("w"), ord("W")]:
            self.selection = (self.selection - 1) % (len(PRESETS) + 1)
        elif key in [curses.KEY_DOWN, ord("j"), ord("s"), ord("S")]:
            self.selection = (self.selection + 1) % (len(PRESETS) + 1)
        elif key in [10, 13, curses.KEY_ENTER]:
            if self.selection == len(PRESETS):
                self.custom = ""
            else:
                self.active = False
                return PRESETS[self.selection][1]
        return None

    def draw(self, screen):
        screen.erase()
        height, width = screen.getmaxyx()
        lines = ["LYRICS COLOR", ""]
        if self.custom is not None:
            lines += [
                "Custom RGB: " + self.custom,
                "",
                "Enter: apply   Escape: back",
                "Terminal colors may approximate RGB.",
            ]
        else:
            lines += [
                ("> " if i == self.selection else "  ") + name
                for i, (name, _) in enumerate(PRESETS + [("Custom RGB", "")])
            ]
            lines += ["", "W / S or arrows: select   Enter: apply", "Escape: return"]
        top = max(0, (height - len(lines)) // 2)
        left = max(0, (width - min(42, width)) // 2)
        for index, line in enumerate(lines):
            if top + index >= height - 1:
                break
            attribute = curses.A_REVERSE if line.startswith("> ") else curses.A_NORMAL
            try:
                screen.addnstr(
                    top + index, left, line, max(0, width - left - 1), attribute
                )
            except curses.error:
                pass
        screen.refresh()
