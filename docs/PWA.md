# TeamProtoFelix HQ · PWA

v0.4.0 · 기본 운영 주소 https://teamprotofelix.github.io/ · HTTPS 필요 (로컬 검증은 localhost).

## 설치

- Chrome/Edge 등 설치를 지원하는 브라우저: 주소창이나 메뉴의 앱 설치 기능을 사용한다. `beforeinstallprompt` 이벤트가 제공되면 HQ의 앱 설치 버튼도 활성화된다. 이벤트가 없는 브라우저에서는 안내만 제공한다.
- iPhone/iPad Safari: 공유 → 홈 화면에 추가 (지원 OS 및 브라우저 버전에 따라 다름).
- 앱 모드에서는 주소창 없는 standalone 표시를 요청한다. 설치 승인과 실제 아이콘 렌더링은 OS/브라우저가 결정한다.

## 공식 로고

`site/assets/icons/official-logo.webp`는 사용자가 제공한 720×720 공식 로고 원본이다. PNG 192×192 및 512×512, Apple touch 180×180, maskable 512×512를 제공한다. 일반 아이콘은 원본 비율과 도안을 유지해 축소했으며 maskable은 안전 여백을 추가했다. 기존 사이트의 브랜드 및 성좌 그래픽은 바꾸지 않는다. 변환에 Pillow를 사용하지만 빌드에는 Pillow가 필요하지 않다. v0.4.0에서는 기존 아이콘을 변경하지 않는다.

## 오프라인 범위와 업데이트

- 최초 온라인 접속 후 service worker 설치와 캐싱이 성공해야 한다. HQ의 HTML, CSS, JS, 로고·WebP, 카탈로그 JSON/CSV, 분야·질문·공개 자료·문서 근거 JSON만 사전 저장한다. 검색·분류·질문·문서 근거 탐색은 네트워크 없이도 작동하도록 정적 HTML과 로컬 JS를 사용한다.
- 외부 서비스, GitHub 문서, 다른 GitHub Pages 프로젝트, 임의 URL·API·사용자 데이터는 캐싱하지 않는다. 사용자의 다른 동일 출처 프로젝트 사이트 경로를 가로채지 않는다. 캐시에는 공개 정적 산출물만 있다.
- 빌드 산출물 및 worker 템플릿 내용의 해시를 사용해 캐시를 구분한다. 새 worker는 모든 파일이 준비된 후 대기한다. 열린 앱 탭을 모두 닫아 자연 업데이트하거나 새 버전 적용 버튼을 누른다. 업데이트 적용 시 기존 HQ 탭이 새로고침될 수 있다. 새 버전 활성화 후 같은 HQ scope의 이전 캐시만 정리한다. v0.4.0은 업데이트 확인 버튼과 준비 완료 안내를 추가한다.
- 저장소 삭제, 브라우저 데이터 정리, 저장 용량 제한 또는 캐시 퇴거 시 재접속이 필요할 수 있다. 오프라인 저장은 영구 보장되지 않는다. 설치나 캐시 초기화 실패 시 일반 웹으로 사용한다.
- 기존 `moip.ai.kr` 등의 DNS/서비스 워커는 변경하지 않는다. PWA는 이 HQ 자체에만 적용된다.

## 복구

[앱 복구 페이지](https://teamprotofelix.github.io/recovery.html)는 캐시에서 제외된다. 사용자 동작으로 HQ 등록과 전용 캐시만 초기화한다. 실제 서비스 워커 중단 및 롤백은 [PWA_RECOVERY](PWA_RECOVERY.md)의 절차를 따른다. 단순히 sw.js를 삭제하지 않는다.

참고: [MDN — Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable).
