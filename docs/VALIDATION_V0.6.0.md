# v0.6.0 Global Frontier 검증 기록 · 2026-12-11

기준 main: `593f1db25c896e132104639169e170ea75386acb` (PR #10 및 #11). 이전 PR ZIP의 원본과 GitHub 고정 커밋 소스를 대조했다. 로컬에 없던 WebP 8개는 기존 생성 코드로 복원하고, 원본 공식 로고로 PNG 아이콘 4개를 복원했다. 전체 이미지 13개(WebP 9, PNG 4), 기본 CSS, 앱 JS, worker 템플릿, manifest, 복구/그래프/근거 코드, 공개 점검 재개 코드 및 테스트의 Git blob SHA-1이 main과 일치한다. 미변경 문서 중 VISION/CHARTER/RESEARCH_METHOD/IMPLEMENTATION_PLAN은 로컬 존재성 테스트용 자리표시 파일을 사용했으며 실제 저장소의 파일 존재를 GitHub 트리로 확인했다. 이전 ZIP에 포함된 일부 미변경 운영 문서는 이전 스냅샷이다. 자리표시·복원 자산·미변경 파일은 PR ZIP에 포함하지 않는다.

- 기존 공개 프로젝트 50개, 7개 카테고리, 주요 프로젝트 12개, 연구 분야 10개, 질문 10개, 문서 근거 10개, 노드 80개·관계 172개와 모든 ID 및 URL 유지. 원본 카탈로그는 버전 번호 외 동일하며 원본 문서·데이터·관계는 수정하지 않는다.
- `python tools/build.py`: PASS. 3개 정적 언어 페이지, 공통 앵커, canonical/hreflang/og:locale/sitemap, 번역 사전 및 PWA 캐시 생성.
- `python -m unittest discover -s tests -v`: 83/83 PASS (기존 70 + 신규 13). 언어별 링크, ID/레코드/그래프 일치, 표시 문자열·메타데이터 번역 완결성, 번역 누락·HTML 이스케이프, 다국어 검색 인덱스, 승인 점검 메시지, 캐시 범위.
- `node --check` (기존 스크립트와 frontier.js, 생성 worker): PASS. `node --test tests/*.test.cjs`: 13/13 PASS (기존 8 + 신규 5). 언어 저장·직접 주소 우선·잘못된 저장값·저장 차단 모의 시험 및 3개 언어 오프라인 응답 모의 시험, 타 프로젝트와 복구 페이지 제외.
- `CHROMIUM_PATH=/usr/bin/chromium python tests/browser_frontier.py`: PASS. 실제 main과 동일한 이미지·기본 CSS를 사용한 메모리 렌더링. 3언어 × 360/390/768/1440px × light/dark = 24개 조합에서 body 가로 넘침 검사, JS 미실행 정적 콘텐츠, 18개 교차 언어 검색(프로젝트 및 문서 근거), 모바일 키보드 메뉴 및 Escape 포커스 복귀, 앵커 보존, 질문 필터, 그래프/상태/PWA 문구, reduced-motion, 주요 테마 색상 대비 4.5:1 이상을 검증했다. 전문 화면 낭독기 검사 및 WCAG AA 전체 적합성 감사가 아니다.
- 실제 HTTP localhost는 실행 환경에서 `ERR_BLOCKED_BY_ADMINISTRATOR`로 차단되었다. 실제 origin 저장 영속성, 서비스 워커 등록·설치·업데이트·오프라인 재방문, 운영 Pages 및 외부 링크 가용성은 미검증이다. 저장·캐시의 모의 시험은 실제 브라우저 PWA 시험을 대체하지 않는다.
- 영문·일문은 기존 공개 한국어 편집 요약을 번역한 것이다. 외부 원문과 Markdown/JSON/CSV는 기존 언어를 보존하며 원본 언어 안내를 추가했다. 404 및 PWA 복구 페이지는 기존 한국어 원본 유지. 독립 전문 번역 검수는 미실행. 기존 고화질 WebP를 보존하고 CSS 상징 디자인을 보완했으며 추가 이미지 생성이나 재압축은 하지 않았다. 기존 Actions 버전과 main-only 배포 조건을 유지한다.

PR 업로드 후 실제 저장소 기반 CI와 운영 배포를 확인한다. 본 ZIP은 GitHub 또는 DNS 변경을 수행하지 않는다.
