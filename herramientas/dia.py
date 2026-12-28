#!/usr/bin/env python3
"""Graba «▶ Un día entero (4 min)» (app/tutorial.mp4 y base/tutorial.mp4) con la web real del repo.

Uso: python3 herramientas/dia.py RAIZ_DEL_REPO [CARPETA_SALIDA] [app|base]
Hace un día completo con un cliente de demostración (Lucas, datos inventados): cada paso toca de verdad la app,
resalta el botón y pone el rótulo debajo. Si un botón deja de existir, se para y dice en qué paso: así no sale un
vídeo mal sin que nadie se entere. Necesita playwright (chromium), Pillow y ffmpeg.
"""
import os, sys, subprocess, tempfile, shutil, time, io, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv[:]; import videos as V
from PIL import Image
from playwright.sync_api import sync_playwright
W, H, PH, DSF = 432, 636, 132, 2.5      # 1080x1590 de app + 1080x330 de rótulo = 1080x1920

# siempre miércoles a las 18:05 (así no salen avisos de fin de semana) y botón para saltar al día siguiente; nada sale de la página
INIT = """(()=>{const D=Date,n=new D(),t=new D(n.getFullYear(),n.getMonth(),n.getDate()+(10-n.getDay())%7,18,5).getTime();let off=t-D.now();
try{if(sessionStorage.vgT)off=+sessionStorage.vgT-D.now();else sessionStorage.vgT=t}catch(e){}
const N=()=>D.now()+off;function F(...a){return new.target?(a.length?new D(...a):new D(N())):new D(N()).toString()}F.prototype=D.prototype;const pn=performance.now.bind(performance);window._pf=0;performance.now=()=>pn()+_pf;F.now=N;F.parse=D.parse;F.UTC=D.UTC;window.Date=F;
window._S='';try{Object.defineProperty(navigator,'share',{configurable:true,value:async o=>{_S=(o&&o.text)||''}});Object.defineProperty(navigator,'canShare',{configurable:true,value:()=>false})}catch(e){}
window._W=[];window.open=u=>{_W.push(String(u));return null};window.alert=()=>{};window.confirm=()=>true;
if(sessionStorage.vgOK)setInterval(()=>document.querySelectorAll('#emaxLock,#instBox,#dsWarn,#rutNewPh,#bkRem,#recPop,#fmSheet,#bToast,#motBox,[id^=gd_]'+(sessionStorage.vgOK==='2'?',#tourBox,#cnsBox':'')).forEach(e=>e.remove())||document.querySelectorAll('body>div').forEach(e=>/^\\s*🏅/.test(e.textContent)&&e.remove()),60);
else setInterval(()=>document.querySelectorAll('#instBox').forEach(e=>e.remove()),60)})()"""

MARK = """([s,tap])=>{document.querySelectorAll('.vgR').forEach(e=>e.remove());const e=typeof s==='string'?document.querySelector(s):null;if(!e||!e.getClientRects().length)return false;
const fx=(()=>{for(let p=e;p;p=p.parentElement)if(getComputedStyle(p).position==='fixed')return true;return false})();
const nav=document.querySelector('.nav'),free=innerHeight-(nav&&!fx?nav.offsetHeight:0);
if(!fx){const r=e.getBoundingClientRect();window.scrollBy(0,r.height>free-40?r.top-20:r.top-(free-r.height)/2)}
const r=e.getBoundingClientRect(),d=document.createElement('div');d.className='vgR';const T=Math.max(4,r.top-5),B=Math.min(free-4+(fx?0:0),r.bottom+5);
d.style.cssText='position:fixed;pointer-events:none;z-index:2147483646;left:'+Math.max(3,r.left-5)+'px;top:'+T+'px;width:'+Math.min(innerWidth-6,r.width+10)+'px;height:'+(B-T)+'px;box-sizing:border-box;border:4px solid #f0c85a;border-radius:15px;box-shadow:0 0 18px rgba(240,200,90,.55)';
if(tap)d.innerHTML='<i style="position:absolute;left:50%;top:50%;width:38px;height:38px;margin:-19px;border-radius:50%;background:rgba(255,226,140,.45);border:2px solid #ffe28c"></i>';
document.body.appendChild(d);return true}"""

SEED = """([app,name])=>{const R=rutGet().days,L=[],C=[];let k=0;const day=86400000,iso=o=>new Date(Date.now()-4*36e5-o*day).toISOString().slice(0,10);
const w=(ex,c)=>{let h=0;for(const x of ex)h=(h*31+x.charCodeAt(0))%97;const b=/lateral|frontal|posterior|apertura|curl|martillo/i.test(ex)?14:/tr[ií]ceps|polea/i.test(ex)?30:/muerto|prensa|hack|squat|hip/i.test(ex)?90:45;return b+(h%5)*2.5+(3-c)*2.5};
const add=(i,o,c)=>R[i].ex.forEach(ex=>L.push(Object.assign({id:'d'+k++,date:iso(o),ex,load:(/Dominadas/.test(ex)?0:w(ex,c))+' kg',pain:0,neg:'si'},app?{r1:6,r2:c%2?6:5,rir1:'0',rir2:'0',rpes:[9,9]}:{reps:[10,10,c%2?10:9],lo:8,hi:10,rir:'1',rpe:8,tec:'si'})));
const ix=R.map((d,i)=>i).filter(i=>!R[i].rest);
if(app){const f=n=>R.findIndex(d=>new RegExp('^Día '+n).test(d.n)),P=[0,1];
  for(let c=3;c>=0;c--){const b=c*8;if(c>0)add(f(5),b,c);if(c>0)add(f(7),b-2,c)}
  for(let c=3;c>=0;c--){const b=c*8;add(P[c%2],b+4,c);add(f(2),b+3,c);add(f(4),b+1,c)}}
else for(let c=3;c>=0;c--){const b=c*7;ix.slice(0,3).forEach((i,j)=>{const o=b+7-j*2;if(o>1)add(i,o,c)})}
L.sort((a,b)=>a.date<b.date?-1:1);saveLogs(L);
for(let o=27;o>0;o--)if(o%6)C.push({date:iso(o),sleep:7+(o%3)*.5,q:4,en:4,st:2,so:2,w:Math.round((82.3+o*.05)*10)/10,diet:'si',cardio:o%3?0:30});
localStorage.setItem('emaxCheck',JSON.stringify(C));localStorage.setItem('emaxNombre',name)}"""

SET = "([id,v])=>{const e=document.getElementById(id);if(!e)return;e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}"
FILL = """app=>{const s=(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};
[...document.querySelectorAll('#btList .btR[data-n]')].map(r=>r.dataset.n).forEach((n,j)=>{const q=k=>[...document.querySelectorAll('#btList .btR[data-n]')].find(r=>r.dataset.n===n).querySelector('[data-k="'+k+'"]');
const g=k=>q(k)&&!q(k).value;if(app){s(q('r0'),6);s(q('r1'),j%2?5:6);s(q('rir0'),'0');s(q('rir1'),'0')}else{['r0','r1','r2'].forEach(k=>q(k)&&s(q(k),10));s(q('rir'),'1')}if(g('load'))s(q('load'),'40')})}"""

def nav(v): return f"document.querySelector('.nav [data-go={v}]').click()"

def steps(app):
    """(capítulo, título, texto, [acciones antes], selector, ¿es un toque?)  {dia}/{man} = lo que dice la app"""
    A = app == 'app'; S = []
    def s(*a): S.append(a)
    s('PRIMERA VEZ', 'Entra con tu enlace', 'César te manda un enlace que ya lleva tu código. Ábrelo y guárdalo en la pantalla de inicio: Compartir → «Añadir a pantalla de inicio».', [], '#emaxCode', False)
    s('PRIMERA VEZ', 'Un tour de 30 segundos', 'La primera vez que la abres te enseña lo básico en 4 pasos. Léelo una vez: luego lo tienes siempre en los «?» y en el 🧠 de cada parte.', ['@libre', 1500], '#tourNext', True)
    s('PRIMERA VEZ', 'Tus datos son tuyos', 'Todo se guarda solo en tu móvil. La cámara nunca graba ni manda nada si tú no quieres. Léelo y pulsa «Acepto y empiezo».', ["document.getElementById('tourSkip').click()", 2200], '#cnsOk', True)
    s('PRIMERA VEZ', 'Pega tu rutina', 'Copia el mensaje entero de tu rutina que te manda César y pulsa «Pegar rutina». Solo se hace una vez; cuando cambie, pegas la nueva.', ["document.getElementById('cnsOk').click()", nav('calc'), 1500], '#rutPaste', True)
    s('PRIMERA VEZ', 'Tu rutina, ordenada por días', 'Tu ciclo es de 8 días. Los días con la carita dormida son de descanso. Debajo ves cada ejercicio con tu máquina y tus cargas.' if A else 'Tu semana: 3 días de fullbody con descansos entre medias (la carita dormida). Debajo, cada ejercicio con tu máquina y tus cargas.', ['@demo', 2600, nav('calc'), 1500], '#rutDays', False)
    s('CADA DÍA', 'Al abrirla te saluda', 'Cada vez que abres la app sale tu pantalla de inicio. Pulsa «Entrar a entrenar».', ['emaxWelcome()', 700], '#welGo', True)
    s('CADA DÍA', 'Primero, el check-in', 'Te lo pide arriba. Son 20 segundos: sueño, energía, estrés, agujetas y tu peso en ayunas. Sin check-in no se puede guardar la sesión.', ["document.getElementById('welGo')&&document.getElementById('welGo').click()", 700], '#ckGo', True)
    s('CHECK-IN', 'Rellénalo con sinceridad', 'Con esto César ve si te recuperas bien y te ajusta la dieta o la rutina antes de que te estanques. El cardio es el de ayer.', ["document.getElementById('ckGo').click()", 900, ('ckSleep', '7.5'), ('ckQ', '4'), ('ckE', '4'), ('ckS', '2'), ('ckA', '2'), ('ckW', '82.3'), ('ckD', 'si'), ('ckC', '30'), 900], '#ckCard', False)
    s('CHECK-IN', 'Guardar check-in', 'Un toque y listo: se pliega y te deja a la vista el consejo del día. Mejor por la mañana, nada más levantarte.', [], '#ckSave', True)
    if not A: s('TU PROGRAMA', 'En qué semana vas', 'Arriba ves tu mes y tu semana del programa (de 35) y qué toca este mes: repeticiones, reserva y negativa. Las semanas solo avanzan si entrenas.', ["document.getElementById('ckSave').click()", 1500, nav('calc'), 1200], '#wkBar', False)
    s('EN EL GIMNASIO', 'Hoy toca…', ('La app sabe solo qué día de tu ciclo te toca. Hoy: {dia}, con los ejercicios en el orden en que hay que hacerlos.' if A else 'La app sabe qué día te toca y en qué semana del programa vas. Hoy: {dia}, en el orden en que hay que hacerlo.'), (["document.getElementById('ckSave').click()", 1500] if A else []) + [nav('calc'), 1200], '#sesCard', False)
    s('EN EL GIMNASIO', 'Calentar: 5 min opcionales', 'Si quieres entrar en calor, 5 minutos de cardio suave. Luego directo a las aproximaciones del primer ejercicio.', [], '#wuGo', True)
    s('TUS CARGAS', 'Tu ejercicio con tus pesos', 'Al tocar un ejercicio se carga con tu máquina. Escribe tu carga de trabajo una sola vez: ' + ('es la de tus 2 series efectivas.' if A else 'es la de tus series de trabajo.'), ['@cargas', 900], '#rutTm', True)
    s('TUS CARGAS', 'Aproximaciones' if A else 'Calentamiento', 'El PRIMER ejercicio del día lleva 4 aproximaciones para preparar el cuerpo; los demás, solo 2. No son series de esfuerzo: pocas repeticiones y a descansar.' if A else 'En los meses 1 a 3, el primer ejercicio de cada músculo lleva una «serie suave» de 10 repeticiones con la mitad del peso. No cuenta como serie y no se llega al fallo.', ["document.getElementById('apMore')&&document.getElementById('apMore').offsetHeight&&document.getElementById('apMore').click()", 700], '#stairs', False)
    s('TUS CARGAS', 'Series efectivas: 5–6 reps' if A else 'Series de trabajo: 8–10', 'Dos series a tope, entre 5 y 6 repeticiones, con la negativa (bajada) lenta. Descanso largo entre ellas: 3–5 min en los pesados.' if A else 'Este mes, 3 series de 8 a 10 repeticiones dejando 1–2 en reserva, bajando en 3 segundos. Descanso de 1:30 min.', [], '#list .eff', False)
    s('EN SALA', 'El metrónomo de la negativa', 'En «En sala» la app te guía serie a serie: qué serie toca, con qué peso y cuántas repeticiones. Pulsa «Empezar» y colócate.', [nav('sala'), 1400], '#mGo', True)
    s('EN SALA', 'BAJA lento: la negativa', ('Pitido grave cada segundo: bajas en 4 s sin dejarte caer.' if A else 'Pitido grave cada segundo: bajas en 3 s sin dejarte caer.') + ' Es lo que más hace crecer el músculo.', ['@empezar', '@fase BAJA'], '', False)
    s('EN SALA', 'Pausa corta', 'Abajo, un respiro y a por la siguiente. Debajo del círculo ves la repetición y el tiempo bajo tensión.', ['@fase PAUSA'], '', False)
    s('EN SALA', 'SUBE controlado', 'Pitido que sube y destello verde. Sube sin tirones. Si llegas arriba antes de tiempo, toca la pantalla y la app empieza la bajada.', ['@fase SUBE'], '', False)
    s('EN SALA', 'Arriba: un segundo', 'Un segundo arriba para apretar el músculo y colocarte. Si te lo pide, respira ahí. Y otra vez abajo.', ['@fase Arriba ·'], '', False)
    s('EN SALA', 'Así va una serie', 'Sigue el círculo y los pitidos: BAJA lento, pausa, SUBE y un segundo arriba. Lo ajustas cuando quieras en «Ajustes».', ['@clip'], '', False)
    s('EN SALA', 'Llegas a tus repeticiones', 'Te avisa «controla hasta soltar el peso» y la serie termina sola.', ['@adelanta', '@fase CONTROLA'], '', False)
    s('EN SALA', 'Descanso automático', 'Al terminar la serie el descanso se pone solo y te avisa a falta de 10 segundos. Respétalo: si lo acortas, la siguiente serie sale peor.', ['@fin', 2500], '#rNum', False)
    s('EN SALA', 'Ejercicios a una mano', 'En unilaterales: primero el lado débil, descanso, y el otro lado arranca solo con las mismas repeticiones.', ["document.getElementById('tabMet').click()", 500, "document.getElementById('slMore')&&document.getElementById('slMore').getAttribute('aria-expanded')!=='true'&&document.getElementById('slMore').click()", 900], '#uniTg', False)
    s('AL ACABAR', 'Registrar toda la sesión', 'Todos los ejercicios del día juntos. Lo que hiciste con el metrónomo ya sale relleno.', [nav('reg'), 1300], '#btCard', False)
    s('AL ACABAR', 'Revisa repeticiones y peso', 'Pon cuántas repeticiones sacaste en cada ' + ('efectiva' if A else 'serie') + ' y marca si te cabía alguna más. Con eso la app calcula sola tu próxima sesión.', ['@rellena', 700], '#btList .btR', False)
    s('AL ACABAR', 'Para toda la sesión', 'Marca si hiciste la negativa lenta en todas, ' + ('cómo fue el test del día (la aproximación 4)' if A else 'si la técnica fue limpia') + ' y si te dolió algo y dónde.', [('btNeg', 'si'), ('btTest' if A else 'btTec', 'mantuve' if A else 'si'), 600], '#btCom', False)
    s('AL ACABAR', 'Guardar toda la sesión', 'Un toque al final y queda todo apuntado en tu móvil.', [], '#btSave', True)
    s('AL ACABAR', 'Sesión terminada', 'Te sale el resumen: ejercicios, tiempo bajo tensión, kilos movidos y récords. Puedes crear una imagen para compartirla.', ["document.getElementById('btSave').click()", 3500, '@resumen', 900], '[role=dialog][aria-label="Resumen de la sesión"] > div', False)
    s('AL ACABAR', 'La próxima vez, sube o mantén', 'Si sacas 6 y 6 en las dos efectivas, la próxima sesión te propone subir peso. Si no, mantienes hasta conseguirlo. La app lo calcula sola.' if A else 'Cuando llegas al tope de repeticiones en todas las series, la próxima sesión te sube el peso. Si no, mantienes hasta conseguirlo. La app lo calcula sola.', ["document.getElementById('sumX')&&document.getElementById('sumX').click()", nav('hist'), 1500, '@abrehoy', 600], '#hist .hD', False)
    s('TU PROGRESO', 'Tu mapa muscular', 'Qué músculos has trabajado esta semana y cuántas series lleva cada uno. Así ves si algo se queda corto.', [], '#mgCard', False)
    s('TU PROGRESO', 'Mis récords', 'Tus mejores marcas, ordenadas por músculo: toca uno y las ves todas. Cuando bates una, te lo celebra.', ["(document.querySelector('#recCard .rG button')||document.querySelector('#recCard .rG')).click()", 600], '#recCard', False)
    s('TU PROGRESO', 'Mi progreso', 'Elige un ejercicio y ves cómo ha subido tu carga semana a semana.', [], '#pgCard', False)
    s('UNA VEZ POR SEMANA', 'Mandar mi semana a César', 'El domingo, un toque: se abre WhatsApp con tu resumen ya escrito y solo eliges a César. Con eso revisa tu progreso y te ajusta.', [], '#semGo', True)
    if not A: s('UNA VEZ AL MES', 'Mandar mi mes', 'A final de mes, este botón manda el resumen del mes para que César revise tu dieta y tus cargas y te prepare la rutina del mes siguiente.', [], '#monGo', True)
    s('UNA VEZ POR SEMANA', 'Así le llega a César', 'Tus entrenos, cargas, repeticiones, sueño y peso de la semana. Tus datos solo salen de tu móvil cuando tú lo mandas.', ['@mensaje'], '', False)
    s('AL DÍA SIGUIENTE', 'Mañana: {man}', 'Al abrir la app ya te sale lo que toca al día siguiente. Si un día cambias el orden, elígelo en «Mi rutina» y sigue desde ahí.' if A else 'Al día siguiente te sale tu descanso (o cardio suave). Las semanas del programa solo avanzan si entrenas: si un día no puedes, no pierdes nada.', ['@manana', 2600, nav('calc'), 1200], '#sesCard', False)
    s('EXTRA', 'Cardio con reloj', 'Si te toca cardio, la app te lo guía con su tiempo. Tu máximo son 50 minutos contando 5 de calentamiento.', [nav('reg'), 900, "document.getElementById('kcMore').click()", 800], '#kcGo', True)
    return S

def card(big, small):
    return f'<body style="margin:0;width:{W}px;height:{H+PH}px;background:#0d0d0d;color:#f0ece4;font-family:Inter,system-ui,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 34px;box-sizing:border-box"><div style="color:#c9a24a;font-size:12px;font-weight:700;letter-spacing:3px;margin-bottom:14px">EL CLUB DE LOS FUERTES</div><div style="font-size:36px;font-weight:800;line-height:1.12">{big}</div><div style="height:4px;width:64px;background:#c9a24a;margin:18px 0"></div><div style="font-size:18px;line-height:1.6;color:#cfc9bd">{small}</div></body>'

def record(app, port, work):
    rut = open(os.path.join(V.DEMO, f'rutina_{app}.txt'), encoding='utf-8').read()
    out, info = [], {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--lang=es-ES'], env={**os.environ, 'LANGUAGE': 'es'})
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=DSF, service_workers='block', locale='es-ES')
        ctx.add_init_script(INIT); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        cp = b.new_context(viewport={'width': W, 'height': PH}, device_scale_factor=DSF).new_page()
        S = steps(app); N = len(S)
        def panel(i, cat, tit, txt):
            cp.set_viewport_size({'width': W, 'height': PH})
            cp.set_content(f'<body style="margin:0;background:#0d0d0d;color:#f0ece4;font-family:Inter,system-ui,sans-serif;border-top:2px solid #c9a24a;box-sizing:border-box;height:{PH}px;padding:10px 18px"><div style="display:flex;justify-content:space-between;font-size:11px;font-weight:700;letter-spacing:.6px;color:#c9a24a"><span>{cat}</span><span style="color:#8d877b">{i}/{N}</span></div><div style="font-size:20px;font-weight:700;margin:3px 0 4px">{tit}</div><div id="t" style="font-size:14.2px;line-height:1.36;color:#d5cfc3">{txt}</div></body>')
            assert cp.evaluate("document.getElementById('t').getBoundingClientRect().bottom") <= PH - 2, f'paso {i}: el rótulo no cabe'
            return Image.open(io.BytesIO(cp.screenshot())).convert('RGB')
        def full(html, name, d):
            cp.set_viewport_size({'width': W, 'height': H + PH}); cp.set_content(html); f = os.path.join(work, name); Image.open(io.BytesIO(cp.screenshot())).convert('RGB').save(f, quality=95); out.append((f, d))
        def join(png, pan, name, d):
            im = Image.new('RGB', (1080, 1920)); im.paste(Image.open(io.BytesIO(png)).convert('RGB'), (0, 0)); im.paste(pan, (0, 1590)); f = os.path.join(work, name); im.save(f, quality=95); out.append((f, d))
        def phase(x):
            t = time.time()
            while time.time() - t < 45:
                ok = pg.evaluate("x=>{const p=document.getElementById('mPh').textContent,n=document.getElementById('mNum').textContent;return p.toUpperCase().includes(x.toUpperCase())&&(x!=='BAJA'||+n>=2)}", x)
                if ok: return
                pg.wait_for_timeout(25)
            raise SystemExit(f'{app}: el metrónomo no llega a «{x}»')
        full(card('Un día entero con ' + ('EMAX Dosis Máxima' if app == 'app' else 'EMAX Base'), 'Paso a paso: desde que la abres por primera vez hasta que mandas tu semana.'), 'c0.jpg', 4)
        url = f'http://127.0.0.1:{port}/{app}/index.html'; pg.goto(url); pg.wait_for_timeout(2500)
        for i, (cat, tit, txt, acts, sel, tap) in enumerate(S, 1):
            pg.evaluate("document.querySelectorAll('.vgR,#vgMsg').forEach(e=>e.remove())"); clip = False; shot = None
            for a in acts:
                if isinstance(a, int): pg.wait_for_timeout(a)
                elif isinstance(a, tuple): pg.evaluate(SET, list(a))
                elif a == '@libre': pg.evaluate("sessionStorage.vgOK='1'"); pg.reload()
                elif a == '@demo':
                    pg.evaluate("t=>{rutDo(t);sessionStorage.vgOK='2'}", rut); pg.wait_for_timeout(600); pg.evaluate(SEED, [app == 'app', 'Lucas'])
                    pg.evaluate("for(const k of ['emaxTour','emaxConsent1','emaxApHelp','emaxUpLibre1'])localStorage.setItem(k,'1');localStorage.setItem('emaxGuideSeen','{\"sala\":1,\"reg\":1,\"hist\":1}');localStorage.setItem('emaxWelT',String(Date.now()));for(const k of ['emaxSent','emaxBaseSent'])localStorage.setItem(k,new Date(Date.now()-3*864e5).toISOString().slice(0,10));localStorage.setItem('emaxBkAt',new Date(Date.now()-864e5).toISOString().slice(0,10))"); pg.reload()
                    pg.wait_for_timeout(1500); info['dia'] = pg.evaluate("rutGet().days[sesDayIdx()].n")
                elif a == '@cargas':
                    n = pg.evaluate("document.querySelectorAll('#rutCard .rutH').length")
                    for j in list(range(1, n)) + [0]:
                        pg.evaluate("j=>{const h=document.querySelectorAll('#rutCard .rutH')[j];if(!h.closest('.rutI').classList.contains('on'))h.click();const x=document.getElementById('rutTm'),n=h.dataset.n,l=logs().filter(e=>e.ex===n).pop();if(x&&!x.value){x.value=l?parseFloat(l.load):50;x.dispatchEvent(new Event('input',{bubbles:true}));x.dispatchEvent(new Event('change',{bubbles:true}))}}", j); pg.wait_for_timeout(250)
                elif a == '@empezar': pg.evaluate("(()=>{const e=document.getElementById('mPrep');e.value='0';e.dispatchEvent(new Event('change'))})()"); pg.evaluate("document.getElementById('mGo').click();window.scrollBy(0,document.getElementById('mGo').getBoundingClientRect().top-12)")
                elif a.startswith('@fase'): phase(a[6:]); shot = pg.screenshot()
                elif a == '@clip': clip = True
                elif a == '@adelanta':  # salta repeticiones iguales
                    for _ in range(200):
                        if pg.evaluate("(()=>{const g=+((document.getElementById('mSerT').parentElement.textContent.match(/(\\d+) reps/)||[])[1]||0),r=+document.getElementById('mRep').textContent;if(r>=g-1)return true;_pf+=1500;return false})()"): break
                        pg.wait_for_timeout(120)
                elif a == '@fin':
                    for _ in range(80):
                        if pg.evaluate("document.getElementById('rSum')&&!document.getElementById('rSum').hidden"): break
                        pg.wait_for_timeout(100)
                    pg.wait_for_timeout(700)
                    if not pg.evaluate("document.getElementById('rNum')&&!!document.getElementById('rNum').getClientRects().length"): pg.evaluate("document.getElementById('seqDone').click()")
                elif a == '@rellena': pg.evaluate(FILL, app == 'app')
                elif a == '@resumen': pg.evaluate("document.querySelector('#sumX')||sumShow()")
                elif a == '@abrehoy': pg.evaluate("(()=>{const h=document.querySelector('#hist .hD');const b=h&&(h.matches('button,summary')?h:h.querySelector('button,summary'));if(b&&b.getAttribute('aria-expanded')!=='true'&&!(h.open))b.click()})()")
                elif a == '@mensaje':
                    pg.evaluate("_W.length=0;document.getElementById('semGo').click()"); pg.wait_for_timeout(1200)
                    u = pg.evaluate("_W[_W.length-1]||''"); m = urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get('text', [''])[0] or pg.evaluate('_S')
                    if len(m) < 40: raise SystemExit(f'{app}: «Mandar mi semana» no ha preparado el mensaje')
                    pg.evaluate("m=>{const d=document.createElement('div');d.id='vgMsg';d.style.cssText='position:fixed;inset:0;z-index:2147483000;background:#0b141a;padding:14px 12px;overflow:hidden';const b=document.createElement('div');b.style.cssText='margin-left:26px;background:#005c4b;color:#e9edef;border-radius:12px 2px 12px 12px;padding:10px 12px;font:13.5px/1.42 Inter,system-ui,sans-serif;white-space:pre-wrap;overflow-wrap:anywhere';b.textContent=m;d.appendChild(b);document.body.appendChild(d)}", m)
                elif a == '@manana':
                    pg.evaluate("sessionStorage.vgT=String(Date.now()+864e5)"); pg.reload(); pg.wait_for_timeout(1500); n = pg.evaluate("rutGet().days[sesDayIdx()]"); info['man'] = 'descanso' if n.get('rest') else n['n']
                else: pg.evaluate(a)
            if sel and not pg.evaluate(MARK, [sel, tap]): raise SystemExit(f'{app}: paso {i} «{tit}»: no se ve {sel}')
            tit, txt = tit.format(**info) if '{' in tit else tit, txt.format(**info) if '{' in txt else txt
            pan = panel(i, cat, tit, txt)
            if clip:   # metrónomo en marcha de verdad: ~13 s de fotos seguidas con su tiempo real
                F = []; t0 = time.time()
                while time.time() - t0 < 13: F.append((time.time(), pg.screenshot(type='jpeg', quality=90)))
                F.append((time.time(), None))
                for j in range(len(F) - 1): join(F[j][1], pan, f's{i:02d}_{j:03d}.jpg', F[j+1][0] - F[j][0])
                continue
            if not shot: pg.wait_for_timeout(200); shot = pg.screenshot()
            join(shot, pan, f's{i:02d}.jpg', max(4.2, 1.5 + len(tit + txt) / 30))
        full(card('Resumen de tu día', '1 · Check-in<br>2 · Hoy toca<br>3 · ' + ('Aproximaciones' if app == 'app' else 'Calentamiento') + '<br>4 · ' + ('Efectivas' if app == 'app' else 'Series') + ' con metrónomo<br>5 · Registrar y guardar<br>6 · El domingo, mandar tu semana<br><br><span style="font-size:14px;color:#a39d90">¿Dudas? Pulsa los «?» y el 🧠 de cada parte. Y si no, escríbele a César.</span>'), 'c1.jpg', 7)
        b.close()
        if errs: raise SystemExit(f'{app}: la app ha dado errores: {errs[:3]}')
    return out

def encode(F, dst, work):
    lst = os.path.join(work, 'l.txt')
    open(lst, 'w').write(''.join(f"file '{f}'\nduration {d:.3f}\n" for f, d in F) + f"file '{F[-1][0]}'\n")
    tmp = dst + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '1', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', 'fps=30,scale=1080:1920,format=yuv420p', '-c:v', 'libx264', '-threads', '2', '-x264-params', 'rc-lookahead=15', '-crf', '23', '-preset', 'veryfast', '-g', '150', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, dst)

def main():
    root = os.path.abspath(_a[1] if len(_a) > 1 else '.'); V.ROOT = root; out = os.path.abspath(_a[2]) if len(_a) > 2 and _a[2] else root
    srv, port = V.serve()
    try:
        for app in ([_a[3]] if len(_a) > 3 else ['app', 'base']):
            work = tempfile.mkdtemp(prefix=f'dia_{app}_')
            try:
                F = record(app, port, work); os.makedirs(os.path.join(out, app), exist_ok=True)
                encode(F, os.path.join(out, app, 'tutorial.mp4'), work); print(f'{app}: {sum(d for _, d in F):.0f} s')
            finally:
                if os.environ.get('DIA_FOTOS'): shutil.copytree(work, os.path.join(os.environ['DIA_FOTOS'], app), dirs_exist_ok=True)
                shutil.rmtree(work, ignore_errors=True)
    finally: srv.shutdown()

if __name__ == '__main__': main()
