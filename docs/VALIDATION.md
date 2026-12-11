# Initial validation · 2026-12-10

- `python tools/build.py`: PASS; 50 public repository entries, 12 featured entries, 7 categories, 8 WebP images.
- `python -m unittest discover -s tests -v`: 10/10 PASS (catalog and Markdown consistency, local asset/anchor references, CSV/JSON, output isolation, WebP signatures and HTML counts).
- `node --check site/assets/app.js`: PASS; workflow YAML parsed successfully.
- Chromium in-memory rendering (desktop 1440px and mobile 390px): PASS; search, categories, empty state, reset, theme switching, no horizontal overflow, static catalog before script execution. Local HTTP and file navigation were blocked by the execution environment; tests inline generated assets and scripts. Browser storage persistence, actual GitHub Pages deployment and external website availability were not tested.

Optional reproducible preview: install Playwright and Chromium in a local environment and run `python tests/browser_preview.py` after build. Set `CHROMIUM_PATH` if using an installed Chromium. This writes preview PNGs outside dist. The core build and CI need no third-party Python packages.

Original WebP art: 1600×900 each, generated procedurally via Pillow and NumPy, not project screenshots. Artwork does not require generation on GitHub Actions. Real Pages settings, custom domain, HTTPS and deploy output must be checked after uploading the ZIP.

## v0.2.0 Identity & Manifesto · PR candidate · 2026-12-11

Baseline: `d06cab60518609d58ef941493949cf39f1e412b9` on `main`. All 30 tracked baseline files were verified against Git blob SHA-1 values from the GitHub tree. The initial ZIP's `.gitignore` was absent from main and is restored in this patch.

- Static build and original ten regression tests: PASS. Four new tests (mission order/coverage, inquiry sequence, document links, release version): PASS. Total 14/14.
- Baseline comparison: 50 repository IDs, website/GitHub URLs, all categories and featured flags preserved; only HQ's own summary and the catalog release version changed. Snapshot date unchanged. All eight WebP files, app.js and Pages workflow remain byte-identical.
- `node --check site/assets/app.js`: PASS.
- Chromium `tests/browser_preview.py`: PASS (existing desktop/mobile search, filters, empty state, reset, theme switching and static catalog).
- Chromium `tests/browser_identity.py`: PASS (360/390/768/1024/1440px × light/dark, ten viewport/theme combinations; new section content, no body horizontal overflow, keyboard skip link and method anchor activation, theme selection, static content before script).
- Preview uses in-memory HTML with inlined CSS and images. Browser navigation to HTTP/HTTPS test origins is blocked by the execution environment; actual HTTP loading, theme persistence after reload, full accessibility audit, external service availability and GitHub Pages deployment are not verified. Optional browser tests require Playwright/Chromium and are not part of the existing core CI.
- Existing WebP artwork is reused as planned. No new images, backend, API dependencies, or DNS changes. Research Atlas, Question Lab and multilingual UI remain follow-up work.

Reproduce locally: `python tools/build.py`, `python -m unittest discover -s tests -v`, `node --check site/assets/app.js`; optionally set `CHROMIUM_PATH` and run both browser scripts after installing Playwright/Chromium. Review this PR and verify GitHub Actions before merging; verify actual Pages after merge.
