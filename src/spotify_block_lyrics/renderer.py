"""One word at a time in solid block lettering, fitted to the terminal window."""

import bisect
import curses
import http.client
import json
import os
import queue
import re
import subprocess
import textwrap
import threading
import time
import unicodedata
import urllib.parse
from functools import lru_cache
from pathlib import Path

from . import __version__
from .appearance import ColorMenu, color_attribute, load_color, save_color

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "11001", "10101", "10011", "10011", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["00000"] * 7,
    "'": ["00100", "00100", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00100", "00100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
}
SYMBOLS = "█"
ANSI = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]")


def clean(text):
    text = (
        ANSI.sub("", text)
        .replace("ł", "l")
        .replace("Ł", "L")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("—", "-")
        .replace("–", "-")
    )
    text = unicodedata.normalize("NFKD", text)
    return " ".join(
        "".join(c for c in text if c.isprintable() and not unicodedata.combining(c))
        .upper()
        .split()
    )


def render(text, scale=1, wide=2, compact=False):
    rows = []
    height = 5 if compact else 7
    glyphs = []
    for char in text:
        glyph = FONT.get(char, FONT["?"])
        if compact:
            glyph = ["".join(glyph[y][x] for x in [0, 2, 4]) for y in [0, 1, 3, 5, 6]]
        glyphs.append(glyph)
    for y in range(height):
        bits = ("" if compact else "0").join(g[y] for g in glyphs)
        line = "".join(("█" if bit == "1" else " ") * (scale * wide) for bit in bits)
        rows.extend([line] * scale)
    return rows


@lru_cache(maxsize=1)
def detail_font_path():
    configured = os.environ.get("SPOTIFY_BLOCK_LYRICS_FONT")
    if configured and Path(configured).is_file():
        return configured
    for name in [
        "/usr/share/fonts/noto/NotoSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
    ]:
        if Path(name).is_file():
            return name
    try:
        result = subprocess.run(
            ["fc-match", "-f", "%{file}", "Noto Sans Mono:style=Bold"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if result.returncode == 0 and Path(result.stdout).is_file():
            return result.stdout
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


@lru_cache(maxsize=40)
def detail_font(size):
    return ImageFont.truetype(detail_font_path(), size)


@lru_cache(maxsize=192)
def detailed_layout(text, cols, rows):
    """Rasterize real bold letter contours, keeping pixels aligned and separated."""
    if ImageFont is None or not detail_font_path():
        return None
    usable_w = max(1, cols - 4)
    usable_h = max(1, rows - 4)
    candidates = []
    try:
        for size in range(9, 37):
            font = detail_font(size)
            box = font.getbbox(text)
            width = box[2] - box[0]
            height = box[3] - box[1]
            if width <= 0 or height <= 0:
                continue
            for wide in [1, 2]:
                if width * wide <= usable_w and height <= usable_h:
                    # Prefer square pixels without sacrificing too much letter detail.
                    candidates.append(
                        ((height * (wide**0.5), size, wide), font, box, wide)
                    )
        if not candidates:
            return None
        _, font, box, wide = max(candidates, key=lambda item: item[0])
        left, top, right, bottom = box
        image = Image.new("L", (right - left, bottom - top), 0)
        ImageDraw.Draw(image).text((-left, -top), text, font=font, fill=255)
        return tuple(
            "".join(
                ("█" if image.getpixel((x, y)) >= 112 else " ") * wide
                for x in range(image.width)
            )
            for y in range(image.height)
        )
    except (OSError, ValueError):
        return None


def layout(text, cols, rows):
    text = clean(text)
    if not text:
        return []
    detailed = detailed_layout(text, cols, rows)
    if detailed is not None:
        return list(detailed)
    usable_w = max(1, cols - 4)
    usable_h = max(1, rows - 4)
    # Prefer the readable 5x7 font whenever it fits; keep every row aligned.
    for compact in [False, True]:
        candidates = []
        glyph_w = 3 if compact else 5
        for scale in range(1, 9):
            for wide in [1, 2]:
                capacity = max(
                    1,
                    usable_w // (scale * wide) // glyph_w
                    if compact
                    else (usable_w // (scale * wide) + 1) // (glyph_w + 1),
                )
                if " " not in text and capacity < len(text):
                    continue
                chunks = textwrap.wrap(
                    text, width=capacity, break_long_words=True, break_on_hyphens=False
                )
                art = []
                for i, chunk in enumerate(chunks):
                    if i:
                        art.extend([""] * scale)
                    art.extend(render(chunk, scale, wide, compact))
                if len(art) <= usable_h and all(len(line) <= usable_w for line in art):
                    score = (
                        scale * scale * wide * (0.6 if compact else 1),
                        not compact,
                        wide,
                    )
                    candidates.append((score, art))
        if candidates:
            return max(candidates, key=lambda x: x[0])[1]
    # A bitmap needs a minimum number of cells; never switch to plain letters.
    return []


class LyricsHTTPError(Exception):
    """HTTP status and retry headers without a response file object."""

    def __init__(self, code, headers):
        super().__init__(f"Lyrics service HTTP {code}")
        self.code = code
        self.headers = headers


class Stream:
    """Poll local Spotify playback, fetch timed text once per track off the UI thread."""

    def __init__(self):
        self.queue = queue.Queue()
        self.stop = threading.Event()
        self.retry = threading.Event()
        self.cache = {}
        self.results = queue.Queue()
        self.loading = None
        self.last = None
        self.blocked_until = 0
        self.current_key = None
        self.offsets = {}
        self.offset_path = (
            Path.home() / ".config/spotify-block-lyrics/sync-offsets.json"
        )
        try:
            data = json.loads(self.offset_path.read_text())
            if isinstance(data, dict):
                self.offsets = {
                    k: float(v)
                    for k, v in data.items()
                    if isinstance(k, str)
                    and isinstance(v, (int, float))
                    and -10 <= v <= 10
                }
        except (OSError, ValueError, TypeError):
            pass

    def offset_key(self, key):
        return json.dumps(key[:3], ensure_ascii=False)

    def offset(self):
        return (
            self.offsets.get(self.offset_key(self.current_key), 0.0)
            if self.current_key
            else 0.0
        )

    def nudge(self, delta=None):
        if self.current_key:
            self.offsets[self.offset_key(self.current_key)] = (
                0.0
                if delta is None
                else round(max(-10, min(10, self.offset() + delta)), 2)
            )

    def publish(self, text, status):
        event = (text, status)
        if event != self.last:
            self.queue.put(event)
            self.last = event

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()

    def read_player(self):
        sep = "\x1f"
        fields = [
            "artist",
            "title",
            "album",
            "mpris:length",
            "position",
            "status",
            "mpris:trackid",
        ]
        result = subprocess.run(
            [
                "playerctl",
                "--player=spotify",
                "metadata",
                "--format",
                sep.join("{{" + x + "}}" for x in fields),
            ],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if result.returncode:
            error = result.stderr.lower()
            if "socket" in error or "dbus" in error or "bus" in error:
                raise RuntimeError(
                    "Cannot access desktop session bus; launch from your desktop terminal"
                )
            raise RuntimeError("Open Spotify desktop and play a track")
        values = result.stdout.rstrip("\n").split(sep)
        if len(values) != 7:
            raise RuntimeError("Spotify returned incomplete playback data")
        artist, title, album, length, position, status, _trackid = values
        if not title:
            raise RuntimeError("Waiting for Spotify track information")
        return (artist, title, album, length), float(position or 0) / 1000000, status

    def request(self, path, query=None):
        if not re.fullmatch(r"(?:get(?:/[0-9]+)?|v2/search)", path):
            raise ValueError("Unexpected lyrics API path")
        target = "/api/" + path
        if query:
            target += "?" + urllib.parse.urlencode(query)
        connection = http.client.HTTPSConnection("lrclib.net", timeout=10)
        try:
            connection.request(
                "GET",
                target,
                headers={
                    "User-Agent": f"SpotifyBlockLyrics/{__version__} (https://github.com/szen1zzz/spotify-block-lyrics)",
                    "Accept": "application/json",
                },
            )
            response = connection.getresponse()
            if response.status == 404:
                return None
            if response.status != 200:
                raise LyricsHTTPError(response.status, dict(response.getheaders()))
            payload = response.read(2_000_001)
            if len(payload) > 2_000_000:
                raise ValueError("Lyrics response exceeds the size limit")
            return json.loads(payload)
        finally:
            connection.close()

    def fetch(self, key):
        artist, title, album, length = key
        try:
            query = {"artist_name": artist, "track_name": title}
            if album:
                query["album_name"] = album
            duration = float(length or 0) / 1000000
            if 1 <= duration <= 3600:
                query["duration"] = str(round(duration, 3))
            record = self.request("get", query) or {}
            lines = parse_lrc(record.get("syncedLyrics") or "")
            if not lines:
                # Search metadata first: the timed entry may include featured artists in its title.
                self.stop.wait(0.25)
                primary = re.split(r"[,;]|\s+(?:feat\.?|ft\.?)\s+", artist, flags=re.I)[
                    0
                ].strip()
                records = (
                    self.request(
                        "v2/search",
                        {"artist_name": primary, "track_name": base_title(title)},
                    )
                    or []
                )
                match = choose_timed_record(records, key)
                if match is not None:
                    self.stop.wait(0.25)
                    record = self.request("get/" + str(int(match["id"]))) or {}
                    lines = parse_lrc(record.get("syncedLyrics") or "")
            if lines:
                words, estimated = word_timeline(lines, duration)
                status = "Estimated words" if estimated else "Word timestamps"
                self.results.put((key, words, status, 0))
            else:
                status = (
                    "Instrumental track"
                    if record.get("instrumental")
                    else "LRCLIB has no timed lyrics for this version; Spotify may have them"
                )
                self.results.put((key, [], status, 0))
        except LyricsHTTPError as error:
            if error.code == 429:
                try:
                    delay = max(60, float(error.headers.get("Retry-After", "60")))
                except ValueError:
                    delay = 60
                self.results.put(
                    (
                        key,
                        [],
                        "Lyrics service rate limit; waiting before retry",
                        time.monotonic() + delay + 2,
                    )
                )
            else:
                self.results.put((key, [], "Lyrics service HTTP " + str(error.code), 0))
        except Exception as error:
            self.results.put(
                (
                    key,
                    [],
                    "Lyrics connection failed: "
                    + type(error).__name__
                    + "; press R to retry",
                    0,
                )
            )

    def run(self):
        snapshot = None
        next_read = 0
        sample_at = 0
        while not self.stop.is_set():
            try:
                while True:
                    try:
                        key, lines, status, blocked = self.results.get_nowait()
                    except queue.Empty:
                        break
                    self.cache[key] = (lines, status)
                    self.blocked_until = max(self.blocked_until, blocked)
                    self.loading = None
                now = time.monotonic()
                if snapshot is None or now >= next_read:
                    snapshot = self.read_player()
                    sample_at = time.monotonic()
                    next_read = sample_at + 0.3
                key, position, playing = snapshot
                self.current_key = key
                if playing == "Playing":
                    position += time.monotonic() - sample_at
                position += self.offset()
                if self.retry.is_set():
                    self.retry.clear()
                    self.cache.pop(key, None)
                if key not in self.cache:
                    self.publish(
                        "",
                        "Fetching timed lyrics"
                        if time.monotonic() >= self.blocked_until
                        else "Lyrics rate limit; please wait",
                    )
                    if self.loading is None and time.monotonic() >= self.blocked_until:
                        self.loading = key
                        threading.Thread(
                            target=self.fetch, args=(key,), daemon=True
                        ).start()
                else:
                    lines, status = self.cache[key]
                    if lines:
                        index = (
                            bisect.bisect_right([item[0] for item in lines], position)
                            - 1
                        )
                        current = lines[index][1] if index >= 0 else ""
                        self.publish(
                            current,
                            ("Paused | " if playing != "Playing" else "") + status,
                        )
                    else:
                        self.publish("", status + " | R: retry")
            except (
                RuntimeError,
                ValueError,
                OSError,
                subprocess.TimeoutExpired,
            ) as error:
                snapshot = None
                next_read = time.monotonic() + 1
                self.publish("", str(error))
                self.stop.wait(0.8)
            self.stop.wait(0.04)

    def close(self):
        self.stop.set()
        if self.offsets:
            try:
                self.offset_path.parent.mkdir(parents=True, exist_ok=True)
                temporary = self.offset_path.with_name(
                    "sync-offsets." + str(os.getpid()) + ".tmp"
                )
                temporary.write_text(
                    json.dumps(self.offsets, ensure_ascii=False, indent=2) + "\n"
                )
                temporary.replace(self.offset_path)
            except OSError:
                pass


def base_title(title):
    # Remove guest credits only; keep live/remix/sped-up version labels distinct.
    title = re.sub(
        r"\s*[\[(]\s*(?:feat(?:uring)?\.?|ft\.?)\s+[^)\]]+[)\]]", "", title, flags=re.I
    )
    return re.sub(
        r"\s+-\s+(?:feat(?:uring)?\.?|ft\.?)\s+.*$", "", title, flags=re.I
    ).strip()


def match_text(value):
    return "".join(char for char in clean(value).casefold() if char.isalnum())


def choose_timed_record(records, key):
    artist, title, album, length = key
    artists = {
        match_text(artist),
        match_text(re.split(r"[,;]|\s+(?:feat\.?|ft\.?)\s+", artist, flags=re.I)[0]),
    }
    duration = float(length or 0) / 1000000
    candidates = []
    for record in records:
        if not record.get("hasSyncedLyrics"):
            continue
        if match_text(base_title(record.get("trackName", ""))) != match_text(
            base_title(title)
        ):
            continue
        candidate_artist = record.get("artistName", "")
        if match_text(candidate_artist) not in artists:
            continue
        try:
            delta = abs(float(record.get("duration") or 0) - duration)
        except (TypeError, ValueError):
            continue
        if duration > 0 and delta > 2:
            continue
        score = (match_text(record.get("albumName", "")) == match_text(album), -delta)
        candidates.append((score, record))
    return max(candidates, key=lambda item: item[0])[1] if candidates else None


def parse_lrc(text):
    timestamps = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\]")
    offset = re.search(r"\[offset:([+-]?\d+)\]", text, re.I)
    adjustment = int(offset.group(1)) / 1000 if offset else 0
    lines = []
    for line in text.splitlines():
        matches = list(timestamps.finditer(line))
        if not matches:
            continue
        words = line[matches[-1].end() :].strip()
        for match in matches:
            stamp = int(match[1]) * 60 + float(match[2]) + adjustment
            lines.append((stamp, words))
    return sorted(lines, key=lambda item: item[0])


def word_weight(word):
    """A text-only estimate: syllables and punctuation affect spoken duration."""
    letters = "".join(char for char in clean(word).casefold() if char.isalpha())
    syllables = len(re.findall(r"[aeiouy]+", letters))
    weight = max(0.65, syllables) + min(0.5, max(0, len(letters) - 5) * 0.05)
    if word.endswith((",", ";", ":")):
        weight += 0.25
    if word.endswith((".", "!", "?")):
        weight += 0.5
    return weight


def word_timeline(lines, duration):
    """Use explicit word tags when present; otherwise estimate within each timed line."""
    events = []
    estimated = False
    tag = re.compile(r"<(\d+):(\d+(?:\.\d+)?)>([^<]*)")
    for index, (start, text) in enumerate(lines):
        end = (
            lines[index + 1][0]
            if index + 1 < len(lines)
            else min(duration or start + 5, start + max(2, len(text.split()) * 0.5))
        )
        end = max(start, end)
        matches = list(tag.finditer(text))
        segments = []
        if matches:
            prefix = text[: matches[0].start()].strip()
            if prefix:
                segments.append((start, prefix))
            for match in matches:
                segments.append((int(match[1]) * 60 + float(match[2]), match[3]))
        else:
            segments = [(start, text)]
        for part, (stamp, phrase) in enumerate(segments):
            words = clean(phrase).split()
            limit = segments[part + 1][0] if part + 1 < len(segments) else end
            if not words:
                events.append((stamp, ""))
                continue
            if len(words) > 1:
                estimated = True
            span = max(0, limit - stamp)
            weights = [word_weight(word) for word in words]
            total = sum(weights)
            elapsed = 0.0
            for word, weight in zip(words, weights):
                events.append((stamp + span * elapsed / total, word))
                elapsed += weight
        if index + 1 == len(lines):
            events.append((end, ""))
    return sorted(events, key=lambda item: item[0]), estimated


def main(screen):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    screen.timeout(40)
    if curses.has_colors():
        curses.start_color()
        curses.use_default_colors()
    selected_color = load_color()
    attribute = color_attribute(selected_color)
    color_menu = ColorMenu()
    stream = Stream()
    stream.start()
    current = ""
    status = "Connecting to Spotify"
    last = None
    try:
        while True:
            while True:
                try:
                    event = stream.queue.get_nowait()
                except queue.Empty:
                    break
                current, status = event
            h, w = screen.getmaxyx()
            state = (current, status, h, w, stream.offset())
            if state != last and not color_menu.active:
                screen.erase()
                art = layout(current, w, max(1, h - 2))
                top = max(0, (h - 2 - len(art)) // 2)
                x = max(0, (w - max((len(line) for line in art), default=0)) // 2)
                for i, line in enumerate(art):
                    try:
                        screen.addnstr(top + i, x, line, max(0, w - x - 1), attribute)
                    except curses.error:
                        pass
                hint = (
                    "Enlarge this terminal to show the word"
                    if current and not art
                    else status
                ) or "Spotify Block Lyrics"
                try:
                    screen.addnstr(
                        max(0, h - 1),
                        0,
                        (
                            f"{stream.offset():+.2f}s | C: colors | +/-: sync | Q: exit | "
                            + hint
                        )[: max(0, w - 1)],
                        max(0, w - 1),
                        curses.A_DIM,
                    )
                except curses.error:
                    pass
                screen.refresh()
                last = state
            if color_menu.active:
                color_menu.draw(screen)
            key = screen.getch()
            if color_menu.active:
                chosen = color_menu.handle(key)
                if chosen is not None:
                    selected_color = chosen
                    attribute = color_attribute(chosen)
                    try:
                        save_color(chosen)
                    except OSError:
                        status = "Color applied; preference could not be saved"
                last = None
                continue
            if key in [ord("c"), ord("C")]:
                color_menu.active = True
                last = None
                continue
            if key in [ord("q"), ord("Q"), 27]:
                break
            if key in [ord("r"), ord("R")]:
                stream.retry.set()
            if key in [ord("+"), ord("=")]:
                stream.nudge(0.1)
            if key == ord("-"):
                stream.nudge(-0.1)
            if key == ord("0"):
                stream.nudge()
    finally:
        stream.close()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
