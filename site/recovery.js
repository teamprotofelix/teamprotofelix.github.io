'use strict';
(() => {
 const button=document.querySelector('#recover'),state=document.querySelector('#recovery-state');
 if(!button||!state||!window.isSecureContext||!('serviceWorker' in navigator)||!('caches' in window))return;
 const scope=new URL('./',location.href).href,script=new URL('sw.js',scope).href,prefix='tpf-hq:'+scope+':';
 button.disabled=false;state.textContent='준비 완료 · 초기화 버튼을 눌러 실행하세요.';
 button.addEventListener('click',async()=>{
  button.disabled=true;
  try{
   const regs=await navigator.serviceWorker.getRegistrations();
   for(const reg of regs){const workers=[reg.active,reg.waiting,reg.installing].filter(Boolean);if(reg.scope===scope&&workers.length&&workers.every(w=>w.scriptURL===script))await reg.unregister();}
   const keys=await caches.keys();await Promise.all(keys.filter(k=>k.startsWith(prefix)).map(k=>caches.delete(k)));
   state.textContent='HQ 초기화 요청 완료. 이 페이지를 포함한 HQ 탭·앱을 모두 닫고 온라인 상태에서 다시 여세요. 브라우저가 등록 제거를 마치면 최신 사이트를 다시 저장합니다.';
  }catch(err){state.textContent='초기화 실패. 브라우저의 개발자 도구에서 HQ 서비스 워커만 제거하세요.';button.disabled=false;}
 });
})();
