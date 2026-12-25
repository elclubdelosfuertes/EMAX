/* EMAX: funciona sin conexión. La página se pide primero a internet (para tener siempre la última versión) y si no hay, sale la guardada. Fotos, voces y ejercicios se guardan al verlos. */
const C='emax-20261226005730';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','manifest.json','icon-192.png','ex.json']).catch(()=>{})));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('emax-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
/* sin cobertura: el detector de la cámara (MediaPipe) y las letras se guardan la primera vez que se usan */
const X=['cdn.jsdelivr.net','storage.googleapis.com','fonts.googleapis.com','fonts.gstatic.com'];
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET')return;
  if(u.origin!==location.origin){if(X.includes(u.hostname))e.respondWith(caches.open('cdn-emax').then(c=>c.match(r,{ignoreVary:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque')c.put(r,res.clone()).catch(()=>{});return res}))));return}
  if(u.searchParams.has('chk'))return;
  /* los vídeos van directos a internet (el móvil pide trozos y no se guardan en caché) */
  if(u.pathname.endsWith('.mp4'))return;
  const page=r.mode==='navigate'||u.pathname.endsWith('/')||u.pathname.endsWith('.html');
  /* página: primero internet; si tarda más de 4 s (poca cobertura en el gimnasio) o si GitHub falla, sale la guardada; la nueva se guarda para la próxima */
  if(page){const net=fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put('./',cp))}return res});e.waitUntil(net.catch(()=>{}));e.respondWith(new Promise(ok=>{let done=false;const fin=x=>{if(!done&&x){done=true;ok(x)}};const t=setTimeout(()=>caches.match('./',{ignoreSearch:true}).then(fin),4000);net.then(res=>{clearTimeout(t);if(res.ok)fin(res);else caches.match('./',{ignoreSearch:true}).then(h=>fin(h||res))}).catch(()=>{clearTimeout(t);caches.match('./',{ignoreSearch:true}).then(h=>fin(h||Response.error()))})}));return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})))});
