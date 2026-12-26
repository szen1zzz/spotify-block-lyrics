# Dependency advisory assessment

## CVE 2026 137940

| Field | Assessment |
| :--- | :--- |
| Advisory | [CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) |
| Affected package | Pillow |
| Audited version covered by the exception | Exactly 13.0.0 |
| Assessment date | 2026 December 26 |
| Exception expiration | 2027 January 26 |
| Patched version | None listed by the advisory at assessment time |
| Affected operation | ImageMath integer division and modulo involving image pixels |
| Project usage | Creates grayscale text canvases and rasterizes fonts using Image, ImageDraw, and ImageFont |
| Reachability assessment | The project does not import ImageMath, open image files, or evaluate image arithmetic |
| Mitigation | Preserve the restricted image API usage and review the advisory when a patch becomes available |

The raw pip audit result is retained in the security report artifact, including the vulnerability. `packaging/audit_policy.py` allows only this exact package, version, and advisory before the expiration date, and checks that Pillow module operations remain within the reviewed set. All other reported vulnerabilities fail the policy check. A dependency version change requires a new assessment when it is still affected.

The static reachability check is limited and is not an independent audit or a guarantee against every dynamic behavior. Native distribution packages may include different Pillow versions; their security status must also be assessed through their distribution advisories. This exception does not declare all Pillow installations safe or suppress unrelated findings.
