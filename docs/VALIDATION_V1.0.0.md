# v1.0.0 validation gate

Base: 7342d8e5bb9912dce77641e5239fa6b8f44637f5. Draft candidate, not a production release.

- Existing Python/Node regression suite remains; the exact release-version assertion is updated.
- New tests cover type coverage, locale parity, links, deterministic rebuild, cache inclusion, draft measurement rejection, script escaping and normalized multi-keyword matching.
- Existing data files are preserved except catalog version. No new measured claims or unpublished records.
- Review widths 360/390/768/1024/1440/1920, language and theme parity, keyboard focus, search, graph, no-JS fallback and installed v0.7.0 to v1.0.0 PWA upgrade/recovery.
- Browser/performance/accessibility and actual production deployment are not certified by this document. Check the actual PR run. Do not merge with failing checks or unresolved P0/P1.

## Review regression gates
New tests use actual catalog entries (AI Spacetime Lab, physics and method translations), registered context, documentary/background roles and real Chromium navigation. The browser suite exercises all three locales, graph list/SVG/reset synchronization, search, empty/reset states, 54 viewport/theme combinations, no-JS fallback and real service-worker offline navigation. Check actual workflow logs for results. Installed v0.7.0 upgrade, full WCAG and performance measurement are separate unverified gates.
