# Initial validation · 2026-12-10

- `python tools/build.py`: PASS; 50 public repository entries, 12 featured entries, 7 categories, 8 WebP images.
- `python -m unittest discover -s tests -v`: 10/10 PASS (catalog and Markdown consistency, local asset/anchor references, CSV/JSON, output isolation, WebP signatures and HTML counts).
- `node --check site/assets/app.js`: PASS; workflow YAML parsed successfully.
- Chromium in-memory rendering (desktop 1440px and mobile 390px): PASS; search, categories, empty state, reset, theme switching, no horizontal overflow, static catalog before script execution. Local HTTP and file navigation were blocked by the execution environment; tests inline generated assets and scripts. Browser storage persistence, actual GitHub Pages deployment and external website availability were not tested.

Optional reproducible preview: install Playwright and Chromium in a local environment and run `python tests/browser_preview.py` after build. Set `CHROMIUM_PATH` if using an installed Chromium. This writes preview PNGs outside dist. The core build and CI need no third-party Python packages.

Original WebP art: 1600×900 each, generated procedurally via Pillow and NumPy, not project screenshots. Artwork does not require generation on GitHub Actions. Real Pages settings, custom domain, HTTPS and deploy output must be checked after uploading the ZIP.
