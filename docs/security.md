# Security and privacy

## Application behavior

| Boundary | Behavior |
| :--- | :--- |
| Spotify access | Reads artist, title, album, duration, position, playback state, and track identifier using `playerctl metadata` over the local MPRIS session bus |
| Lyrics requests | Sends artist, title, album, and duration to `https://lrclib.net/api/`; fallback matching requests related metadata and the selected lyrics record |
| Authentication | Does not request Spotify passwords, session cookies, API tokens, or GitHub credentials |
| Local subprocesses | Invokes playerctl, Fontconfig, and a selected terminal executable through argument arrays; application code does not invoke a shell |
| Local storage | Saves timing offsets under `~/.config/spotify-block-lyrics/sync-offsets.json` |
| Appearance storage | Saves only the selected RGB color to `~/.config/spotify-block-lyrics/appearance.json` |
| Stored metadata | Calibration keys include artist, title, and album; these can reveal tracks for which timing was adjusted |
| Font access | Reads an installed font or the local font selected through `SPOTIFY_BLOCK_LYRICS_FONT` |
| Startup behavior | Does not install a background service, automatic updater, login startup entry, or network listener |
| Privileges | Runs as the current user; administrative privileges are only needed when the user chooses system package installation |

HTTPS connections use Python's normal certificate validation and a fixed LRCLIB host. Unexpected API paths and redirects are rejected. The application does not read HTTP proxy environment variables; operating system routing or external proxy wrappers may still affect the network route. The project does not operate a lyrics proxy or telemetry service. LRCLIB can observe request metadata, including the network address from which requests arrive.

Track data received from Spotify and lyric text received from LRCLIB are treated as display data. They are not passed to a shell as commands. The renderer removes terminal control sequences from displayed text. Network reads are bounded and requests have timeouts.

The Debian package installs application files, a launcher, documentation, and an application menu entry. The package builder does not create package maintainer scripts that execute commands during installation. A desktop menu entry does not automatically start the application.

## Repository graphics

README badges, view counters, and activity graphics are separate from the installed application. Loading those images on GitHub contacts their providers. A counter or successful scan badge is not a security certification.

## Release verification

Version 0.2.1 introduces build attestations for the Python wheel, Python source distribution, and Debian packages. Earlier releases do not have these new attestations. The Nix definition is included in the attested source distribution; no prebuilt Nix store closure is distributed.

Download release files from [the official repository](https://github.com/szen1zzz/spotify-block-lyrics/releases). Check the downloaded files against `SHA256SUMS`:

```bash
sha256sum --check SHA256SUMS
```

This confirms agreement with the checksum list. It does not independently establish who produced the files or whether the code is safe. If only some assets were downloaded, verify their corresponding lines individually rather than treating missing files as successful checks.

Use the official GitHub CLI to verify the wheel's build provenance:

```bash
gh attestation verify spotify_block_lyrics-0.3.0-py3-none-any.whl \
  --repo szen1zzz/spotify-block-lyrics \
  --signer-workflow szen1zzz/spotify-block-lyrics/.github/workflows/packages.yml
```

The same verification applies to the Debian package:

```bash
gh attestation verify spotify-block-lyrics_0.3.0-1_all.deb \
  --repo szen1zzz/spotify-block-lyrics \
  --signer-workflow szen1zzz/spotify-block-lyrics/.github/workflows/packages.yml
```

To inspect the attested source commit and workflow details:

```bash
gh attestation verify spotify_block_lyrics-0.3.0.tar.gz \
  --repo szen1zzz/spotify-block-lyrics \
  --signer-workflow szen1zzz/spotify-block-lyrics/.github/workflows/packages.yml \
  --format json
```

Verification should identify this repository, its distribution workflow, and the intended source commit. Inspect the result rather than accepting attestations from an unrelated owner. Provenance connects an artifact to its recorded build process; it is not an independent code audit.

## Automated checks

| Check | Scope | Limit |
| :--- | :--- | :--- |
| Unit tests | Rendering, timing, metadata handling, saved settings, and security properties with synthetic inputs | Do not verify all real desktop integrations |
| Distribution checks | Package builds, installation, and startup checks in CI | Do not exercise live Spotify playback in every environment |
| CodeQL | Static analysis of Python code | Can miss vulnerabilities and produce findings requiring review |
| Bandit | Selected Python security patterns | Pattern matching is not a complete audit |
| pip audit | Known dependency advisories for the audited Python environment | Does not detect every vulnerability or attest to target distribution packages |
| Dependabot | Dependency and action update notifications | Updates still require review |
| Secret scanning | GitHub supported secret patterns and push protection | Does not detect every possible secret |
| Build attestations | Recorded build origin and artifact digest | Do not prove benign behavior or byte reproducibility |

GitHub Actions are pinned to commit SHAs. Attestations are generated only for trusted runs on the default branch. Pull request runs do not generate release attestations. Tokens are provided by GitHub at build time and are not included in application packages.

## Known dependency advisory

The dependency audit reports [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) in Pillow, with no patched version listed when assessed. The affected ImageMath integer arithmetic is not imported or used by this application. The application creates grayscale glyph canvases and does not open image files or evaluate ImageMath expressions.

A narrowly scoped, time limited exception for Pillow 13.0.0 is documented in [dependency exceptions](dependency-exceptions.md). The raw audit report retains the advisory. A policy check rejects other findings, expired exceptions, and changes to the approved Pillow API usage. This is a reachability assessment, not a claim that Pillow itself has been fixed.

## Independent review

No independent audit has been commissioned, completed, or certified. External reviewers can use [the review guide](review-guide.md) and report findings through the private reporting process in `SECURITY.md`.

## References

[GitHub artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations)

[GitHub CLI verification](https://cli.github.com/manual/gh_attestation_verify)

[PyPA pip audit](https://github.com/pypa/pip-audit)

[Bandit](https://bandit.readthedocs.io/)
