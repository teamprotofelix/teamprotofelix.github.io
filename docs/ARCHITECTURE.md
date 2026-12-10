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
| TeamProtoFelix HQ | 계정 전체 포트폴리오, 공통 지식 및 운영 문서 | 프로젝트의 런타임을 실행하지 않음 |
| MOIP Gateway | AI 서비스 진입점 | 개별 서비스 권한·데이터는 각 시스템에 귀속 |
| EQAI / EQAI Ecosystem | 심사품질 서비스 / 생태계 지식 구조 | 공식 심사 결정기관이 아님 |
| 개별 연구·창작·교육·도구 | 각자의 구현, 검증, 운영 | 자체 라이선스 및 변경 절차 |

## 빌드 데이터 흐름

`data/catalog.json` + `site/index.template.html` + `site/assets/` → `tools/build.py` → `dist/` → GitHub Pages. README와 `docs/`는 GitHub에서 제공한다. 공개 CSV·JSON만 웹 산출물에도 포함한다.

카탈로그는 저장소의 공개 상태와 문서 내용을 수동 검토한 스냅샷이다. 런타임 API 호출 없이 탐색이 가능하다. 자동 동기화는 향후 별도 PR 검토 방식으로만 도입한다.
