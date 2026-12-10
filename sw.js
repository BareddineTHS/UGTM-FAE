/* FAE Taounate: offline support. Bump VERSION after each site update. */
const VERSION='fae-v90';
const SHELL=['./','index.html','assets/emblem.png','assets/secretary-portrait.jpg','icon-192.png','favicon-48.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==VERSION).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
function keep(req,res){const cp=res.clone();caches.open(VERSION).then(c=>c.put(req,cp)).catch(()=>{})}
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin!==location.origin)return;
  /* videos and partial (Range) requests go straight to the network: iPhone needs real partial answers to play video */
  if(r.headers.has('range')||/\.(mp4|webm|mov|m4v)$/i.test(u.pathname))return;
  if(r.mode==='navigate'){
    /* only the home page is saved as the offline copy (not share-texts.html or s/ pages) */
    const home=/\/(index\.html)?$/.test(u.pathname);
    e.respondWith(fetch(r.url,{cache:'no-cache',credentials:'same-origin'}).then(res=>{if(res.ok&&home)keep('index.html',res);return res}).catch(()=>caches.match(home?'index.html':r.url,{ignoreSearch:true}).then(h=>h||caches.match('index.html'))));return}
  /* documents and images: cache after first open, so PDFs work offline */
  e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.status===200&&(/\/docs\/|\/assets\/|\.png$|\.jpg$/.test(u.pathname)))keep(r,res);return res})))});
