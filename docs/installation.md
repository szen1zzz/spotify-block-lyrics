# Installation

## Supported installation routes

| System | Installation route | Requirements |
| :--- | :--- | :--- |
| Debian 13 | Debian package or pipx | Python 3.10 or later; native package requires system Pillow 10 or later |
| Ubuntu 24.04 and 26.04 | Debian package or pipx | Python 3.10 or later |
| Parrot OS based on Debian 13 | Debian package or pipx | Python 3.10 or later; system Pillow 10 or later |
| NixOS | Build the included Nix package | Nixpkgs with Python 3.10 or later, setuptools 77 or later, and Pillow 10 or later |
| Arch Linux | Native pacman package, local PKGBUILD, or pipx | Python, playerctl, and a suitable font |
| Manjaro | Native pacman package, local PKGBUILD, or pipx | Python 3.10 or later, Pillow 10 or later, and playerctl |

A running Spotify desktop client in the same graphical session is required for playback synchronization. Web playback is not currently supported. The application uses MPRIS through playerctl and does not request Spotify credentials.

Package installation and automated tests do not verify audio playback or exact word timing. The automated test suite uses synthetic text without network requests. Desktop playback has been reported working on Arch Linux. Other desktop environments require additional playback testing.

## Release downloads

Download the appropriate files from [GitHub Releases](https://github.com/szen1zzz/spotify-block-lyrics/releases).

| Asset | Purpose |
| :--- | :--- |
| `spotify-block-lyrics_0.3.0-1_all.deb` | Native installation on supported Debian, Ubuntu, and Parrot OS systems |
| `spotify_block_lyrics-0.3.0-py3-none-any.whl` | Python package for use with pipx |
| `spotify_block_lyrics-0.3.0.tar.gz` | Python source distribution, including the Nix definition and packaging instructions |
| GitHub Source code archives | Complete repository snapshot at the release tag |
| `spotify-block-lyrics-0.3.0-1-any.pkg.tar.zst` | Native pacman package for Arch Linux and Manjaro |
| `SHA256SUMS` | Checksums for uploaded release assets |

The Debian package contains architecture independent Python code. Python, Pillow, and playerctl are installed by the target system's package manager. This is not a standalone executable or an embedded Python distribution.

## Debian 13

Download the Debian package into a directory, open a terminal there, and run:

```bash
sudo apt update
sudo apt install ./spotify-block-lyrics_0.3.0-1_all.deb
spotify-block-lyrics
```

The package declares Python, Pillow, playerctl, Fontconfig, and DejaVu font dependencies. XTerm is recommended for the separate window launcher. To remove the application:

```bash
sudo apt remove spotify-block-lyrics
```

Older Debian releases whose system Pillow is below version 10 should use the pipx route instead of this Debian package. Do not mix package repositories to satisfy dependencies.

## Ubuntu 24.04 and 26.04

Use the same Debian package:

```bash
sudo apt update
sudo apt install ./spotify-block-lyrics_0.3.0-1_all.deb
spotify-block-lyrics
```

If APT cannot locate a dependency, verify that the standard Ubuntu repositories required for that package are enabled. The pipx route is also available. Ubuntu 22.04 users should use pipx because its system Pillow is older than this Debian package requires.

## Parrot OS

For Parrot systems based on Debian 13:

```bash
sudo apt update
sudo apt install ./spotify-block-lyrics_0.3.0-1_all.deb
spotify-block-lyrics
```

Do not add Ubuntu or Debian repositories to Parrot to install this application. Use the existing Parrot repositories for dependencies. Older Parrot installations with Pillow below version 10 should use pipx.

## pipx on Debian, Ubuntu, or Parrot OS

This route isolates Python dependencies from the system Python environment:

```bash
sudo apt update
sudo apt install pipx playerctl fontconfig fonts-dejavu-core
pipx ensurepath
pipx install ./spotify_block_lyrics-0.3.0-py3-none-any.whl
```

Open a new terminal if necessary, then run:

```bash
spotify-block-lyrics
```

To install from the repository instead:

```bash
sudo apt install git
git clone https://github.com/szen1zzz/spotify-block-lyrics.git
cd spotify-block-lyrics
pipx install .
```

## NixOS

The release includes `default.nix`. It builds the application using the selected Nixpkgs channel, supplies playerctl and Fontconfig to the executable, and selects a font from the Nix store. It does not modify the global operating system configuration automatically.

For a local build:

```bash
git clone https://github.com/szen1zzz/spotify-block-lyrics.git
cd spotify-block-lyrics
nix-build
./result/bin/spotify-block-lyrics
```

A Nixpkgs channel must be configured for `<nixpkgs>`. The package is tested in CI against the `nixos-unstable` channel. Builds against other channel revisions depend on their Python and setuptools versions. This release does not provide a prebuilt Nix store closure or a flake lock file.

For a declarative installation, place a copy of the complete source tree under `/etc/nixos/spotify-block-lyrics`, then add this expression to the existing `environment.systemPackages` list in your configuration:

```nix
(import ./spotify-block-lyrics/default.nix { inherit pkgs; })
```

An example module entry is:

```nix
{ pkgs, ... }:
{
  environment.systemPackages = [
    (import ./spotify-block-lyrics/default.nix { inherit pkgs; })
  ];
}
```

Preserve any packages and options already present in your configuration. Apply the configuration through your normal NixOS rebuild process:

```bash
sudo nixos-rebuild switch
```

The Spotify client must be installed separately in the graphical session. The source expression is a package definition, not an operating system image.

## Manjaro

Download the native pacman package from Releases. Install it through pacman:

```bash
sudo pacman -Syu
sudo pacman -U ./spotify-block-lyrics-0.3.0-1-any.pkg.tar.zst
spotify-block-lyrics
```

The package keeps its private Python files in a version independent application directory. Dependencies come from your distribution's repositories. Do not mix Arch repositories into Manjaro. The package is built and tested in the official Manjaro base container; this does not verify Spotify playback in every Manjaro desktop environment.

To build locally from source:

```bash
sudo pacman -Syu --needed base-devel python python-pillow playerctl fontconfig ttf-dejavu git
git clone https://github.com/szen1zzz/spotify-block-lyrics.git
cd spotify-block-lyrics/packaging/arch
makepkg -si
```

For an isolated Python installation instead:

```bash
sudo pacman -Syu --needed python python-pipx playerctl fontconfig ttf-dejavu
pipx install ./spotify_block_lyrics-0.3.0-py3-none-any.whl
pipx ensurepath
```

Do not use `sudo pip` or disable Python's externally managed environment protection.

## Arch Linux

```bash
sudo pacman -S --needed python python-pipx playerctl fontconfig ttf-dejavu git
git clone https://github.com/szen1zzz/spotify-block-lyrics.git
cd spotify-block-lyrics
pipx install .
pipx ensurepath
```

## Terminal windows and fonts

By default, the application uses the existing terminal window. To request a separate normal window:

```bash
spotify-block-lyrics --window
```

Supported launchers include URxvt, Kitty, Alacritty, Konsole, and XTerm. Install one of these if a supported terminal is not already present. Fullscreen mode is not required.

To explicitly select a font:

```bash
SPOTIFY_BLOCK_LYRICS_FONT=/absolute/path/to/font.ttf spotify-block-lyrics
```

Use a UTF 8 locale and a terminal font that displays Unicode block characters.

## Building the release files

Build the Python wheel and source distribution in a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install build
.venv/bin/python -m build
```

Build the Debian package on a system with dpkg:

```bash
python3 packaging/build_deb.py
```

Build the Nix package:

```bash
nix-build
```

The distribution workflow builds Python distributions, installs and tests the Debian package in Debian, Ubuntu, and Parrot containers, and builds the Nix package. These checks do not replace playback testing in each graphical desktop environment.
