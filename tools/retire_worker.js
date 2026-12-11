'use strict';
// Emergency template ONLY. Not included in normal Pages output.
const prefix='tpf-hq:'+self.registration.scope+':';
self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  await Promise.all((await caches.keys()).filter(k=>k.startsWith(prefix)).map(k=>caches.delete(k)));
  await self.registration.unregister();
})()));
// No fetch handler: normal network loading.
