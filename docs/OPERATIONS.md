# Operations · 배포 및 운영 가이드

## 1. 초기 업로드 (v0.1.0 이력)

- 기존 `legacy-moip` 브랜치와 원래의 커밋 기록을 보존한다. `main`이 비어 있는지 다시 확인한다. 업로드 ZIP은 기존 파일을 삭제하지 않는다.
- ZIP을 풀고 내용 전체를 `teamprotofelix/teamprotofelix.github.io` 저장소 `main` 루트에 업로드한다. 특히 `.github/workflows/pages.yml`은 반드시 포함한다. 웹 업로드에서 숨김 폴더가 누락되면 GitHub의 Add file → Create new file에서 파일 경로를 직접 생성한다. `.gitignore`도 확인한다.
- 기존 파일이 다시 생겼다면 무조건 덮어쓰지 말고 이전 설정과 충돌을 확인한다. `legacy-moip`는 삭제하지 않는다.

## 2. Pages 설정

1. [Settings → Pages](https://github.com/teamprotofelix/teamprotofelix.github.io/settings/pages)에서 Build and deployment → Source → GitHub Actions 선택.
2. 기존 User Site의 Custom domain이 남아 있다면 확인한다. `moip.ai.kr`은 새 `MOIP_Gateway`의 운영 주소이므로 이 저장소에 재등록하지 않는다. 대표 홈페이지는 기본 주소 `https://teamprotofelix.github.io/`를 사용하고 DNS 변경은 하지 않는다.
3. Actions → TeamProtoFelix Pages → Run workflow (`main`) 실행. 자동 실행이 이미 성공했으면 생략 가능.
4. build 및 deploy 성공 여부, `github-pages` 환경, 운영 URL을 확인한다. 기본 도메인의 HTTPS 접속 및 다른 프로젝트 도메인도 확인한다. Custom domain의 상속을 변경했다면 별도 커스텀 도메인이 없는 프로젝트 URL이 달라질 수 있다.

## 3. 일상 개발

v0.2.0 이후에는 최신 `main`에서 PR 브랜치를 만들고 변경·추가 파일만 상대경로에 맞춰 덮어쓴다. `dist/`는 커밋하지 않는다. PR의 build가 통과한 뒤 검토·병합하고 운영 배포를 확인한다. `legacy-moip`와 기존 도메인 및 워크플로를 유지한다.

`data/catalog.json` 및 연구·근거 데이터 수정 → `python tools/build.py --update-catalog` → `python -m unittest discover -s tests -v` → `node --test tests/*.test.cjs` → PR → 검토 → main 병합. 기존 문서 내용에 없는 사이트 주소나 성과는 추정하여 등록하지 않는다. 새 프로젝트의 공개 여부를 먼저 검토한다.

권장 Ruleset: Require a pull request before merging, Require status checks to pass (`build`), Require conversation resolution, Block force pushes, Restrict deletions. PR에서는 deploy가 건너뛰어지므로 필수 검사로 지정하지 않는다. `github-pages` environment는 main만 배포하도록 제한한다.

Workflow는 기존 MOIP Gateway에서 사용한 SHA 형식 자동 인식과 브랜치 Checkout 후 커밋 일치 검증을 적용한다. 동시 실행 중 새로운 커밋이 들어오면 이전 실행을 취소하거나 커밋 불일치로 안전하게 실패할 수 있다. 실패한 과거 실행 대신 최신 main의 실행을 확인한다. Actions 버전은 주기적으로 검토한다.

## 4. 검증 범위와 롤백

CI는 카탈로그·근거 무결성, HTML 생성, 파일 참조, CSV·JSON·Markdown 일치 및 JS 문법·서비스 워커 모의 동작을 검증한다. 사이트 링크의 가용성이나 실제 서비스의 안전성은 보장하지 않는다. 배포 후 브라우저에서 검색·테마·모바일·404 및 대표 서비스 링크를 확인한다.

이전 배포로 되돌리려면 마지막 정상 HQ 커밋의 변경을 revert하는 PR을 사용한다. PWA 최초 도입 이전 버전으로 되돌릴 때에는 단순 revert로 끝내지 말고 [PWA 복구 및 퇴역 절차](PWA_RECOVERY.md)를 따른다. 구 MOIP 홈페이지로 무작정 되돌리거나 Custom domain을 옮기지 않는다. MOIP Gateway는 별도 프로젝트로 유지한다.

공식 문서: [Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [custom workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## v0.4.0 연구 자료 및 앱

`data/domains.json`, `data/questions.json`, `data/resources.json` 또는 `data/evidence.json` 수정 후 `python tools/build.py --update-catalog`를 실행해 세 Markdown 인덱스를 갱신한다. 원본 출처, 상태와 상호 참조는 [공개 지식 정책](KNOWLEDGE_POLICY.md)을 따른다. 배포 후 HTTPS와 앱 설치, 오프라인 요약, 업데이트 확인 및 복구 페이지를 실제 기기에서 확인한다. Actions에 JS 검사와 모의 테스트가 포함되나 실제 브라우저 검증을 대체하지 않는다.

## v0.5.0 지식망 및 공개 점검

데이터 변경 후 `python tools/build.py --update-catalog`로 관계와 네 인덱스를 갱신한다. `python tools/check_public.py`는 별도 온라인 점검이며 검토용 보고서만 만든다. 실패해도 기존 배포 데이터는 유지한다. 승인된 점검 기록의 반영은 별도 PR로 진행한다. [세부 절차](CONNECTED_INTELLIGENCE.md).

## v0.6.0 다국어 화면

원본 한국어 데이터를 수정하면 `data/translations.json`의 영문·일문 번역도 함께 검토하고 `python tools/build.py --update-catalog`를 실행한다. 신규 번역 누락은 빌드가 실패한다. 정적 산출물 `index.html`, `index.en.html`, `index.ja.html`과 기존 PWA를 같은 버전으로 배포한다. `tests/browser_frontier.py`에서 세 언어의 검색·화면·키보드 탐색을 점검한다.
