# Security policy

## Supported versions

Security fixes are provided in the latest published release. Upgrade before reporting a problem if a newer release is available. Earlier release files remain available for transparency and are not silently replaced.

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/szen1zzz/spotify-block-lyrics/security/advisories/new). Describe the affected version, operating system, reproduction steps, expected behavior, and observed impact. Include a minimal example where possible.

Remove credentials, personal listening data, access tokens, and unrelated files from reports. Do not publish an exploitable vulnerability in a public issue before maintainers have had an opportunity to investigate it. Response and resolution times depend on maintainer availability.

## Security boundaries

The application reads Spotify playback metadata through the local MPRIS session bus and retrieves lyrics over HTTPS from LRCLIB. The application does not require administrator privileges. Installing a system package may require administrative privileges through the package manager.

The local calibration file contains track titles, artists, albums, and timing offsets for tracks whose timing was adjusted. See [the data flow document](docs/security.md) for network access, subprocesses, storage, and release verification.

## Assurance limits

Open source publication, successful tests, checksums, attestations, and scanning do not establish that software is free of vulnerabilities or malicious behavior. No independent security audit has been completed or claimed. See [the independent review guide](docs/review-guide.md).
