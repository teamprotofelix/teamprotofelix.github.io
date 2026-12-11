# Evolution Observatory · v0.7.0

연구의 결과뿐 아니라 질문, 검증 조건, 실패·한계, 후속 질문을 추적한다. 정적 HQ의 기록이며 별도의 서버나 자동 수집을 사용하지 않는다.

## 기록 규칙

- `data/evolution.json`은 독립적인 공개 편집 기록이다. 기존 카탈로그, 연구 질문, 근거 및 관계 ID와 연결한다.
- `recorded_at`은 HQ 편집 기준일이다. 실제 사건 시각, 원본 공개일, 실시간 상태 또는 실험 수행일과 다르다. `as_of`는 기록의 기준일이며 빌드 날짜에 따라 변경되지 않는다.
- 질문/가설/실험/진화는 `proposed`, 근거는 `documented`, 성찰은 `limitation`이다. 이 순서는 방법론적 탐색 순서이지 실험을 수행했다는 시간적 인과관계가 아니다.
- `DOCUMENT` 근거는 기존 승인 공개 README 기록을 인용한다. 이 버전은 `MEASURED` 기록 또는 새 과학적 발견을 등록하지 않는다. 실패한 실험을 만들거나 확인되지 않은 수치를 작성하지 않는다.
- 변경·한계 로그는 기준 커밋의 고정 문서를 링크한다. 명시적 CI 문법 검사 누락은 검사 범위의 한계이며 기존 테스트 실패를 뜻하지 않는다.
- `visibility=public`, `review_status=approved`는 PR 검토 대상으로 제출하는 공개 편집 기록의 필수 메타데이터다. 실제 공개 승인은 PR 검토 및 main 병합으로 이루어진다. 비공개 자료나 키, 개인정보를 저장하지 않는다.
- 과거 기록을 수정할 때는 기존 Git 이력을 보존하며 실제 원본 커밋·검토 근거를 기록한다. 새 측정/실험 결과는 출처, 입력, 환경, 재현 절차, 예상/실제 결과, 실패 조건 및 독립 검토를 포함하는 후속 스키마 확장과 승인 이후에만 등록한다.

## 재현·검토

1. `python tools/build.py`
2. `python -m unittest discover -s tests -v`
3. `node --check site/assets/frontier.js` 및 `node --check site/assets/evolution.js`
4. `node --test tests/*.test.cjs`
5. `python -m http.server 8000 --directory dist` 로 세 언어 페이지에서 메뉴, 검색, 상태 필터, 초기화, 앵커 링크, 모바일 폭과 테마를 확인한다. PWA 온라인 준비 후 오프라인으로 세 언어 및 `assets/evolution.json`을 확인한다.

JSON 내보내기는 세 언어 텍스트를 포함하며 기존 문서와 자료의 원문은 변경하지 않는다. 서비스 워커의 자산 허용 목록을 통해 HQ 내 JSON과 스크립트만 캐시한다. 외부 서비스·복구 페이지는 여전히 캐시하지 않는다. 운영 배포 및 실제 브라우저 검증은 PR/main에서 별도 수행한다.
