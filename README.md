# Spotify Block Lyrics

![Tests](https://github.com/szen1zzz/spotify-block-lyrics/actions/workflows/tests.yml/badge.svg)
![Security checks](https://github.com/szen1zzz/spotify-block-lyrics/actions/workflows/security.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-526479)
![Platform](https://img.shields.io/badge/platform-Linux-526479)
![Python](https://img.shields.io/badge/Python-3.10%2B-526479)
![Stars](https://img.shields.io/github/stars/szen1zzz/spotify-block-lyrics?style=flat)
![Repository views](https://komarev.com/ghpvc/?username=szen1zzz-spotify-block-lyrics&label=Repository%20views&color=526479&style=flat)

A terminal application that displays Spotify lyrics as individual words composed of solid block characters. Letter shapes adapt to the available terminal space without requiring fullscreen mode.

![Application demonstration](assets/demo.gif)

The demonstration uses synthetic text. It does not contain song lyrics or audio.

## Capabilities

| Capability | Behavior |
| :--- | :--- |
| Display | One word at a time in solid block lettering |
| Typography | Detailed bold glyphs with a bitmap fallback |
| Window support | Existing terminals and normal resizable windows |
| Playback | Local Spotify desktop playback through MPRIS |
| Lyrics | Timed text retrieved from LRCLIB |
| Matching | Featured artist variants checked against track duration |
| Synchronization | Explicit word tags where available, otherwise estimated word timing |
| Calibration | Timing adjustments stored separately for each track |

## Requirements

Linux, Python 3.10 or later, Spotify desktop, playerctl, a terminal with UTF 8 support, and an active desktop session bus are required. Internet access is required to retrieve lyrics. Pillow is installed as a Python dependency. A bold monospaced font such as Noto Sans Mono is recommended.

The window launcher supports URxvt, Kitty, Alacritty, Konsole, and XTerm. A separate terminal installation is unnecessary when running inside an existing terminal.

## Installation

Installation instructions are available for [Debian, Ubuntu, Parrot OS, NixOS, Arch Linux, and Manjaro](docs/installation.md). Download packages and source archives from [Releases](https://github.com/szen1zzz/spotify-block-lyrics/releases).

On Arch Linux, install the system requirements:

```bash
sudo pacman -S --needed python python-pipx playerctl noto-fonts
```

Install the application from its repository:

```bash
git clone https://github.com/szen1zzz/spotify-block-lyrics.git
cd spotify-block-lyrics
pipx install .
pipx ensurepath
```

Open a new terminal if the installed command is not immediately available.

For development, use a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m unittest discover -s tests -v
```

## Usage

Start Spotify desktop and play a track. Run the application inside a terminal:

```bash
spotify-block-lyrics
```

To open a separate normal window:

```bash
spotify-block-lyrics --window
```

The application does not modify desktop shortcuts, display settings, window manager configuration, Spotify files, or system packages.

## Controls

| Key | Action |
| :--- | :--- |
| Q or Escape | Exit |
| R | Retry lyrics retrieval |
| + or = | Display words 100 milliseconds earlier |
| Minus | Display words 100 milliseconds later |
| 0 | Reset the timing adjustment for the current track |
| C | Open the color menu; select a preset or enter a custom RGB color |

Timing adjustments are saved on normal exit in `~/.config/spotify-block-lyrics/sync-offsets.json`.

## Appearance

Press C to open the color menu. Use W and S or the arrow keys to select a preset and Enter to apply it. Choose Custom RGB to enter a hexadecimal color. Escape returns to playback. The choice is saved in `~/.config/spotify-block-lyrics/appearance.json`. Terminal palettes may approximate RGB colors.

## Synchronization accuracy

Spotify provides playback metadata to this application through MPRIS. Lyrics come from LRCLIB, rather than Spotify's lyrics interface. Availability may therefore differ between the two applications.

Explicit word timestamps in enhanced LRC text are preserved when supplied. When only line timestamps are available, the application estimates word durations using syllable counts and punctuation. This is a text based approximation and does not analyse the audio. The status line identifies estimated timing. Manual calibration changes the overall offset; it cannot correct every individual word within a line.

Word timing data stored only in LRCLIB's separate Lyricsfile format is not currently parsed. A record without usable timed LRC text cannot provide synchronized words through this version.

## Security and verification

Read the [security and data flow documentation](docs/security.md) for application permissions, network access, local storage, and release verification commands. Version 0.2.1 introduces build attestations. [Report vulnerabilities privately](https://github.com/szen1zzz/spotify-block-lyrics/security/advisories/new) using the [security policy](SECURITY.md).

The current dependency audit reports a Pillow ImageMath advisory with no listed patch at assessment time. This application does not use that operation. A narrowly scoped exception, its expiration, and the raw reporting policy are documented in [the advisory assessment](docs/dependency-exceptions.md).

Automated scans and provenance are evidence with defined limits. No independent security audit has been completed or claimed. External reviewers can use the [review guide](docs/review-guide.md).

## Privacy and network access

Requests to LRCLIB include the track title, artist, album, and duration. No Spotify password, session cookie, or Spotify API token is required or collected. Song lyrics, credentials, personal settings, and listening history are not bundled in this repository.

The repository view badge is supplied by a third party. Its value reflects counter requests and is not an authoritative count of unique visitors. Loading badges can contact their respective providers.

## Troubleshooting

| Symptom | Suggested action |
| :--- | :--- |
| Spotify is not detected | Use Spotify desktop in the same Linux session and verify `playerctl --player=spotify status` |
| Session bus cannot be accessed | Launch from a terminal inside the graphical desktop session |
| No timed lyrics are available | Confirm the track details and press R; Spotify may use a different lyrics source |
| Words appear too early or too late | Adjust the offset with + or Minus |
| The word does not fit | Enlarge the terminal window or reduce its font size |
| Block characters appear incorrectly | Select a font with Unicode block character support and a UTF 8 locale |

## Development

Automated tests use synthetic text and mocked playback responses. They do not require Spotify, access song lyrics, or make network requests. Playback has been reported working on Arch Linux with Fluxbox and URxvt. Compatibility with other desktop environments requires further testing.

## License and attribution

The application source is distributed under the MIT License. Spotify, LRCLIB, installed fonts, and retrieved lyrics retain their respective ownership and terms. Spotify Block Lyrics is an independent project and is not affiliated with Spotify.

## Contributors

| Contributor | Contribution |
| :--- | :--- |
| [szen1zzz](https://github.com/szen1zzz) | Project direction, feature requirements, testing, and maintenance |
| [ChatGPT and Codex](https://openai.com/codex/) by OpenAI | AI assistance with implementation, documentation, automated tests, and repository presentation |

See [CONTRIBUTORS.md](CONTRIBUTORS.md) for attribution details.
