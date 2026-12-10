<p align="center"><img src="site/assets/mark.svg" width="90" alt="TeamProtoFelix HQ concept emblem"></p>
<h1 align="center">TeamProtoFelix — Project Headquarters</h1>
<p align="center"><strong>Beyond the Edge of Possibility</strong></p>
<p align="center">Research · Engineering · Imagination · Human–AI Collaboration</p>
<p align="center"><a href="https://teamprotofelix.github.io/">Visit HQ</a> · <a href="resources/PROJECTS.md">Project Directory</a> · <a href="docs/VISION.md">Vision & Principles</a> · <a href="docs/OPERATIONS.md">Operations</a></p>
<p align="center"><img src="site/assets/hero.webp" width="800" alt="Original abstract constellation artwork"></p>

[![Pages](https://github.com/teamprotofelix/teamprotofelix.github.io/actions/workflows/pages.yml/badge.svg)](https://github.com/teamprotofelix/teamprotofelix.github.io/actions/workflows/pages.yml) ![Version](https://img.shields.io/badge/version-0.1.0-blue)

## About / 소개

TeamProtoFelix HQ is a proposed account-level public portfolio and shared knowledge hub. It connects independent projects across IP examination, artificial intelligence, science, creative worlds, education, games and practical tools. It does not replace the individual repositories, services, or their own research and licensing boundaries.

**TeamProtoFelix HQ는 계정 전체의 공개 프로젝트를 탐색하고 공통 지식과 운영 자료를 축적하는 대표 홈페이지 및 저장소입니다.** MOIP Gateway가 AI 서비스 진입 관문이라면, 이곳은 개발 주체와 전체 프로젝트의 관계 및 공개 자료를 소개하는 상위 포트폴리오입니다. 이 사이트는 정부기관의 공식 홈페이지가 아닙니다.

## Explore the network / 주요 관문

| 프로젝트 | 역할 | 사이트 |
|---|---|---|
| [MOIP Gateway](https://github.com/teamprotofelix/MOIP_Gateway) | AI 서비스·연구 통합 관문 | [moip.ai.kr](https://moip.ai.kr/) |
| [EQAI Ecosystem](https://github.com/teamprotofelix/EQAI_Ecosystem) | 심사품질 생태계의 아키텍처와 지식 자산 | [ecosystem.moip.ai.kr](https://ecosystem.moip.ai.kr/) |
| [EQAI](https://github.com/teamprotofelix/eqai) | 심사품질 AI 서비스 허브 | [eqai.moip.ai.kr](https://eqai.moip.ai.kr/) |
| [Protofelix](https://github.com/teamprotofelix/protofelix) | AI 기억·추론·성찰·협업 연구 | [protofelix.moip.ai.kr](https://protofelix.moip.ai.kr/) |
| [CAIPEX](https://github.com/teamprotofelix/caipex) | 학술 연구·교류 포럼 | [caipex.site](https://caipex.site/) |
| [LOGOS-01](https://github.com/teamprotofelix/Logos_Symbolic_AI) | 공개 코드 기반 기호주의 AI 실험 | [logos.moip.ai.kr](https://logos.moip.ai.kr/) |
| [AI Spacetime Lab](https://github.com/teamprotofelix/AI_Spacetime_Lab) | 물리·시뮬레이션·AI 연구 | [spacetime.moip.ai.kr](https://spacetime.moip.ai.kr/) |
| [Creative LAB](https://github.com/teamprotofelix/Creative_LAB) | 인터랙티브 디지털 예술 | [creative-lab.moip.ai.kr](https://creative-lab.moip.ai.kr/) |
| [Games Collection](https://github.com/teamprotofelix/Games_Collection) | 게임·체험 포털 | [game-collection.moip.ai.kr](https://game-collection.moip.ai.kr/) |
| [Utility Nexus](https://github.com/teamprotofelix/Utility) | 브라우저 유틸리티 관문 | [util.moip.ai.kr](https://util.moip.ai.kr/) |

전체 공개 목록 50개(2026-12-10 스냅샷)는 [프로젝트 카탈로그](resources/PROJECTS.md)에서 확인할 수 있습니다. 분류와 요약은 HQ의 편집 관점이며, 주소는 원본 문서에서 확인한 값입니다. 현재 서비스 가용성, 성능, 제휴나 공식 권한을 보장하지 않습니다. 비공개 저장소는 목록에 포함하지 않습니다.

## Knowledge commons / 지식자료

| 문서 | 내용 |
|---|---|
| [VISION](docs/VISION.md) | 비전 및 공통 운영 원칙 초안 |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | 전체 연결 구조와 책임 경계 |
| [OPERATIONS](docs/OPERATIONS.md) | 빌드·배포·보호·이전·롤백 가이드 |
| [ROADMAP](docs/ROADMAP.md) | 발전 계획 및 완료 기준 |
| [DATA_POLICY](docs/DATA_POLICY.md) | 공개 데이터 검토와 비공개 정보 보호 |
| [PROJECTS](resources/PROJECTS.md) | 전체 공개 저장소 카탈로그 |
| [catalog.json](data/catalog.json) | 기계 판독 가능한 카탈로그 원본 |
| [CONTRIBUTING](CONTRIBUTING.md) | 기여 및 PR 검토 지침 |
| [CHANGELOG](CHANGELOG.md) | 버전 변경 이력 |

## Build / 빌드

Python 3.10+ (CI 3.12), Node.js는 JS 문법 검사에만 사용. npm 설치·API 키·CDN 없이 빌드합니다.

```sh
python tools/build.py
python -m unittest discover -s tests -v
node --check site/assets/app.js
python -m http.server 8000 --directory dist
```

Browse `http://localhost:8000/`. `dist/` is generated and not committed. Only `dist/` is deployed; documentation stays in the repository, with public links from the site. All public catalog entries are rendered at build time, so the website remains readable without JavaScript.

Edit `data/catalog.json`, then run `python tools/build.py --update-catalog` to regenerate the Markdown index and build the site. Commit the JSON and generated Markdown together.

## Deployment / 배포

Upload all extracted files to the `main` root, including `.github/workflows/pages.yml` (create manually if the browser omits dotfiles). In **Settings → Pages → Source**, select **GitHub Actions**. Keep the user-site custom domain empty if using `teamprotofelix.github.io`; `moip.ai.kr` belongs to `MOIP_Gateway`. Run the workflow on main. See [operations](docs/OPERATIONS.md).

The workflow validates pull requests and deploys only main. It detects SHA-1/SHA-256 and checks the checked-out commit against the triggering commit, following the MOIP Gateway deployment fix. No GitHub changes are made by this distribution.

## Responsible publication / 공개 원칙

Research prototypes are not proven scientific findings; fictional worlds are not statements about real-world entities or AI consciousness. Intellectual-property materials are not official administrative decisions, and financial education does not provide investment advice. Each repository retains its own license, provenance, and usage conditions. This repository does not grant licenses to linked projects. The HQ's own licensing choice is left to the maintainer.
