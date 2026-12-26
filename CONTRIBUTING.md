# Contributing

Please describe the observed behavior, expected behavior, Linux distribution, terminal, Python version, and relevant error message when opening an issue. Remove personal information before submitting logs.

Changes to synchronization should include tests with synthetic timed text. Network access and Spotify credentials must not be required for automated tests. Do not include copyrighted song lyrics, audio recordings, credentials, or personal playback history in test fixtures.

Before submitting changes, run:

```bash
python3 -m unittest discover -s tests -v
```

Independent security reviews are welcome. Use [the review guide](docs/review-guide.md) and [the security policy](SECURITY.md). An acknowledgment or passing scan must not be presented as an independent audit.
