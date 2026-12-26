# Independent review guide

The project welcomes independent inspection. This document is a review guide, not evidence that an external audit has occurred.

## Suggested review scope

| Area | Questions |
| :--- | :--- |
| Source completeness | Do the release archives contain the implementation, tests, and package definitions corresponding to the tag? |
| Network access | Are all application network requests explained in the data flow document? Do certificate validation, proxies, and redirects behave as documented? |
| Command execution | Can untrusted metadata influence an executable, shell command, or subprocess options? |
| Terminal safety | Can lyrics inject escape sequences or change terminal state? |
| Local storage | What data is stored, where is it written, and can file handling affect unrelated files? |
| Permissions | Does runtime operation require unnecessary privileges? |
| Dependencies | Are runtime and build dependencies justified, and are known advisories addressed? |
| Packaging | Do package files or installation scripts perform unexpected actions? |
| Provenance | Does each attested digest correspond to the intended repository, workflow, and source commit? |
| Behavioral testing | Do observed subprocesses, files, and network connections agree with the documentation? |

Use an isolated test environment and synthetic text. Do not submit copyrighted song lyrics, personal listening history, passwords, or tokens as public test fixtures. Build output is not claimed to be byte reproducible; inspect build inputs and attestations separately.

Please disclose the reviewed commit, methods, environment, findings, and limitations in any review report. A successful automated scan must not be presented as an independent audit. Report potentially exploitable issues privately using the process in `SECURITY.md`.
