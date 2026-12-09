/* FAE Taounate: offline support. Bump VERSION after each site update. */
const VERSION='fae-v66';
const SHELL=['./','index.html','assets/emblem.png','assets/secretary-portrait.jpg','icon-192.png','favicon-48.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==VERSION).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin!==location.origin){return}
  if(r.mode==='navigate'){e.respondWith(fetch(r.url,{cache:'no-cache',credentials:'same-origin'}).then(res=>{if(res.ok&&!/\/s\//.test(u.pathname)){const cp=res.clone();caches.open(VERSION).then(c=>c.put('index.html',cp))}return res}).catch(()=>caches.match('index.html')));return}
  /* documents and images: cache after first open, so PDFs work offline */
  e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok&&(/\/docs\/|\/assets\/|\.png$|\.jpg$/.test(u.pathname))){const cp=res.clone();caches.open(VERSION).then(c=>c.put(r,cp))}return res})))});
