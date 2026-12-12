/* FAE Taounate: offline support. Bump VERSION after each site update. */
const VERSION='fae-v106';
const SHELL=['./','index.html','assets/emblem.png','assets/secretary-portrait.jpg','icon-192.png','favicon-48.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
/* navigation preload (2026-12-11): the page request starts at once, without waiting for this worker to wake up (Chrome on phones puts it to sleep; waking it delayed every refresh) */
self.addEventListener('activate',e=>{if(self.registration.navigationPreload)e.waitUntil(self.registration.navigationPreload.enable().catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==VERSION).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
function keep(req,res){const cp=res.clone();caches.open(VERSION).then(c=>c.put(req,cp)).catch(()=>{})}
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin!==location.origin)return;
  /* videos and partial (Range) requests go straight to the network: iPhone needs real partial answers to play video */
  if(r.headers.has('range')||/\.(mp4|webm|mov|m4v)$/i.test(u.pathname))return;
  if(r.mode==='navigate'){
    /* only the home page is saved as the offline copy (not share-texts.html or s/ pages) */
    const home=/\/(index\.html)?$/.test(u.pathname);
    e.respondWith(Promise.resolve(e.preloadResponse).then(pre=>pre||fetch(r.url,{cache:'no-cache',credentials:'same-origin'})).then(res=>{if(res.ok&&home)keep('index.html',res);return res}).catch(()=>caches.match(home?'index.html':r.url,{ignoreSearch:true}).then(h=>h||caches.match('index.html'))));return}
  /* bulletins, their page images and news pictures (docs/, assets/news/) can be replaced under the same name (2026-12-11):
     ask the server first (a cheap check when unchanged), use the saved copy only offline */
  if(/\/docs\/|\/assets\/news\//.test(u.pathname)){
    e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.status===200)keep(r,res);return res}).catch(()=>caches.match(r).then(h=>h||Response.error())));return}
  /* other images: saved copy first; on a miss ask the server, not the browser's own short-term copy */
  e.respondWith(caches.match(r).then(hit=>hit||fetch(r,{cache:'no-cache'}).then(res=>{if(res.status===200&&(/\/assets\/|\.png$|\.jpg$/.test(u.pathname)))keep(r,res);return res})))});
