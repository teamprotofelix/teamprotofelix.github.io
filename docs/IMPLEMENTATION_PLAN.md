# TeamProtoFelix HQ — Beyond Human Boundaries

> v0.2.0에 보존한 원래 발전 계획(2026-12-10). 아래의 기준선·완료 상태는 계획 작성 당시의 기록이다. 현재 진행 상태는 [ROADMAP](ROADMAP.md)과 [CHANGELOG](../CHANGELOG.md)를 참고한다.

범학문적 인간–AI 공동 탐구 본부 발전 계획서 · 제안 v1.0

- 작성일: 2026-12-10 (KST)
- 대상: https://github.com/teamprotofelix/teamprotofelix.github.io
- 기준: main `d06cab60518609d58ef941493949cf39f1e412b9`, HQ v0.1.0
- 목적: 향후 버전별 바이브 코딩 프롬프트 및 PR의 요구사항·검수 기준으로 사용
- 상태: 계획안. 실제 구현, PR 생성, 배포 변경은 수행하지 않음.

## 1. 정체성 선언

**Beyond Human Boundaries — 인간 지성의 경계를 넘어**

TeamProtoFelix는 AI와 코딩을 탐구의 도구로 활용하여 인간의 지적 한계를 확장하고 새로운 가능성을 개척하는 범학문적 연구·창작팀이다. 특허와 지식재산, 공공행정, 현대물리학, 인공지능, 금융, 게임, 디자인, 미학, 기호학, 심리학, 가상 세계와 철학을 포함하되 어떠한 분야에도 스스로를 제한하지 않는다.

AI는 탐구 파트너이며, 코드는 생각을 실험 가능한 형태로 구현하는 언어이다. 인간과 AI는 질문하고 가설을 세우고 구현하고 검증하며 다시 질문한다. 이러한 공동 탐구를 통해 지식과 창조의 새로운 가능성에 도전한다.

**Explore Everything. Question Everything. Create Beyond.**

English positioning: *TeamProtoFelix is a transdisciplinary research and creation team exploring the frontiers of human knowledge through AI and code. Across science, public administration, intellectual property, finance, art, cognition, games and imagined worlds, we turn questions into experiments and ideas into experiences. We aim to expand the boundaries of human understanding, not to claim that those boundaries have already been surpassed.*

기존 슬로건 Beyond the Edge of Possibility는 브랜드의 연속성을 위해 보조 문구로 보존할 수 있다. Beyond Human Boundaries는 신규 대표 슬로건 제안이다.

## 2. 기준선과 변경 원칙

GitHub API로 확인한 기준 커밋의 VERSION은 0.1.0이다. 최근 Actions 실행 48509271268 및 48509261742는 성공으로 보고됐다. main은 API상 보호되지 않은 상태였다. 실제 브라우저 접속, 최신 사이트 외부 링크의 가용성은 이번 계획에서 별도 검증하지 않았다.

- 기존 README는 HQ를 공개 포트폴리오와 공통 지식 허브로 정의한다.
- site/index.template.html은 Hero → 분야 → 주요 프로젝트 → 전체 목록 → 지식자료 순서의 단일 페이지이다.
- data/catalog.json은 공개 저장소 50개, 단일 category 7개, title, summary, website, github, source, featured 등을 관리한다. 5개는 상세 미확인이다. 이 수치는 저장된 스냅샷이며 계정의 현재 전체 공개 저장소 수를 다시 조사한 결과는 아니다.
- tools/build.py는 정적 HTML, JSON, CSV, resources/PROJECTS.md를 카탈로그로부터 생성/검증한다. tests/test_build.py에는 10개 검증 메서드가 있다.
- GitHub Actions는 SHA-1/256 판별, 커밋 일치 검증, Python 빌드, 테스트, JS 검사, main 전용 배포를 수행한다.
- 기존 프로젝트 저장소, 도메인, 공개 카탈로그 URL, 검색 및 테마, 다운로드, JS 없는 읽기 기능을 보존한다. dist는 커밋하지 않는다.
- MOIP Gateway는 서비스 관문, EQAI Ecosystem은 심사품질 영역 설계도, Protofelix는 AI 기억·추론·공동 창조 연구 프로젝트, HQ는 모든 분야의 연구 방향·공통 지식·탐색 본부이다. 조직 지휘권이나 실제 API 연동을 뜻하지 않는다.
- 전면 프레임워크 이전, 백엔드, 외부 LLM API 도입은 초기 범위에서 제외한다.

## 3. 홈페이지 정보 구조

1. **Home / Frontier**: 기존 성좌형 시각 스타일을 계승한 Hero, 대표 슬로건, 팀 정체성, '탐구 분야'와 '연구 질문' 두 CTA.
2. **Mission / Manifesto**: 무엇을 왜 탐구하는가, AI와 코딩의 역할, 분야의 경계를 넘는 이유, 근거와 책임의 원칙.
3. **Research Atlas**: 학문 분야 다중 태그 지도. 기존 카탈로그 7개 분류는 하위 탐색 옵션으로 유지한다.
4. **Question Lab**: 프로젝트가 무엇인지보다 어떤 질문을 탐구하는지 먼저 소개. 질문, 방법, 증거, 관련 프로젝트, 현재 단계, 한계.
5. **Projects**: 기존 50개 카탈로그 및 주요 카드, 이름·분야·방법·상태 검색. 프로젝트별 사이트 및 저장소 링크 유지.
6. **Knowledge Commons**: 헌장, 방법론, 재현 기록, 공개 연구 자료, 기술 패턴, 연구 노트, 실패 기록, 문서 출처.
7. **Evolution Log**: 연구 질문과 구현, 테스트, 발견, 실패 및 재검증을 릴리스와 연결하는 기록.
8. **About & Participate**: 참여 방법, 기여 원칙, 팀의 비공식·독립적 성격, GitHub 링크.

초기에는 기존 단일 페이지 앵커 구조를 유지하고, 이후 /research/, /questions/, /library/ 같은 별도 페이지를 생성한다. 실제 메뉴는 Home · Mission · Research · Projects · Knowledge 정도로 간결하게 유지한다.

## 4. 연구 분야와 기존 프로젝트 연결 예시

분류는 제안이며 복수 분야에 속할 수 있다. 프로젝트의 존재는 카탈로그로 확인했고, 연구 질문·분야 매핑은 HQ의 편집 제안이다. 미확인 프로젝트에 연구 성과를 부여하지 않는다.

| 연구 분야 | 기존 프로젝트 연결 예시 | 탐구 질문 |
|---|---|---|
| 지식재산·법·제도 | eqai, peqrule, AI_Invention_Office, markush | AI는 근거 기반 심사 판단을 어떻게 보조할 수 있는가? |
| 공공행정·거버넌스 | dummy, moipharmony, EQAI_Ecosystem | 업무 연속성과 판단의 일관성을 어떻게 높이는가? |
| AI·인지·추론 | protofelix, Logos_Symbolic_AI, DangDang_internet | 기억·규칙·추론·협업을 어떻게 구성하고 검증하는가? |
| 현대물리학·수학 | AI_Spacetime_Lab | 시공간·인과·정보 전달을 계산 실험으로 탐구할 수 있는가? |
| 심리·철학·기호학 | layer, Creative_LAB, MyrMyL, protofelix | 기호·기억·지각과 의미의 관계를 어떻게 표현하고 실험하는가? |
| 디자인·예술·미학 | Creative_LAB, MyrMyL, thumbnail | 상호작용과 생성적 코딩이 새로운 미적 경험을 만들 수 있는가? |
| 가상 세계·세계관 | AstraHo, MarieWorld, Jarvis_Astraho, SkuldLab, asteria_bridge | 세계의 규칙, 공간, 서사, 행위자를 어떻게 설계하는가? |
| 금융·경제·의사결정 | Chart-Edu, Cafe_BARA_Tycoon(게임 모형) | 불확실성과 위험을 어떻게 학습하고 모델링하는가? |
| 게임·교육·시뮬레이션 | Games_Collection, Serena_Nihongo_Arcade, Game_EQ_Skill | 상호작용과 피드백은 어떻게 학습을 촉진하는가? |
| 실용공학·일상 | Utility, Imgcomp, movimgcomp, Orchid | 반복적 문제를 코드로 어떻게 해결할 수 있는가? |

새로운 분야는 등록 규칙을 통해 추가한다. 특히 기호학·심리학 등은 현재 연결된 작품/실험의 탐구 관점이며, 독립 학문적 검증을 완료했다는 의미는 아니다.

## 5. 공동 연구 방법론 — TPF Inquiry Loop (제안)

ASK → MODEL → BUILD → TEST → REFLECT → SHARE → ASK

- ASK: 질문·문제·가치·성공 조건을 정의한다.
- MODEL: 개념, 가설, 데이터, 비교 기준, 반증 조건을 구성한다. 창작은 의도와 세계 규칙을 기록한다.
- BUILD: AI와 코딩으로 프로토타입/시뮬레이션/창작물을 구현한다.
- TEST: 영역별 적합한 검증을 수행한다. 과학은 수치·재현·반증, 법/행정은 근거 및 전문가 검토, 게임은 동작·사용성, 미학은 설계 의도·경험 기록, 금융은 가정·위험·비용·검증 편향을 고려한다.
- REFLECT: 실패, 불확실성, 한계, 예상 밖의 결과를 기록하고 수정한다.
- SHARE: 공개 가능한 지식, 코드, 버전, 재현 절차와 출처를 공유한다.

모든 실험이 과학적 검증을 요구하는 것은 아니다. 창작과 측정의 기준을 구분하며 AI의 의식이나 공식 기관 권한을 단정하지 않는다.

## 6. 데이터 및 지식 아키텍처

기존 data/catalog.json의 필드/ID는 유지한다. 단계적으로 별도 데이터와 연결 키를 도입한다.

- data/domains.json: id, ko/en/ja 표시명(번역 단계부터), description, sort_order.
- catalog 프로젝트 확장: domains[], methods[], stage, evidence_refs[], source_refs[], reviewed_at. category는 기존 호환성 유지. 상세 미확인 항목에는 unknown과 빈 배열 사용.
- data/questions.json: id, title, question, domain_ids[], project_ids[], approach, stage, evidence_refs[], limitations.
- data/resources.json: id, title, type, path_or_url, source, revision, published_at, visibility, review_status.
- data/relations.json: from, to, relation_type, rationale, evidence_ref. 관계 유형은 thematic / documented / proposed. 실제 연동은 근거가 있을 때만 별도 표기.
- data/evidence.json: id, kind, source_url, source_commit(가능시), checked_at, method, result_summary, limitations.

상태는 VISION(목표), CONCEPT(개념), PROTOTYPE(초기 구현), MEASURED(조건이 기록된 측정), NARRATIVE(창작 설정), UNKNOWN(미확인). 서비스 가용성은 별도 필드로 관리하며, 과학적 타당성과 구분한다. 복수 태그 통계는 중복 집계 가능성을 명시한다.

예시: Logos_Symbolic_AI는 AI·인지와 기호학을 연결할 수 있다. 실제 구현 범위는 해당 README/버전 근거에 연결하고, 인간과 동등한 지능 달성 같은 주장을 만들지 않는다.

지식 파일은 공통 원칙과 인덱스만 HQ에 보관하고 개별 프로젝트 원본은 링크로 연결한다. 공개 자료에 비공개 저장소명, 내부 업무정보, 개인정보, 인증정보를 넣지 않는다. 금융은 교육·연구와 실제 자문/수익 보장을 구분하고, 행정은 공식 권한과 독립 연구를 구분한다.

## 7. 단계별 PR 로드맵

실제 PR 번호는 GitHub 생성 시 부여된다. 아래 버전은 제안이며 자동으로 배포하거나 확정하지 않는다.

### v0.2.0 — Identity & Manifesto (첫 PR, 최우선)
- README.md, docs/VISION.md, docs/ROADMAP.md, docs/ARCHITECTURE.md, site/index.template.html, site/assets/style.css, VERSION, CHANGELOG.md 갱신.
- 신규 docs/CHARTER.md, docs/RESEARCH_METHOD.md, docs/IMPLEMENTATION_PLAN.md(본 계획을 정리해 반영).
- 메인 Hero, Mission/Manifesto, Inquiry Loop 영역, 카탈로그보다 철학을 먼저 보여주는 편집 순서.
- 기존 카탈로그와 검색, 필터, 주소, 테마, 이미지, CSV, JSON을 보존한다. 필요시 build 리소스 링크 추가.
- 기본 한국어+핵심 영문 브랜드 문구; 본격 다국어는 후속 버전.
- 종료 기준: 사용자의 분야와 목표가 README/비전/Hero에서 모순 없이 확인되고 50개 기존 항목의 ID 및 URL이 보존된다. 기존 10개 테스트 및 새 섹션/문서 링크/버전 동기화 테스트 통과. PC/모바일/테마/키보드/JS-off 확인. PR에서 배포하지 않는다.

### v0.3.0 — Research Atlas & Question Lab
- data/domains.json, data/questions.json, catalog 스키마·마이그레이션, builder, 필터 JS, 문서 카탈로그 갱신.
- 연구 분야 복수 태그와 탐구 질문(초기 10개 안팎의 편집 초안, 사실과 가설 구분). 프로젝트별 '무엇을 탐구하는가' 표시. 정적 연구 지도와 접근 가능한 목록을 동시에 제공.
- 종료 기준: 기존 ID/URL 손실 0, 미확인 항목은 미확인 상태 유지, 관계 대상 유효성 100%, 중복·존재하지 않는 ID·금지 URL 검증, CSV/JSON/MD와 HTML 카탈로그 일치. 모든 필터에서 결과 수·빈 상태 정확.

### v0.4.0 — Knowledge Commons & Evidence
- data/resources.json, data/evidence.json, 자료 인덱스·연구 노트/실험/실패 기록 템플릿, 공개 승인 정책, 웹 자료 탐색 페이지.
- 각 자료에 출처/버전/상태/한계/권한 표기. 원본 복제보다 원본 링크 우선. 공개 검토 전에는 배포하지 않는다.
- 종료 기준: 공개 자료 메타데이터 누락 0, 링크/ID 정합성, Markdown·사이트 일치, 미검토·비공개 자료 빌드 산출물 유출 0, 적절한 출처와 한계 표시.

### v0.5.0 — Connected Intelligence
- data/relations.json, 근거·주제 기반 관계 지도, 공개 저장소 변경 감지와 승인형 갱신 제안, 링크 점검 도구 및 리포트.
- 실시간 API 없이도 사이트 표시. 수집 실패 시 검토된 스냅샷 유지, private metadata 수집/출력 방지, 권한 최소화. 자동 병합/배포는 금지하고 변경은 검토 PR로 관리.
- 종료 기준: 공개 전용 데이터, 관계 유형 구분, 삭제/비공개 전환 대응 정책, 네트워크 오류·리디렉션·429·타임아웃 테스트, 점검 시각과 상태 표시.

### v0.6.0 — Global Frontier
- 한국어·영어·일본어 핵심 화면 및 번역 사전, 언어 선택/저장, 접근성 점검, 각 분야의 개념 시각화와 WebP 최적화.
- 종료 기준: 언어별 핵심 콘텐츠 완결성, html lang/메타/대체 텍스트, 테마 대비 WCAG AA 목표, 360/390/768/1440px 화면, 키보드·동작 감소·JS-off 폴백 검증. 미번역 연구 원문은 언어 명시.

### v0.7.0 — Evolution Observatory
- 프로젝트별 릴리스/연구 기록, 질문→실험→증거→수정 연결, 실패 기록, 공개 자료 갱신 이력 및 회귀 테스트 강화.
- 종료 기준: 기록 출처와 날짜, 측정/창작/계획 구분, 오래된 기록 표시, 최신성 오인 금지, 검토 기록과 재현 방법 연결.

### v1.0.0 — Federated Research Headquarters
- 헌장 검토·확정, 기여 규칙·라이선스 결정(소유자 승인), 운영/보안/접근성/재현성/릴리스 감사.
- 종료 기준: 주요 분야 탐색과 질문·자료·프로젝트 상호 연결, 필수 CI 통과, main 보호 적용 확인, 실제 Pages 및 모바일 브라우저 확인, 문서화된 롤백, 공개 범위 감사, P0/P1 미해결 0.

## 8. 디자인 방향

기존 네이비·청록 성좌 스타일을 유지하면서 여러 학문이 연결되는 Knowledge Constellation 개념을 확장한다. 대표 시각은 인간의 질문과 AI/코드라는 탐구 도구에서 서로 다른 분야로 뻗어가는 네트워크이다. 화면은 학술 연구소와 창작 갤러리의 중간 지향. 정부 공식 로고 또는 검증되지 않은 기관·학위·성과 표현은 금지한다.

초기 PR은 기존 hero.webp 및 카테고리 WebP를 재사용한다. 후속 PR에서 현대물리학, 기호·인지, 공공제도, 게임·예술 등 구체적 주제의 독창적 시각 자료를 제작한다. 이미지 생성 모델 접근이 없으면 프로그래밍 그래픽을 사용하고 제작 방식을 공개한다. 이미지 라이선스·출처·대체 텍스트 기록. 대표 이미지 목표 1600×900, 카드 960×540 내외, WebP 최적화, 지연 로딩, 모바일 용량과 대비 측정. 인터랙티브 지도는 정적 목록을 대체하지 않는다.

## 9. 공통 CI 및 운영 기준

- 기존 Python 3.10+ 정적 빌드, Node JS 문법 검사, SHA 형식 자동 판별 및 기대 커밋 확인 유지.
- 기존 테스트 10개를 회귀 기준으로 사용하고 각 기능에 단위/통합 테스트 추가. Python 실행은 최적화 옵션으로 assert를 제거하지 않는다.
- `python tools/build.py --update-catalog` (데이터 변경 시), `python tools/build.py`, `python -m unittest discover -s tests -v`, `node --check site/assets/app.js` 실행. 생성 MD의 변경은 검토 후 커밋.
- PR: 검증만 수행. main: 검증 후 Pages 배포. .github/workflows/pages.yml은 불필요하게 재작성하지 않는다. PR은 변경 파일만 포함, 기존 파일 삭제는 사유 명시. 브라우저 테스트 결과와 검증 한계 첨부.
- main 보호 Ruleset(필수 PR, build 검사, force-push/삭제 차단 등)을 소유자가 설정하도록 권고. 실제 GitHub 권한/설정은 PR로 변경할 수 없을 수 있다.
- 기본 도메인 teamprotofelix.github.io 유지. MOIP Gateway, EQAI 등 다른 레포의 CNAME/DNS를 변경하지 않는다.
- 장애 시 이전 정상 커밋을 revert PR로 복원, 기존 Pages 설정 유지. 실제 외부 링크/도메인 가용성은 별도 테스트 결과로 기록.

## 10. 다음 바이브 코딩 프롬프트 작성 지침

첫 요청은 v0.2.0 Identity & Manifesto로 한정한다. 기준 main을 다시 조회하고 변경 파일 목록과 실제 현재 버전을 검증한다. 본 문서의 정체성 및 방법론을 반영하되 실제 연구 성과를 새로 만들어내지 않는다. GitHub에서 PR을 생성하거나, 사용자 요청 방식에 맞춰 변경 파일만 담은 ZIP을 제공한다. 운영 main 직접 수정/병합은 별도 명시 요청이 있을 때만 진행한다. 테스트와 실패 사항을 기록하고, 배포는 사용자 검토 및 main 병합 이후 확인한다.

## 11. 참고 원본

- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/README.md
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/docs/VISION.md
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/docs/ROADMAP.md
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/data/catalog.json
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/site/index.template.html
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/tools/build.py
- https://github.com/teamprotofelix/teamprotofelix.github.io/blob/d06cab60518609d58ef941493949cf39f1e412b9/tests/test_build.py
- https://github.com/teamprotofelix/teamprotofelix.github.io/actions/runs/48509271268

정체성의 핵심은 사용자가 제공한 설명에 근거한다. 슬로건, 연구 분류, 데이터 스키마, Inquiry Loop, PR 버전 및 완료 기준은 본 계획에서 제안한 설계이며 확정된 조직 정책이나 이미 구현된 기능이 아니다.
