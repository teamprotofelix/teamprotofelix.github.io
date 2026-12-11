# v0.4.0 PR 검증 기록 — 2026-12-11

기준: main `009d65e43a9a757b54be1703091a84bca3bdc447` (PR #7 병합 커밋). GitHub 연결로 트리·빌드·연구 코드·템플릿·데이터·테스트·운영 문서를 조회했다. `catalog.json`, `domains.json`, `questions.json`, 기존 HTML 템플릿, app.js, worker 템플릿, manifest, 기존 Node worker 테스트, 공식 WebP 로고의 기준본은 Git blob 해시 일치로 확인했다. 전체 GitHub archive 다운로드는 제한되었고 이전 ZIP 원본은 현재 실행 환경에 없었다.

## 공개 근거

10개 공개 프로젝트의 고정 커밋 README 도입부를 직접 확인하여 문서 근거로 등록했다. 출처 SHA는 GitHub 조회값이다. 독립적 실행 검증, 성능·연구 결과 측정, 최신 서비스 가용성 확인은 수행하지 않았다. 질문 10개와 문서 근거 10개를 연결했으며 MEASURED는 0개다.

## 검증 결과와 범위

- 실제 기준 데이터와 HTML·앱·worker 코드에 새 파일을 결합한 로컬 테스트 overlay에서 Python 빌드 및 45/45 테스트 통과(기존 28개, 신규 17개). 기존 WebP 8개 및 PNG 아이콘은 원본 다운로드 제한으로 테스트용 이미지로 대체했고, 기존 스타일시트·일부 미변경 문서는 테스트용 대체 파일을 사용했다. 대체 파일은 PR ZIP에 포함하지 않는다. 파일 존재·포맷·PNG 크기 검사 통과는 실제 운영 자산을 재검증했다는 뜻이 아니다.
- GitHub 해시가 일치하는 기존 서비스 워커 템플릿과 기존 테스트 6개, 신규 복구/퇴역 모의 테스트 2개: 8/8 통과. 실제 브라우저의 service worker lifecycle을 검증한 것은 아니다.
- 새 JavaScript 및 생성 SW 문법 검사 통과. 생성 Markdown 3종과 JSON/CSV 일치 및 참조·공개 범위 검증 통과.
- 선택적 Chromium 메모리 테스트 `tests/browser_knowledge.py`는 실행 제한 시간 내 완료하지 못했다. 실제 브라우저 렌더링, 새 검색 UI의 사용자 동작, 설치, 오프라인 및 갱신은 미검증. 로컬 정상 환경에서 Playwright/Chromium을 설치하여 재실행할 수 있다.
- 실제 GitHub Actions, 운영 배포 및 HTTPS/PWA는 PR 업로드 이후 검증해야 한다. 기존 Actions 버전은 유지했다. main과 DNS는 변경하지 않았다.

## PR 승인 전 필수

원래 main의 모든 파일을 유지한 상태로 ZIP을 덮어쓰고 실제 GitHub Actions의 build가 성공하는지 확인한다. 이후 실제 운영 환경에서 연구 질문→근거→프로젝트 연결, 자료 검색, 새 버전 표시 및 PWA 복구를 검증한다. 모든 공개 근거는 관리자의 최종 검토를 받는다.
