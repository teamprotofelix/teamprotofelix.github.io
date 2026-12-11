# HQ PWA 업데이트 및 긴급 복구

운영 주소: https://teamprotofelix.github.io/ — 다른 프로젝트나 `moip.ai.kr` DNS를 변경하지 않는다.

## 1. 배포 확인

Actions의 main build/deploy가 모두 성공했는지 확인한다. 새 브라우저 프로필 또는 DevTools Network에서 `index.html`, `sw.js`, `manifest.webmanifest`를 조회하고 버전·응답을 대조한다. HTML에 새 버전 표시가 있는지 확인한다. 이미 설치된 앱에서는 기존 cache-first snapshot이 표시될 수 있다.

## 2. 일반 업데이트

인터넷에 연결하고 기존 앱의 하단 PWA 영역에서 새 버전 적용 버튼을 누른다. v0.4.0부터 업데이트 확인 버튼과 준비 완료 안내가 제공된다. 모든 파일 사전 저장이 완료되어야 대기 worker가 활성화된다. 이전 탭·앱을 모두 닫고 다시 열어도 자연 갱신될 수 있다. 실제 동작은 브라우저별로 확인한다.

## 3. 특정 기기 복구

1. 다른 HQ 탭 및 설치 앱을 모두 닫고 온라인 상태에서 [복구 페이지](https://teamprotofelix.github.io/recovery.html)를 연다. 이 페이지와 `recovery.js`는 HQ 캐시에 넣지 않는다.
2. 초기화 버튼을 직접 누른다. 현재 scope와 정확한 `sw.js` 경로에 일치하는 등록만 제거 요청하고 `tpf-hq:<scope>:` 캐시만 삭제한다. 다른 프로젝트 등록·캐시·localStorage·쿠키는 건드리지 않는다.
3. 복구 페이지도 닫고 HQ를 다시 연다. 새 버전 및 오프라인 준비 상태를 확인한다. 첫 접속은 온라인이어야 한다. 앱 아이콘 자체는 제거하지 않는다.
4. 복구 페이지를 사용할 수 없으면 Chrome/Edge DevTools → Application → Service Workers에서 해당 HQ root scope의 `/sw.js`만 Unregister하고 Cache Storage의 `tpf-hq:https://teamprotofelix.github.io/:` 접두어 캐시만 삭제한다. 다른 앱의 데이터를 삭제하지 않는다. 브라우저 프로필마다 별도 실행이 필요하다.

## 4. 운영 차원의 긴급 중단/롤백

단순히 `sw.js`를 삭제하거나 v0.2.0으로 되돌리는 것은 이미 등록된 worker를 제거하지 못할 수 있다. 우선 정상 스냅샷으로 복구하는 PR을 만들고 같은 URL에 새 worker를 배포한다. 완전히 중단해야 하면 다음을 별도 긴급 PR로 검토한다: 새 HTML의 manifest/PWA 등록 스크립트 참조 제거, `tools/retire_worker.js`를 `dist/sw.js`로 복사하도록 build 마지막 단계 변경, recovery 페이지 유지, CI의 active-mode worker 테스트를 retirement 전용 검증으로 조정. 퇴역 worker는 설치 시 대기 없이 활성화하고 HQ 전용 캐시를 삭제하고 자신만 등록 해제하며 fetch를 가로채지 않는다. 새 HTML이 실제 배포되었는지 확인하고 구 캐시 탭에서 재등록 경쟁이 없도록 앱을 모두 닫는다. 모든 기기의 갱신을 보장할 수 없으므로 퇴역 파일은 충분히 유지하고 사용자 복구를 안내한다. 정상 운영 코드에는 이 모드를 자동으로 적용하지 않는다.
