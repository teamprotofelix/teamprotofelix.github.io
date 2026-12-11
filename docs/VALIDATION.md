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

## v0.3.0 PR 후보 — Research Atlas & Question Lab + PWA (2026-12-11)

기준 main `2ece598c2d35abda6eb3803a1285bd57eeef21ff`. 이전 ZIP 두 개를 합친 원본 35개 파일의 Git blob SHA-1이 GitHub main 트리와 일치했다. 기존 카탈로그 50개와 프로젝트별 기존 필드, 7개 카테고리 및 12개 featured, 기존 8개 WebP를 유지했다. 45개에 편집 연구 태그를 부여하고 5개 listing은 UNKNOWN으로 유지했다. 질문 10개는 CONCEPT 초안이며 실측 결과는 등록하지 않았다.

- `python tools/build.py --update-catalog` 및 `python tools/build.py`: PASS.
- `python -m unittest discover -s tests -v`: 28/28 PASS (기존 14개 유지·확장, 신규 14개). HTML/JSON/CSV/MD, ID 및 질문 관계, 미확인 항목, 잘못된 ID/URL, manifest/PNG 규격과 캐시 버전·allowlist 검증.
- `node --check site/assets/app.js`, `node --check site/assets/pwa.js`, `node --check dist/sw.js`: PASS.
- `node --test tests/service_worker.test.cjs`: 6/6 PASS. 모의 ServiceWorkerGlobalScope에서 사전 저장·실패 정리, 업데이트, 별도 캐시 보존, 캐시 응답, 미등록 경로·타 출처·POST·range 제외를 검증했다. 실제 브라우저 worker 실행 증거는 아니다.
- `CHROMIUM_PATH=/usr/bin/chromium python tests/browser_research_memory.py`: PASS (Chromium 144). 정적 JS-off 표시, 40개 개별 필터, 복합 교집합·빈 상태·초기화·관련 링크·테마, 360/390/768/1024/1440px × light/dark, 모의 설치 프롬프트 UI. 메모리 렌더링이라 origin 저장 지속성, 브라우저 installability, SW 실동작은 검증하지 않았다.
- `tests/browser_research.py`: 실제 HTTP/오프라인/업데이트 브라우저 검사 도구를 추가했으나 현재 환경에서 localhost가 `ERR_BLOCKED_BY_ADMINISTRATOR`로 차단되어 첫 탐색 단계에서 중단됐다. 정상 HTTP 실행 환경에서 Playwright와 Chromium을 준비해 `CHROMIUM_PATH` 지정 후 실행해야 한다. 실제 Android/iOS 설치 및 운영 HTTPS, 외부 서비스 가용성은 main 병합 이후 별도 확인한다.

CI는 정적 빌드·Python 테스트·JS 문법 및 Node 모의 테스트를 수행한다. 실제 HTTP 브라우저 검증은 선택적으로 실행하며, 이 PR ZIP은 CI 실행/실제 배포 완료를 의미하지 않는다. 로고의 원본 비율과 도안을 유지하여 PNG로 리사이즈했고 maskable만 안전 여백을 추가했다. 새 AI 생성 이미지는 사용하지 않았다.
