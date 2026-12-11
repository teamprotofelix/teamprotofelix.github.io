# Architecture · 프로젝트 연합 구조

```mermaid
flowchart TD
  HQ[TeamProtoFelix HQ] --> MG[MOIP Gateway]
  HQ --> AI[AI and science]
  HQ --> ART[Creative worlds]
  HQ --> EDU[Learning and games]
  HQ --> UT[Utilities]
  MG --> EQ[EQAI portal]
  HQ --> ECO[EQAI Ecosystem]
  ECO -. documents .-> EQ
  HQ --> CAI[CAIPEX scholarly forum]
  HQ --> K[Shared public knowledge]
```

이 지도는 탐색 구조의 제안이다. 실제 API 연동, 조직 지배관계 또는 공식 제휴를 의미하지 않는다.

| 층 | 역할 | 경계 |
|---|---|---|
| TeamProtoFelix HQ | 범학문적 연구 방향, 공개 프로젝트, 공통 지식 및 운영 문서 | 프로젝트의 런타임을 실행하지 않음 |
| MOIP Gateway | AI 서비스 진입점 | 개별 서비스 권한·데이터는 각 시스템에 귀속 |
| EQAI / EQAI Ecosystem | 심사품질 서비스 / 생태계 지식 구조 | 공식 심사 결정기관이 아님 |
| 개별 연구·창작·교육·도구 | 각자의 구현, 검증, 운영 | 자체 라이선스 및 변경 절차 |

## 빌드 데이터 흐름

`data/catalog.json` + `site/index.template.html` + `site/assets/` → `tools/build.py` → `dist/` → GitHub Pages. README와 `docs/`는 GitHub에서 제공한다. 공개 CSV·JSON만 웹 산출물에도 포함한다.

카탈로그는 저장소의 공개 상태와 문서 내용을 수동 검토한 스냅샷이다. 런타임 API 호출 없이 탐색이 가능하다. 자동 동기화는 향후 별도 PR 검토 방식으로만 도입한다.

## 연구 본부로의 발전

v0.2.0은 [비전](VISION.md), [헌장 초안](CHARTER.md), [TPF Inquiry Loop](RESEARCH_METHOD.md)를 홈페이지의 Mission 및 Method 섹션과 연결한다. 기존 7개 카테고리는 저장소 탐색용 분류로 유지한다. 특허, 공공행정, 현대물리학, 금융, 미학, 기호학, 심리학 등 연구 분야는 열려 있으며 이 분류와 동일하지 않다. v0.3.0에서는 다중 분야 태그와 질문을 별도 데이터로 도입하고, 이후 자료·근거·관계·연구 진화 기록을 단계적으로 연결한다. 상세 내용은 [구현 계획](IMPLEMENTATION_PLAN.md)을 참조한다.

## v0.3.0 연구 및 PWA 확장

`data/domains.json`, `data/questions.json` 및 `catalog.json`의 다중 태그를 `tools/research.py`에서 검증한다. 질문과 프로젝트는 주제 기반 연결이며 evidence registry는 v0.4.0에서 구현한다. 정적 빌드가 HTML, JSON, CSV, Markdown 인덱스를 일치시킨다. `site/sw.template.js`는 공개 산출물만 지정한 해시 기반 worker로 변환되며 외부 서비스 및 다른 프로젝트 경로를 가로채지 않는다. [PWA 정책](PWA.md).
