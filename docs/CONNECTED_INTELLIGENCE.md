# Connected Intelligence · Knowledge Constellation

## 그래프

v0.5.0은 연구 분야, 프로젝트, 질문, 문서 근거를 연결한다. 자료 원본은 기존 Evidence Registry를 통해 접근한다. 노드 ID는 `domain:`, `project:`, `question:`, `evidence:` 네 종류로 구분한다. 미확인 UNKNOWN 프로젝트는 목록에 보존하되 관계를 만들지 않는다.

- `thematic`: 기존 카탈로그/질문에 기록된 편집 주제와 관련 프로젝트.
- `documented`: 등록된 DOCUMENT 근거와 실제 연결된 질문·프로젝트. 과학적 검증 결과나 시스템 API 연동을 의미하지 않는다.
- `proposed`: 아직 검증되지 않은 분야 간 탐구 아이디어. 근거 ID를 부여하지 않는다.

`data/relations.json`의 파생 관계는 원본 메타데이터와 정확히 일치해야 한다. 데이터 변경 후 `python tools/build.py --update-catalog`를 실행하면 파생 관계를 다시 계산하고 제안 관계는 보존하며 Markdown 인덱스 4종을 갱신한다. 제안의 이유는 사람이 검토한다. 관계 중복, 존재하지 않는 노드, UNKNOWN 연결, 허위 문서 근거는 빌드를 차단한다. 그래프의 직접 이웃을 선택해 계속 탐색할 수 있고, 키보드 사용자에게 동일한 이웃 목록과 노드 선택기를 제공한다. 움직임 감소 설정을 존중한다. JS 없는 전체 노드 목록과 [전체 관계 인덱스](../resources/RELATIONS_INDEX.md)도 제공한다.

## 공개 점검 (선택적 온라인 실행)

```sh
python tools/check_public.py
python tools/check_public.py --baseline /path/to/previous-approved-report.json --output /path/to/new-report.json
python tools/check_public.py --resume --baseline /path/to/previous-approved-report.json --output /path/to/new-report.json
```

기존 공개 카탈로그에 이미 등록된 정확한 저장소만 무인증 GitHub 공개 API로 조회한다. 새 저장소 자동 탐색은 이번 버전 범위 밖이다. 명시적 public 여부 및 저장소 이름을 확인한 후 README blob SHA를 읽는다. 최초 비교 기준은 Evidence Registry의 README blob, 나머지는 `baseline_needed`이다. 이전 승인 보고서를 전달하면 그 SHA를 비교한다. 이는 README 변경 감지이며 모든 소스 커밋 변경 감지는 아니다. 웹사이트는 HTTPS HEAD 응답만 확인한다. HEAD 미지원, 리디렉션, 제한, 오류는 그대로 기록하고 대상 URL을 따라가지 않는다. 응답 본문 및 비공개 메타데이터·토큰·리디렉션 목적지를 저장하지 않는다. 허용 도메인(기존 MOIP·CAIPEX·HQ 및 GitHub API)과 공인 DNS IP만 허용하고 TLS 인증서 검증을 유지한다. 개별 연결 제한 시간은 8초이며 시스템 DNS 해석 시간은 별도다.

저장소마다 점검이 끝나면 출력 파일 옆에 `.checkpoint` 파일을 갱신한다. GitHub API 요청 한도에 도달하면 해당 저장소는 `rate_limited`, 이후 항목은 `not_checked`로 기록한 부분 보고서를 남긴다. GitHub가 재시도 가능 시각을 제공하면 UTC로 표시하며, 그 전에 `--resume`을 실행하면 API를 호출하지 않는다. 한도 제한이나 실행 중단 이후 같은 출력 경로와 비교 기준으로 `--resume`을 실행하면 완료한 항목을 건너뛴다. 모든 항목의 점검을 시도하고 보고서를 쓰면 체크포인트를 지운다. 같은 출력 경로로 새 점검을 시작하려면 `--resume`을 생략한다.

보고서 `audit-report.json`은 검토 제안이며 저장소 데이터에 직접 쓰지 않는다. 권장: 저장소 외부의 경로로 출력하거나 기본 보고서를 커밋하지 않는다. 실행 실패, 404, 403, 429, 일시적 네트워크 오류를 저장소 삭제/비공개 전환의 확정 근거로 보지 않는다. HEAD 2xx도 실제 기능 정상 작동을 보장하지 않는다. 변경된 README의 정확한 내용과 공개 상태를 사람이 검토한다. 기존 공개 기록이 비공개로 전환된 것으로 확인되면 해당 카탈로그 항목 및 근거·질문·관계 연결을 정리하는 별도 PR을 만든다. 이전 Git 이력·Pages·PWA의 공개 사본은 별도로 점검하며 완전한 회수를 보장하지 않는다.

## 승인형 스냅샷

보고서 확인 후 공개가 허용된 결과만 `data/link_snapshot.json`에 복사하고 PR에서 승인한다. 점검 일시와 결과는 홈페이지의 전체 공개 저장소 섹션에 표시한다. 부분 점검이나 네트워크 실패가 발생하면 기존 승인 스냅샷을 유지하고, 재점검 후 완전성 및 공개 여부를 검토한다. 승인 전에는 기존 스냅샷을 유지한다. 초기 값은 `checked_at: null`이며 점검을 완료했다고 표시하지 않는다. 빌드는 인터넷 요청을 하지 않는다. 공개 배포는 main 병합 후 기존 Pages Actions로만 진행하며 점검 도구에는 토큰이나 쓰기 권한이 필요 없다. 자동 PR 생성·병합·배포는 지원하지 않는다.

## PWA

`graph.json`, `link_snapshot.json`과 그래프 로컬 스크립트·스타일을 기존 허용 목록에 추가한다. 외부 링크 점검은 PWA에서 수행하지 않는다. 기존 worker 범위, 아이콘, 복구 페이지는 변경하지 않는다. [PWA 복구](PWA_RECOVERY.md).
