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

`data/catalog.json` + `data/domains.json` + `data/questions.json` + `data/resources.json` + `data/evidence.json` → `tools/research.py`·`tools/knowledge.py` 검증 → `tools/build.py` → 정적 HTML·공개 JSON/CSV 및 해시 기반 서비스 워커 → `dist/` → GitHub Pages. 세 Markdown 인덱스도 같은 데이터로 생성하고 불일치 시 빌드를 실패시킨다. README와 `docs/`, 연구 기록 양식은 GitHub에서 제공한다.

카탈로그는 저장소의 공개 상태와 문서 내용을 수동 검토한 스냅샷이다. 런타임 API 호출 없이 탐색이 가능하다. 자동 동기화는 향후 별도 PR 검토 방식으로만 도입한다.

## 연구 본부로의 발전

v0.2.0은 [비전](VISION.md), [헌장 초안](CHARTER.md), [TPF Inquiry Loop](RESEARCH_METHOD.md)를 홈페이지의 Mission 및 Method 섹션과 연결한다. 기존 7개 카테고리는 저장소 탐색용 분류로 유지한다. 특허, 공공행정, 현대물리학, 금융, 미학, 기호학, 심리학 등 연구 분야는 열려 있으며 이 분류와 동일하지 않다. v0.3.0에서는 다중 분야 태그와 질문을 별도 데이터로 도입한다. v0.4.0은 [공개 문서 근거](KNOWLEDGE_POLICY.md)를 고정 출처와 연결한다. 관계 지도와 연구 진화 기록은 후속 버전에서 단계적으로 연결한다. 상세 내용은 [구현 계획](IMPLEMENTATION_PLAN.md)을 참조한다.

## 연구 및 PWA 확장

질문과 프로젝트는 주제 기반 연결이며 문서 근거를 연결해도 실측 상태로 승격되지 않는다. `site/sw.template.js`는 공개 산출물만 지정한 해시 기반 worker로 변환되며 외부 서비스 및 다른 프로젝트 경로를 가로채지 않는다. `recovery.html`과 `recovery.js`는 사전 캐시에서 제외한다. 정상 운영 산출물에 긴급 퇴역 템플릿을 포함하지 않는다. [PWA 정책](PWA.md) · [복구 절차](PWA_RECOVERY.md).

## v0.5.0 지식망

`tools/constellation.py`는 검토된 메타데이터와 `data/relations.json`을 대조하여 `dist/graph.json`과 정적 탐색 UI 및 관계 인덱스를 생성한다. 주제·문서·제안 관계는 별도로 표시한다. 공개 점검 도구는 빌드와 분리되며 승인된 `data/link_snapshot.json`만 웹에 표시한다. [운영 정책](CONNECTED_INTELLIGENCE.md).

## v0.6.0 Global Frontier

`tools/frontier.py`는 검증된 기존 한국어 HTML과 `data/translations.json`에서 3개 정적 언어 화면을 생성한다. ID와 URL, 공개 원본 데이터 및 근거 수준은 동일하다. `site/assets/frontier.js`가 언어 선택·저장·내비게이션·실시간 메시지를 지원한다. 기존 캐시의 명시적 허용 목록에 언어별 HTML을 추가하며 원본 복구 페이지는 네트워크 전용으로 유지한다. [번역 및 접근성 정책](GLOBAL_FRONTIER.md).

## v1.0.0 Federated Research Headquarters

The explorer is generated after localization and observatory passes from the validated graph, approved records and document allowlist. See [Federated HQ](FEDERATED_HEADQUARTERS.md).
