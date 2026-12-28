import json,os,sys,time
BUILD=time.strftime('%Y%m%d%H%M%S')
from PIL import Image,ImageDraw,ImageFont
SRC=sys.argv[1] if len(sys.argv)>1 else '.';OUT=sys.argv[2] if len(sys.argv)>2 else '.'
SHIM="""<script>/* web: datos de EMAX Base separados de EMAX App en el mismo dominio */
(function(){var P='base:',S;try{S=window.localStorage}catch(e){return}if(!S)return;
var ks=function(){var r=[];for(var i=0;i<S.length;i++){var k=S.key(i);if(k&&k.indexOf(P)===0)r.push(k.slice(P.length))}return r};
var L={getItem:function(k){return S.getItem(P+k)},setItem:function(k,v){S.setItem(P+k,String(v))},removeItem:function(k){S.removeItem(P+k)},
clear:function(){ks().forEach(function(k){S.removeItem(P+k)})},key:function(i){var a=ks();return i<a.length?a[i]:null},get length(){return ks().length}};
try{Object.defineProperty(window,'localStorage',{value:L,configurable:true,enumerable:true})}catch(e){}})();</script>"""
INST=r'''
<script>/* 📲 Invitar a instalar la app (solo en la web, no sale si ya está instalada) */
(function(){
  var standalone=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;if(standalone)return;
  var K='emaxInstNo',ua=navigator.userAgent,ios=/iPad|iPhone|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1),
      iab=/FBAN|FBAV|Instagram|WhatsApp|Line\/|GSA\//i.test(ua)||(ios&&!/Safari/i.test(ua)),iosOther=ios&&/CriOS|FxiOS|EdgiOS/i.test(ua);
  try{var t=+localStorage.getItem(K)||0;if(Date.now()-t<3*864e5)return}catch(e){}
  var dp=null;window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;show()});
  function box(){var b=document.getElementById('instBox');if(b)return b;b=document.createElement('div');b.id='instBox';
    b.style.cssText='position:fixed;left:10px;right:10px;bottom:calc(84px + env(safe-area-inset-bottom));z-index:90;background:#151515;border:2px solid #c9a24a;border-radius:16px;padding:14px;color:#f0ece4;font:15px/1.45 Inter,system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.6);display:grid;gap:10px';
    document.body.appendChild(b);return b}
  function close(){try{localStorage.setItem(K,String(Date.now()))}catch(e){}var b=document.getElementById('instBox');if(b)b.remove()}
  function show(){var b=box(),h='<b style="font-size:17px;color:#c9a24a">📲 Esta es la versión web</b>';
    if(dp){h+='<span>Instálala como app en tu móvil: icono propio, pantalla completa y funciona sin conexión.</span><button type="button" id="instGo" style="min-height:48px;border:0;border-radius:12px;background:#c9a24a;color:#111;font-weight:700;font-size:16px">Instalar la app</button>'}
    else if(ios&&(iab||iosOther)){h+='<span>Para instalarla, ábrela en <b>Safari</b>: toca ⋯ o el icono de la brújula y elige «Abrir en Safari». Allí podrás añadirla a tu pantalla de inicio.</span>'}
    else if(ios){h+='<span>Instálala como app: pulsa el botón <b>Compartir</b> <span style="display:inline-block;border:1px solid #c9a24a;border-radius:6px;padding:0 6px">⬆︎</span> de Safari y elige <b>«Añadir a pantalla de inicio»</b>. Luego entra siempre desde ese icono.</span>'}
    else{h+='<span>Instálala como app: menú <b>⋮</b> del navegador → <b>«Instalar app»</b> o <b>«Añadir a pantalla de inicio»</b>.</span>'}
    h+='<button type="button" id="instNo" style="min-height:40px;border:1px solid #3a352c;border-radius:12px;background:transparent;color:#a39d90;font-size:14px">Ahora no</button>';
    b.innerHTML=h;var g=document.getElementById('instGo');if(g)g.onclick=function(){dp.prompt();dp.userChoice.then(function(c){if(c&&c.outcome==='accepted'){var x=document.getElementById('instBox');if(x)x.remove()}dp=null})};
    document.getElementById('instNo').onclick=close}
  window.addEventListener('appinstalled',function(){var x=document.getElementById('instBox');if(x)x.remove()});
  // espera a que haya entrado (sin pantalla de código delante) y lo enseña
  setTimeout(function w(){var busy=document.getElementById('emaxLock')||[].some.call(document.querySelectorAll('button'),function(x){return x.offsetParent!==null&&/^Saltar$/.test(x.textContent.trim())});if(busy){setTimeout(w,1500);return}if(!document.getElementById('instBox'))show()},4000);
})();
</script>
'''
# cabecera compacta, orden de «En sala», explicaciones plegadas y «?»
CAB=''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f),encoding='utf-8').read() for f in ('cabecera.html','sala.html','ayudas.html','historial.html','plegar.html','ingles.html','compacto.html','copiloto.html','ritmo.html','dudas.html','toques.html'))
SW="""/* EMAX: funciona sin conexión. La página se pide primero a internet (para tener siempre la última versión) y si no hay, sale la guardada. Fotos, voces y ejercicios se guardan al verlos. */
const C='emax-__B__';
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
"""
def head(name,short):
    return f"""<link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black"><meta name="apple-mobile-web-app-title" content="{short}"><meta name="theme-color" content="#121212">
<script>try{{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}}catch(e){{}}</script>
<meta name="emax-build" content="{BUILD}">
<script>if('serviceWorker' in navigator){{window.addEventListener('load',function(){{navigator.serviceWorker.register('sw.js').catch(function(){{}})}})}}</script>
<script>/* actualización automática: si hay versión nueva publicada, la carga sola */
(function(){{var B='{BUILD}';function chk(){{try{{fetch(location.pathname+'?chk='+Date.now(),{{cache:'no-store'}}).then(function(r){{return r.text()}}).then(function(t){{var m=t.match(/name="emax-build" content="([^"]+)"/);
if(m&&m[1]!==B){{var k='emaxUpd'+m[1];if(sessionStorage.getItem(k))return;sessionStorage.setItem(k,'1');var u=new URLSearchParams(location.search);u.set('v',m[1]);location.replace(location.pathname+'?'+u.toString())}}}}).catch(function(){{}})}}catch(e){{}}}}
window.addEventListener('load',function(){{setTimeout(chk,1500)}});document.addEventListener('visibilitychange',function(){{if(!document.hidden)chk()}})}})();</script>"""
LOCK_OLD="const go=()=>{const v=document.getElementById('emaxCode').value,p=parse(v);"
LOCK_NEW="""const go=()=>{const v=document.getElementById('emaxCode').value,p=parse(v);
    {const m=String(v).match(/EMAXCOPIA1:([A-Za-z0-9+\\/=]+)/);if(m){try{const s=atob(m[1]),b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);const o=JSON.parse(new TextDecoder().decode(b));
      if(!o||!o.data)throw 0;if(o.app&&o.app!==document.title){document.getElementById('emaxErr').textContent='Esa copia es de «'+o.app+'». Ábrela en su app.';return}
      Object.entries(o.data).forEach(([k,x])=>{try{localStorage.setItem(k,x)}catch(e){}});location.reload()}catch(e){document.getElementById('emaxErr').textContent='La copia está incompleta. Copia el mensaje entero.'}return}}"""
HINT_OLD="'<p id=\"emaxErr\""
HINT_NEW="'<p style=\"color:#a39d90;font-size:13px;margin:8px 0 0\">¿Vienes de la app antigua? Pega aquí tu copia (EMAXCOPIA1…) y recuperas todo.</p><p id=\"emaxErr\""
def build(src,dst,name,short,shim,label):
    s=open(os.path.join(SRC,src)).read()
    assert s.count(LOCK_OLD)==1 and s.count(HINT_OLD)==1
    s=s.replace(LOCK_OLD,LOCK_NEW).replace(HINT_OLD,HINT_NEW)
    # en la web los datos no se borran: recordatorio de copia solo cada 30 días y más suave
    s=s.replace("show=L>=3&&days>=7","show=L>=3&&days>=30")
    # traductor al inglés: un texto con salto de línea lo atascaba y dejaba en español todo lo que venía detrás
    s=s.replace('if(!m)return null;const c=m[3];if(!c)return null;let r=core(c)','const c=m[3];if(!c)return null;let r=core(c)').replace('const c=m[3];if(!c)return null;let r=core(c)','if(!m)return null;const c=m[3];if(!c)return null;let r=core(c)')
    s=s.replace("Tus entrenos solo están en este móvil. Si se borra el navegador, se pierden. Haz la copia y guárdala en tu WhatsApp: 10 segundos.","Por si cambias de móvil: haz una copia de vez en cuando y guárdala en tus Notas (Historial → Hacer copia → Copiar entera).")
    i=s.index('<head>')+6
    s=s[:i]+'\n'+(SHIM if shim else '')+head(name,short)+s[i:]
    j=s.rfind('</body>');s=s[:j]+INST+CAB+s[j:]
    os.makedirs(os.path.join(OUT,dst),exist_ok=True)
    open(os.path.join(OUT,dst,'index.html'),'w').write(s)
    json.dump({"name":name,"short_name":short,"id":"./","start_url":"./","scope":"./","display":"standalone","lang":"es","background_color":"#121212","theme_color":"#121212",
      "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},
      open(os.path.join(OUT,dst,'manifest.json'),'w'),ensure_ascii=False)
    for sz in (180,192,512):icon(sz,label).save(os.path.join(OUT,dst,f'icon-{sz}.png'))
    open(os.path.join(OUT,dst,'sw.js'),'w').write(SW.replace('__B__',BUILD))
def icon(sz,label):
    # todo dentro de la zona segura (círculo del 80 %) para que Android no recorte el texto
    im=Image.new('RGB',(sz,sz),'#121212');d=ImageDraw.Draw(im);G=(201,162,74)
    fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    f=ImageFont.truetype(fb,int(sz*.19));fs=.075 if len(label)>6 else .095;f2=ImageFont.truetype(fb,int(sz*fs))
    for k,h in enumerate([.06,.09,.12,.15]):
        w=sz*.045;x=sz*.40+k*sz*.0625;d.rectangle([x,sz*.43-sz*h,x+w,sz*.43],fill=G)
    d.text((sz/2,sz*.54),'EMAX',font=f,fill=(240,236,228),anchor='mm');d.text((sz/2,sz*.67),label,font=f2,fill=G,anchor='mm')
    return im
build('app.html','app','EMAX App · Dosis Máxima','EMAX',False,'DOSIS MÁXIMA')
build('base.html','base','EMAX Base','EMAX Base',True,'BASE')
open(os.path.join(OUT,'.nojekyll'),'w').write('')
open(os.path.join(OUT,'index.html'),'w').write("""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>EMAX · El Club de los Fuertes</title><meta name="theme-color" content="#121212"><link rel="icon" href="app/icon-192.png">
<style>body{margin:0;min-height:100vh;background:#121212;color:#f0ece4;font:16px/1.5 Inter,system-ui,sans-serif;display:flex;align-items:center;justify-content:center;padding:24px;box-sizing:border-box}
main{max-width:380px;width:100%;text-align:center}.k{color:#c9a24a;letter-spacing:3px;font-weight:700;font-size:13px}h1{font:800 40px/1.05 system-ui,sans-serif;margin:12px 0 24px}
a{display:block;margin:12px 0;padding:18px;border-radius:14px;border:2px solid #c9a24a;color:#f0ece4;text-decoration:none;font-weight:700;font-size:18px}a.g{background:#c9a24a;color:#121212}small{display:block;font-weight:500;font-size:13px;opacity:.8}</style></head>
<body><main><div class="k">EL CLUB DE LOS FUERTES</div><h1>EMAX</h1>
<a class="g" href="app/">Dosis Máxima<small>EMAX App</small></a><a href="base/">Programa Base<small>EMAX Base · 8 meses</small></a>
<p style="color:#a39d90;font-size:13px;margin-top:20px">Entra en la tuya con el enlace que te ha mandado tu entrenador.</p></main></body></html>""")
print('ok')
