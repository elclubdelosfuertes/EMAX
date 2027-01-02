#!/usr/bin/env python3
"""Graba «▶ Un día entero (5 min)» (tutorial.mp4 en español y tutorial_en.mp4 en inglés, en app/ y base/) con la web real del repo.

Uso: python3 herramientas/dia.py RAIZ_DEL_REPO [CARPETA_SALIDA] [app|base|todas] [es|en]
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
if(sessionStorage.vgOK)setInterval(()=>document.querySelectorAll('#emaxLock,#instBox,#dsWarn,#rutNewPh,#bkRem,#recPop,#fmSheet,#bToast,#motBox,[id^=gd_]'+(sessionStorage.vgOK==='2'?',#tourBox,#cnsBox,#iniB':'')).forEach(e=>e.remove())||document.querySelectorAll('body>div').forEach(e=>/^\\s*🏅/.test(e.textContent)&&e.remove()),60);
else setInterval(()=>document.querySelectorAll('#instBox').forEach(e=>e.remove()),60)})()"""

MARK = """([s,tap])=>{document.querySelectorAll('.vgR').forEach(e=>e.remove());const e=typeof s==='string'?document.querySelector(s):null;if(e&&!e.getClientRects().length&&window.EMAX_abreEl)EMAX_abreEl(e);if(!e||!e.getClientRects().length)return false;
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

# contesta tocando los botones, como el cliente: una pregunta cada vez
def ck(v): return f"document.querySelector('#ckCard .ahora.tqG button[data-v=\"{v}\"],#ckCard .ahora .tqG button[data-v=\"{v}\"]').click()"
GU = "(()=>{const l=document.querySelector('#btCom .guQ:not(.guO)');if(l)l.querySelectorAll('.tqG button')[l.querySelector('#btTest')?1:0].click()})()"

def nav(v): return f"document.querySelector('.nav [data-go={v}]').click()"

def steps(app):
    """(capítulo, título, texto, [acciones antes], selector, ¿es un toque?)  {dia}/{man} = lo que dice la app"""
    A = app == 'app'; S = []
    def s(*a): S.append(a)
    s('PRIMERA VEZ', 'Entra con tu enlace', 'César te manda un enlace que ya lleva tu código. Ábrelo y guárdalo en la pantalla de inicio. Si te pide el código, copia su mensaje de WhatsApp y toca el botón dorado.', [], '#emaxPega', True)
    s('PRIMERA VEZ', 'Pega el mensaje y listo', 'Pon la app en tu pantalla de inicio, copia el mensaje entero de tu entrenador y pulsa «Pegar mi rutina». Tus días y ejercicios entran solos.', ['@libre', 1500, "document.getElementById('iniSeg')&&document.getElementById('iniSeg').click()", 600], '#iniP', True)
    s('PRIMERA VEZ', 'Tus datos son tuyos', 'Todo se guarda solo en tu móvil. La cámara nunca graba ni manda nada si tú no quieres. Léelo y pulsa «Acepto y empiezo».', ["document.getElementById('iniN').click()", 2200], '#cnsOk', True)
    s('PRIMERA VEZ', 'Pega tu rutina', 'Copia el mensaje entero de tu rutina que te manda César y pulsa «Pegar rutina». Solo se hace una vez; cuando cambie, pegas la nueva.', ["document.getElementById('cnsOk').click()", nav('calc'), 1500], '#rutPaste', True)
    s('PRIMERA VEZ', 'Tu rutina, ordenada por días', 'Tu ciclo es de 8 días. Los días con la carita dormida son de descanso. Debajo ves cada ejercicio con tu máquina y tus cargas.' if A else 'Tu semana: 3 días de fullbody con descansos entre medias (la carita dormida). Debajo, cada ejercicio con tu máquina y tus cargas.', ['@demo', 2600, nav('calc'), 1500, "EMAX_abreEl(document.getElementById('rutDays'))", 1500], '#rutDays', False)
    s('CADA DÍA', 'Al abrirla te saluda', 'Cada vez que abres la app sale tu pantalla de inicio. Si aún no has hecho el check-in de hoy, el botón te lleva directo.', ['emaxWelcome()', 700], '#welGo', True)
    s('CADA DÍA', 'Primero, el check-in', 'Son 20 segundos: sueño, energía, estrés, agujetas y tu peso en ayunas. Sin él no se puede guardar la sesión. Si no lo has hecho, es lo primero que te pide el botón grande.', ["document.getElementById('welGo').click()", 1300], '#ckCard', False)
    s('CHECK-IN', 'Una pregunta cada vez', 'Toca tu respuesta y pasa sola a la siguiente: son 5. Contesta con sinceridad, así César ve si te recuperas bien. ¿Te equivocas? Toca «Atrás».', ["document.getElementById('ckGo').click()", 900, ck(7), 700, ck(4), 700], '#ckCard', False)
    s('CHECK-IN', 'Guardar check-in', 'Al final puedes apuntar tu peso en ayunas, el cardio de ayer y la dieta: es opcional. Guarda y te sale el consejo del día. Mejor por la mañana, nada más levantarte.', [ck(4), 700, ck(2), 700, ck(2), 700, ('ckW', '82.3'), ('ckC', '30'), ('ckD', 'si'), 500], '#ckSave', True)
    s('CHECK-IN', 'Y a entrenar', 'Con el check-in guardado te sale ahí mismo «▶ Empezar sesión», con el ejercicio que toca. Si vas más tarde, lo tienes también en «Cargas».', ["document.getElementById('ckSave').click()", 1500], '#ckIr', True)
    if not A: s('TU PROGRAMA', 'En qué semana vas', 'Arriba ves tu mes y tu semana del programa (de 35) y qué toca este mes: repeticiones, reserva y negativa. Las semanas solo avanzan si entrenas.', [nav('calc'), 1200, "EMAX_abreEl(document.getElementById('wkBar'))", 500], '#wkBar', False)
    s('EN EL GIMNASIO', 'Pulsa el botón grande', 'En «Cargas» ves lo de hoy: {dia}. El botón grande es siempre lo siguiente. ¿Haces otro día? Tócalo justo encima.', [nav('calc'), 600, '@cargas', nav('reg'), 300, nav('calc'), 900, "document.body.classList.contains('mf')||document.getElementById('mfT').click()", 800], '#mfB', True)
    s('EN EL GIMNASIO', 'Tus ejercicios de hoy', 'Debajo tienes cada ejercicio con su peso. Los hechos salen con ✓. Toca uno y te lleva a hacerlo.', [], '#mfL', False)
    s('EN EL GIMNASIO', 'Lo demás, en «Más opciones»', 'Tu rutina entera, el calentamiento y el resto están ahí guardados. Ábrelo solo si lo necesitas.', [], '#mfT', True)
    s('EN EL GIMNASIO', 'Calentar: 5 min opcionales', 'Si quieres entrar en calor, 5 minutos de cardio suave. Luego directo a las aproximaciones del primer ejercicio.', ["EMAX_abreEl(document.getElementById('wuGo'))", 400], '#wuGo', True)
    s('TUS CARGAS', 'Tu ejercicio con tus pesos', 'Al tocar un ejercicio se carga con tu máquina. Escribe tu carga de trabajo una sola vez: ' + ('es la de tus 2 series efectivas.' if A else 'es la de tus series de trabajo.'), ['@cargas', 2600], '#rutTm', True)
    s('TUS CARGAS', 'Aproximaciones' if A else 'Calentamiento', 'El PRIMER ejercicio del día lleva 4 aproximaciones para preparar el cuerpo; los demás, solo 2. No son series de esfuerzo: pocas repeticiones y a descansar.' if A else 'En los meses 1 a 3, el primer ejercicio de cada músculo lleva una «serie suave» de 10 repeticiones con la mitad del peso. No cuenta como serie y no se llega al fallo.', ["document.getElementById('apMore')&&document.getElementById('apMore').offsetHeight&&document.getElementById('apMore').click()", 700], '#stairs', False)
    s('TUS CARGAS', 'Series efectivas: 5–6 reps' if A else 'Series de trabajo: 8–10', 'Dos series a tope, entre 5 y 6 repeticiones, con la negativa (bajada) lenta. Descanso largo entre ellas: 3–5 min en los pesados.' if A else 'Este mes, 3 series de 8 a 10 repeticiones dejando 1–2 en reserva, bajando en 3 segundos. Descanso de 1:30 min.', [], '#list .eff', False)
    s('EN SALA', 'Qué ejercicio toca', 'Arriba ves tu ejercicio y cuál va después. Toca «Ver» y salen sus fotos y las claves para hacerlo bien.', [nav('sala'), 1600], '#saEx', True)
    s('EN SALA', '¿Máquina ocupada?', 'Pulsa «🔁 Cambiar». Haz antes otro ejercicio de hoy o, si no la hay, elige uno parecido: solo hoy o desde ahora.', ["document.getElementById('saSw').click()", 700], '#swS > div', False)
    s('EN SALA', 'El metrónomo de la negativa', 'En «En sala» la app te guía serie a serie: el peso y las repeticiones, en grande, y qué discos poner. Pulsa «Empezar» y colócate.', ["document.querySelector('#swS [data-a=x]').click()", 300, nav('sala'), 1400], '#mGo', True)
    s('EN SALA', '¿Cómo se usa?', 'Pulsa «❓ Cómo se usa» y te lo explica en 4 pasos cortos, con tus segundos.', ["document.getElementById('usP').hidden&&document.getElementById('usBt').click()", 500], '#usP', False)
    s('EN SALA', 'Ajustes y peso, en «Más opciones»', 'Peso y repeticiones, cómo colocarte, los ajustes y tu música están ahí guardados. Ábrelo solo si lo necesitas.', ["document.getElementById('usP').hidden||document.getElementById('usBt').click()", "document.getElementById('fo_peso').getAttribute('aria-expanded')!=='true'&&document.getElementById('fo_peso').click()", 600], '#qBar', False)
    s('EN SALA', 'Practica sin peso', '¿Te lías con el ritmo? Practica unos 30 segundos con el dedo: la app te dice si vas clavado, tarde o adelantado.', ["document.getElementById('fo_peso').getAttribute('aria-expanded')!=='false'&&document.getElementById('fo_peso').click()", 500], '#rtPr', False)
    s('EN SALA', 'BAJA lento: la negativa', ('Pitido grave cada segundo: bajas en 4 s sin dejarte caer.' if A else 'Pitido grave cada segundo: bajas en 3 s sin dejarte caer.') + ' Es lo que más hace crecer el músculo.', ['@empezar', '@fase BAJA'], '', False)
    s('EN SALA', 'Pausa corta', 'Abajo, quieto un momento. Si te lo pide, respira ahí. Debajo del círculo ves la repetición y el tiempo bajo tensión.', ['@fase PAUSA'], '', False)
    s('EN SALA', 'SUBE controlado', 'Pitido que sube y destello verde. Sube sin tirones. Si llegas arriba antes de tiempo, toca la pantalla y la app empieza la bajada.', ['@fase SUBE'], '', False)
    s('EN SALA', 'Arriba: un segundo', 'Un segundo arriba para apretar el músculo y colocarte. Si te lo pide, respira ahí. Y otra vez abajo.', ['@fase Arriba ·'], '', False)
    s('EN SALA', 'Así va una serie', 'Sigue la bola: es tu peso. Baja cuando ella baja y sube cuando ella sube. Debajo te dice siempre lo que viene.', ['@clip'], '', False)
    s('EN SALA', 'Llegas a tus repeticiones', 'Te avisa «controla hasta soltar el peso» y la serie termina sola.', ['@adelanta', '@fase CONTROLA'], '', False)
    s('EN SALA', 'Descanso automático', 'Al terminar la serie el descanso se pone solo y te avisa a falta de 10 segundos. Respétalo: si lo acortas, la siguiente serie sale peor.', ['@fin', 2500], '#rNum', False)
    s('EN SALA', 'Qué peso preparar', 'Mientras descansas te dice el peso de la serie que viene y los discos por lado. Debajo, cómo te ha salido la serie. Si acabas antes, pulsa «Ya estoy listo».', [], '#rsN', False)
    s('EN SALA', 'Atrás y adelante', 'Abajo tienes siempre lo que toca. Con ◀ vuelves a la serie anterior y con ▶ regresas a tu descanso, que sigue contando.', ["document.getElementById('sgP').click()", 900], '#sgB', False)
    s('EN SALA', 'Apunta la serie', 'En las ' + ('efectivas' if A else 'series de trabajo') + ' te pregunta ' + ('si te cabía alguna más' if A else 'cuántas más te cabían') + '. Las repeticiones ya salen contadas: contesta y se guarda sola.', ['@efectiva', '@empezar', '@adelanta', '@apunta'], '#efBox', False)
    s('EN SALA', '¿Te has equivocado?', 'Pulsa «✏️ Corregir» y cámbialo. También puedes hacerlo al final, en «Registrar».', ["document.querySelector('#efRir [data-v=\"" + ('0' if A else '1') + "\"]').click()", 700], '#efBox [data-fix]', True)
    s('EN SALA', 'Ejercicios a una mano', 'En unilaterales: primero el lado débil, descanso, y el otro lado arranca solo con las mismas repeticiones.', ["document.getElementById('tabMet').click()", 500, "document.getElementById('fo_uni').getAttribute('aria-expanded')!=='true'&&document.getElementById('fo_uni').click()", 900], '#uniTg', False)
    s('AL ACABAR', 'Registrar toda la sesión', 'Todos los ejercicios del día juntos. Lo que hiciste con el metrónomo ya sale relleno.', [nav('reg'), 600, '@rellena', 1300], '#btCard', False)
    s('AL ACABAR', 'Revisa repeticiones y peso', 'Pon cuántas repeticiones sacaste en cada ' + ('efectiva' if A else 'serie') + ' y toca si te cabía alguna más. Al completar un ejercicio se abre el siguiente. Con eso la app calcula sola tu próxima sesión.', [300], '#btList .btR', False)
    s('AL ACABAR', 'Las últimas preguntas', 'También de una en una: si bajaste el peso despacio, ' + ('cómo fue la última aproximación' if A else 'si te salió bien el movimiento') + ' y si te duele algo. Si te duele, te pide en qué ejercicio.', ["document.getElementById('btCard').classList.contains('td')||document.getElementById('btTd').click()", 900], '#btCom', False)
    s('AL ACABAR', 'Guardar toda la sesión', 'Un toque y queda todo en tu móvil. Los ejercicios ya apuntados están en una línea: toca «Ver» si quieres revisarlos antes.', [GU, 700, GU, 700, GU, 900], '#btSave', True)
    s('AL ACABAR', 'Sesión terminada', 'Te sale el resumen: ejercicios, tiempo bajo tensión, kilos movidos y récords. Puedes crear una imagen para compartirla.', ["document.getElementById('btSave').click()", 3500, '@resumen', 900], '[role=dialog]:has(#sumX) > div', False)
    s('AL ACABAR', 'La próxima vez, sube o mantén', 'Si sacas 6 y 6 en las dos efectivas, la próxima sesión te propone subir peso. Si no, mantienes hasta conseguirlo. La app lo calcula sola.' if A else 'Cuando llegas al tope de repeticiones en todas las series, la próxima sesión te sube el peso. Si no, mantienes hasta conseguirlo. La app lo calcula sola.', ["document.getElementById('sumX')&&document.getElementById('sumX').click()", nav('hist'), 1500, '@abrehoy', 600], '#hist .hD', False)
    s('TU PROGRESO', 'Tu mapa muscular', 'Qué músculos has trabajado esta semana y cuántas series lleva cada uno. Así ves si algo se queda corto.', ["['pgCard','recCard','mgCard'].forEach(i=>{const c=document.getElementById(i);if(c&&c.classList.contains('hiO')!==(i==='mgCard'))c.querySelector('.hiT').click()})", 500], '#mgCard', False)
    s('TU PROGRESO', 'Mis récords', 'Tus mejores marcas, ordenadas por músculo: toca uno y las ves todas. Cuando bates una, te lo celebra.', ["['pgCard','recCard','mgCard'].forEach(i=>{const c=document.getElementById(i);if(c&&c.classList.contains('hiO')!==(i==='recCard'))c.querySelector('.hiT').click()})", 500, "(document.querySelector('#recCard .rG button')||document.querySelector('#recCard .rG')).click()", 600], '#recCard', False)
    s('TU PROGRESO', 'Mi progreso', 'Elige un ejercicio y ves cómo ha subido tu carga semana a semana.', ["['pgCard','recCard','mgCard'].forEach(i=>{const c=document.getElementById(i);if(c&&c.classList.contains('hiO')!==(i==='pgCard'))c.querySelector('.hiT').click()})", 500], '#pgCard', False)
    s('UNA VEZ POR SEMANA', 'Mandar mi semana a César', 'El domingo, un toque: se abre WhatsApp con tu resumen ya escrito y solo eliges a César. Si quieres contarle algo, escríbelo en la casilla de encima.', [], '#semGo', True)
    if not A: s('UNA VEZ AL MES', 'Mandar mi mes', 'A final de mes, este botón manda el resumen del mes para que César revise tu dieta y tus cargas y te prepare la rutina del mes siguiente.', [], '#monGo', True)
    s('UNA VEZ POR SEMANA', 'Así le llega a César', 'Tus entrenos, cargas, repeticiones, sueño y peso de la semana. Tus datos solo salen de tu móvil cuando tú lo mandas.', ['@mensaje'], '', False)
    s('AL DÍA SIGUIENTE', 'Mañana: {man}', 'Al abrir la app, el botón grande ya te lleva a lo que toca. Si un día cambias el orden, pulsa «Hoy hago otro día».' if A else 'Otra vez el botón grande: primero el check-in, y luego te dice si entrenas o descansas. Si un día no puedes, no pierdes nada.', ['@manana', 2600, nav('calc'), 1200], '#mfC', False)
    s('EXTRA', 'Cardio con reloj', 'Si te toca cardio, la app te lo guía con su tiempo. Tu máximo son 50 minutos contando 5 de calentamiento.', [nav('reg'), 900, "document.getElementById('kcMore').click()", 800], '#kcGo', True)
    s('¿ALGUNA DUDA?', 'El botón «Dudas»', 'Siempre está abajo. Escribe lo que quieras saber o elige un tema: te responde y te lleva al sitio. Si no lo tiene, pregúntale a César por WhatsApp.', ["document.getElementById('navQ').click()", 400, "(()=>{const i=document.getElementById('dqI');i.value=window.EMAX_EN?'machine taken':'máquina ocupada';i.dispatchEvent(new Event('input',{bubbles:true}))})()", 500], '', False)
    return S

# Versión en inglés: {título en español: (título, texto en EMAX App, texto en EMAX Base si cambia)}. Los botones se citan como los enseña la app.
CAT = {'PRIMERA VEZ': 'FIRST TIME', 'CADA DÍA': 'EVERY DAY', 'CHECK-IN': 'CHECK-IN', 'TU PROGRAMA': 'YOUR PROGRAM', 'EN EL GIMNASIO': 'AT THE GYM', 'TUS CARGAS': 'YOUR LOADS', 'EN SALA': 'IN THE GYM', 'AL ACABAR': 'WHEN YOU FINISH', 'TU PROGRESO': 'YOUR PROGRESS', 'UNA VEZ POR SEMANA': 'ONCE A WEEK', 'UNA VEZ AL MES': 'ONCE A MONTH', 'AL DÍA SIGUIENTE': 'THE NEXT DAY', 'EXTRA': 'EXTRA', '¿ALGUNA DUDA?': 'ANY QUESTIONS?'}
EN = {
 'Entra con tu enlace': ('Open your link', 'César sends you a link that already has your code. Open it and save it to your home screen. If it asks for the code, copy his WhatsApp message and tap the gold button.'),
 'Pega el mensaje y listo': ('Paste the message, done', 'Add the app to your home screen, copy your coach’s whole message and tap “Paste my routine”. Your days and exercises load by themselves.'),
 'Tus datos son tuyos': ('Your data is yours', 'Everything is stored only on your phone. The camera never records or sends anything unless you want it to. Read it and tap “I agree, let’s go”.'),
 'Pega tu rutina': ('Paste your program', 'Copy the whole message with your program from César and tap “Paste program”. You only do it once; when it changes, paste the new one.'),
 'Tu rutina, ordenada por días': ('Your program, day by day', 'Your cycle is 8 days long. Days with the sleepy face are rest days. Below, every exercise with your machine and your loads.', 'Your week: 3 full-body days with rest days in between (the sleepy face). Below, every exercise with your machine and your loads.'),
 'Al abrirla te saluda': ('It greets you', 'Every time you open the app you see your welcome screen. If today’s check-in isn’t done yet, the button takes you straight to it.'),
 'Primero, el check-in': ('First, the check-in', 'It takes 20 seconds: sleep, energy, stress, soreness and morning weight. Without it you can’t save the session. If it isn’t done, it’s the first thing the big button asks for.'),
 'Una pregunta cada vez': ('One question at a time', 'Tap your answer and it moves on by itself: there are 5. Be honest, so César can see if you’re recovering well. Made a mistake? Tap “Back”.'),
 'Guardar check-in': ('Save the check-in', 'At the end you can add your morning weight, yesterday’s cardio and your diet: it’s optional. Save it and you get the tip of the day. Best in the morning, as soon as you get up.'),
 'En qué semana vas': ('Which week you’re in', '', 'At the top: your month, your week (out of 35) and this month’s targets: reps, reserve and lowering. Weeks only move forward if you train.'),
 'Pulsa el botón grande': ('Tap the big button', '“Loads” shows today: {dia}. The big button is always what comes next. Doing another day? Tap it just above.'),
 'Tus ejercicios de hoy': ('Today’s exercises', 'Below you have each exercise with its weight. Finished ones show ✓. Tap one to go and do it.'),
 'Lo demás, en «Más opciones»': ('The rest is in “More options”', 'Your whole routine, the warm-up and everything else are kept there. Open it only if you need it.'),
 'Calentar: 5 min opcionales': ('Warm up: 5 optional minutes', 'If you want to warm up, 5 minutes of easy cardio. Then straight to the warm-up sets of your first exercise.'),
 'Tu ejercicio con tus pesos': ('Your exercise, your weights', 'Tap an exercise and it loads with your machine. Enter your working load just once: the one for your 2 effective sets.', 'Tap an exercise and it loads with your machine. Enter your working load just once: the one for your working sets.'),
 'Aproximaciones': ('Warm-up sets', 'The FIRST exercise of the day has 4 warm-up sets to prepare your body; the others only 2. They’re not hard sets: a few reps, then rest.'),
 'Calentamiento': ('Warm-up', '', 'In months 1 to 3, the first exercise for each muscle has one “easy set” of 10 reps with half the weight. It doesn’t count as a set and never goes to failure.'),
 'Series efectivas: 5–6 reps': ('Effective sets: 5–6 reps', 'Two all-out sets of 5 to 6 reps, lowering slowly. Long rest between them: 3–5 min on the heavy ones.'),
 'Series de trabajo: 8–10': ('Working sets: 8–10', '', 'This month, 3 sets of 8 to 10 reps leaving 1–2 in reserve, lowering in 3 seconds. Rest 1:30 min.'),
 'Qué ejercicio toca': ('Which exercise is next', 'At the top you see your exercise and the one after it. Tap “See” for its photos and the key points to do it well.'),
 '¿Máquina ocupada?': ('Machine taken?', 'Tap “🔁 Swap”. Do another of today’s exercises first or, if your gym doesn’t have it, pick a similar one: today only or from now on.'),
 'El metrónomo de la negativa': ('The lowering metronome', '“In the gym” guides you set by set: the weight and reps, nice and big, and which plates to use. Tap “Start” and get into position.'),
 'BAJA lento: la negativa': ('DOWN slowly', 'A low beep every second: lower for 4 s without dropping the weight. This is what builds the most muscle.', 'A low beep every second: lower for 3 s without dropping the weight. This is what builds the most muscle.'),
 '¿Cómo se usa?': ('How does it work?', 'Tap “❓ How to use it” and it explains it in 4 short steps, with your own seconds.'),
 'Ajustes y peso, en «Más opciones»': ('Settings and weight, in “More options”', 'Weight and reps, how to set up, the settings and your music are kept there. Open it only if you need it.'),
 'Practica sin peso': ('Practise with no weight', 'Losing the rhythm? Practise for about 30 seconds with your finger: the app tells you if you are spot on, late or early.'),
 'El botón «Dudas»': ('The “Help” button', 'It is always at the bottom. Type your question or pick a topic: it answers and takes you there. If it does not have it, ask César on WhatsApp.'),
 'Pausa corta': ('A short pause', 'Hold still for a moment at the bottom. If it tells you to breathe, breathe there. Under the circle you see the rep and your time under tension.'),
 'SUBE controlado': ('UP under control', 'A rising beep and a green flash. Lift without jerking. If you reach the top early, tap the screen and the app starts the lowering.'),
 'Arriba: un segundo': ('One second at the top', 'One second at the top to squeeze the muscle and get set. If it tells you to breathe, breathe there. Then down again.'),
 'Así va una serie': ('What a set looks like', 'Follow the ball: it is your weight. Lower when it lowers, lift when it lifts. Below it you always see what comes next.'),
 'Llegas a tus repeticiones': ('You reach your reps', 'It tells you to control the weight to the end, and the set finishes by itself.'),
 'Descanso automático': ('Automatic rest', 'When the set ends the rest timer starts by itself and warns you with 10 seconds left. Respect it: cut it short and the next set suffers.'),
 'Ejercicios a una mano': ('One-arm exercises', 'For unilateral exercises: weak side first, rest, and the other side starts by itself with the same reps.'),
 'Atrás y adelante': ('Back and forward', 'The bottom bar always shows what comes next. Tap ◀ to go back to the previous set and ▶ to return to your rest, which keeps counting.'),
 'Y a entrenar': ('Now go train', 'With the check-in saved, “▶ Start session” appears right there with your next exercise. If you go later, it is also in “Loads”.'),
 'Apunta la serie': ('Log the set', 'On effective sets it asks if you had more left. The reps are already counted: answer and it saves itself.', 'On working sets it asks how many more you had left. The reps are already counted: answer and it saves itself.'),
 '¿Te has equivocado?': ('Made a mistake?', 'Tap “✏️ Fix it” and change it. You can also do it at the end, in “Log”.'),
 'Qué peso preparar': ('Which weight to set up', 'While you rest it tells you the weight for the next set and the plates per side. Below it, how the set went. If you are ready early, tap “I\'m ready”.'),
 'Registrar toda la sesión': ('Log the whole session', 'All the exercises of the day together. What you did with the metronome is already filled in.'),
 'Revisa repeticiones y peso': ('Check reps and weight', 'Enter how many reps you got in each effective set and tap whether you had more left. When one is done, the next opens. From that the app works out your next session.', 'Enter how many reps you got in each set and tap whether you had more left. When one is done, the next opens. From that the app works out your next session.'),
 'Las últimas preguntas': ('The last questions', 'One at a time too: if you lowered slowly, how the last warm-up set went and if anything hurts. If it does, it asks which exercise.', 'One at a time too: if you lowered slowly, if your form was good and if anything hurts. If it does, it asks which exercise.'),
 'Guardar toda la sesión': ('Save the whole session', 'One tap and everything is saved on your phone. The exercises you logged are in one line: tap “View” to check them first.'),
 'Sesión terminada': ('Session finished', 'You get the summary: exercises, time under tension, kilos lifted and records. You can create an image to share it.'),
 'La próxima vez, sube o mantén': ('Next time: go up or hold', 'If you get 6 and 6 in both effective sets, the next session suggests more weight. If not, you hold until you do. The app works it out.', 'When you reach the top of the rep range in every set, the next session raises the weight. If not, you hold until you do. The app works it out.'),
 'Tu mapa muscular': ('Your muscle map', 'Which muscles you’ve trained this week and how many sets each one has. You can see at a glance if something is falling behind.'),
 'Mis récords': ('My records', 'Your best lifts, sorted by muscle: tap one to see them all. When you beat one, the app celebrates it.'),
 'Mi progreso': ('My progress', 'Choose an exercise and see how your load has gone up week by week.'),
 'Mandar mi semana a César': ('Send my week to César', 'On Sunday, one tap: WhatsApp opens with your summary already written and you just choose César. Anything to tell him? Write it in the box above.'),
 'Mandar mi mes': ('Send my month', '', 'At the end of the month, this button sends the monthly summary so César can review your diet and loads and prepare next month’s program.'),
 'Así le llega a César': ('What César receives', 'Your training, loads, reps, sleep and weight, in Spanish so César can read it. Your data only leaves your phone when you send it.'),
 'Mañana: {man}': ('Tomorrow: {man}', 'When you open the app, the big button already takes you to what’s next. To change the order one day, tap “Doing another day”.', 'The big button again: first the check-in, then it tells you whether to train or rest. If you can’t make it one day, you lose nothing.'),
 'Cardio con reloj': ('Cardio with a timer', 'If it’s a cardio day, the app guides you with its timer. Your maximum is 50 minutes, including 5 of warm-up.'),
}

def steps_en(app):
    out = []
    for cat, tit, txt, acts, sel, tap in steps(app):
        e = EN[tit]; x = e[2] if app == 'base' and len(e) > 2 else e[1]
        if not x: raise SystemExit(f'{app}: falta el texto en inglés de «{tit}»')
        out.append((CAT[cat], e[0], x, acts, sel, tap))
    return out

def steps_mini(app):
    """El vídeo de un minuto: solo lo imprescindible, con letra grande. (título, texto, title, text, acciones, selector, ¿toque?)"""
    A = app == 'app'
    return [
        ('Pulsa el botón grande', 'Siempre es lo que toca ahora. Lo primero: el check-in.', 'Tap the big button', 'It is always what comes next. First: the check-in.', ['@demo', 2600, nav('calc'), 900, '@cargas', nav('reg'), 300, nav('calc'), 900], '#mfB', True),
        ('Toca tu respuesta', 'Pasa sola a la siguiente. Son 5 preguntas: 20 segundos.', 'Tap your answer', 'It moves on by itself. 5 questions: 20 seconds.', ["document.getElementById('mfB').click()", 900, ck(8), 700, ck(4), 700], '#ckCard', False),
        ('Guarda el check-in', 'Un toque y listo.', 'Save the check-in', 'One tap and done.', [ck(4), 700, ck(2), 700, ck(2), 700], '#ckSave', True),
        ('Empieza a entrenar', 'Toca «Cargas», abajo a la izquierda, y pulsa el botón grande.', 'Start training', 'Tap “Loads”, bottom left, and tap the big button.', ["document.getElementById('ckSave').click()", 1300, nav('calc'), 1200], '#mfB', True),
        ('Pulsa «Empezar»', 'Pon el peso que te dice y colócate.', 'Tap “Start”', 'Set the weight it tells you and get ready.', ["document.getElementById('mfB').click()", 1600], '#mGo', True),
        ('Sigue la bola', 'La bola es tu peso. Baja cuando baja. Sube cuando sube.', 'Follow the ball', 'The ball is your weight. Go down with it. Go up with it.', ['@empezar', '@fase BAJA', '@clip'], '', False),
        ('Descansa', 'El reloj empieza solo. Cuando te avise, otra serie.', 'Rest', 'The timer starts by itself. When it alerts you, do another set.', ['@adelanta', '@fase CONTROLA', '@fin', 2500], '#rNum', False),
        ('Contesta la pregunta', 'Toca la verdad y se guarda solo. No subas el peso: lo sube la app.', 'Answer the question', 'Tap the truth and it saves itself. Don’t add weight: the app does it.', ['@efectiva', '@empezar', '@adelanta', '@apunta'], '#efBox', False),
        ('¿Has acabado todo? Guárdalo', 'Toca «Cargas» y pulsa otra vez el botón grande.', 'All done? Save it', 'Tap “Loads” and tap the big button again.', [nav('reg'), 1200, '@rellena', 800, nav('calc'), 1200], '#mfB', True),
        ('Dale a «Guardar»', 'Contesta las preguntas y pulsa aquí. Ya está.', 'Tap “Save”', 'Answer the questions and tap here. That’s it.', ["document.getElementById('mfB').click()", 900, "document.getElementById('btCard').classList.contains('td')||document.getElementById('btTd').click()", 900, GU, 700, GU, 700, GU, 900], '#btSave', True),
        ('Una vez a la semana', 'El botón grande cambia: manda tu semana a tu entrenador.', 'Once a week', 'The big button changes: send your week to your coach.', ["document.getElementById('btSave').click()", 3500, "document.getElementById('sumX')&&document.getElementById('sumX').click()", "localStorage.setItem(/Base/.test(document.title)?'emaxBaseSent':'emaxSent',new Date(Date.now()-8*864e5).toISOString().slice(0,10));document.getElementById('remind').hidden=false", nav('calc'), 1200], '#mfB', True),
        ('¿Tienes una duda?', 'Pulsa «Dudas», escríbela y te contesta.', 'Got a question?', 'Tap “Help”, type it and get the answer.', [], '#navQ', True),
    ]

def card(big, small, H=H, PH=PH):
    return f'<body style="margin:0;width:{W}px;height:{H+PH}px;background:#0d0d0d;color:#f0ece4;font-family:Inter,system-ui,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 34px;box-sizing:border-box"><div style="color:#c9a24a;font-size:12px;font-weight:700;letter-spacing:3px;margin-bottom:14px">EL CLUB DE LOS FUERTES</div><div style="font-size:36px;font-weight:800;line-height:1.12">{big}</div><div style="height:4px;width:64px;background:#c9a24a;margin:18px 0"></div><div style="font-size:18px;line-height:1.6;color:#cfc9bd">{small}</div></body>'

def record(app, port, work, lang='es', mini=False):
    en = lang == 'en'; H, PH = (564, 204) if mini else (globals()['H'], globals()['PH'])
    rut = open(os.path.join(V.DEMO, f'rutina_{app}.txt'), encoding='utf-8').read()
    out, info = [], {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--lang=en-GB' if en else '--lang=es-ES'], env={**os.environ, 'LANGUAGE': 'en_GB' if en else 'es'})
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=DSF, service_workers='block', locale='en-GB' if en else 'es-ES')
        if en: ctx.add_init_script("try{localStorage.setItem('emaxLang','en');localStorage.setItem('base:emaxLang','en')}catch(e){}")
        ctx.add_init_script(INIT); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        cp = b.new_context(viewport={'width': W, 'height': PH}, device_scale_factor=DSF).new_page()
        S = [('', m[2 if en else 0], m[3 if en else 1], *m[4:]) for m in steps_mini(app)] if mini else steps_en(app) if en else steps(app); N = len(S)
        def panel(i, cat, tit, txt):
            cp.set_viewport_size({'width': W, 'height': PH})
            cp.set_content(f'<body style="margin:0;background:#0d0d0d;color:#f0ece4;font-family:Inter,system-ui,sans-serif;border-top:2px solid #c9a24a;box-sizing:border-box;height:{PH}px;padding:10px 18px"><div style="display:flex;justify-content:space-between;font-size:11px;font-weight:700;letter-spacing:.6px;color:#c9a24a"><span>{cat}</span><span style="color:#8d877b">{i}/{N}</span></div><div style="font-size:20px;font-weight:700;margin:3px 0 4px">{tit}</div><div id="t" style="font-size:14.2px;line-height:1.36;color:#d5cfc3">{txt}</div></body>')
            if mini: cp.set_content(f'<body style="margin:0;background:#c9a24a;color:#121212;font-family:Inter,system-ui,sans-serif;box-sizing:border-box;height:{PH}px;padding:12px 20px;display:flex;gap:16px;align-items:center"><div style="flex:none;width:64px;height:64px;border-radius:50%;background:#121212;color:#f0c85a;font-size:34px;font-weight:800;display:flex;align-items:center;justify-content:center">{i}</div><div id="t"><div style="font-size:29px;font-weight:800;line-height:1.12">{tit}</div><div style="font-size:20px;font-weight:600;line-height:1.3;margin-top:8px">{txt}</div></div></body>')
            assert cp.evaluate("document.getElementById('t').getBoundingClientRect().bottom") <= PH - 2, f'paso {i}: el rótulo no cabe'
            return Image.open(io.BytesIO(cp.screenshot())).convert('RGB')
        def full(html, name, d):
            cp.set_viewport_size({'width': W, 'height': H + PH}); cp.set_content(html); f = os.path.join(work, name); Image.open(io.BytesIO(cp.screenshot())).convert('RGB').save(f, quality=95); out.append((f, d))
        def join(png, pan, name, d):
            im = Image.new('RGB', (1080, 1920)); im.paste(Image.open(io.BytesIO(png)).convert('RGB'), (0, 0)); im.paste(pan, (0, int(H * DSF))); f = os.path.join(work, name); im.save(f, quality=95); out.append((f, d))
        def phase(x):
            t = time.time()
            while time.time() - t < 45:
                ok = pg.evaluate("x=>{const p=document.getElementById('mPh').textContent,n=document.getElementById('mNum').textContent;return [x,{SUBE:'UP ·','Arriba ·':'TOP ·'}[x]||x].some(y=>p.toUpperCase().includes(y.toUpperCase()))&&(x!=='BAJA'||+n>=2)}", x)
                if ok: return
                pg.wait_for_timeout(25)
            raise SystemExit(f'{app}: el metrónomo no llega a «{x}»')
        if mini: full(card('Just one thing:<br>tap the big button' if en else 'Solo una cosa:<br>pulsa el botón grande', 'One minute and you know how the app works.' if en else 'Un minuto y ya sabes usar la app.', H, PH), 'c0.jpg', 4)
        elif en: full(card('A full day with ' + ('EMAX Dosis Máxima' if app == 'app' else 'EMAX Base'), 'Step by step: from the first time you open it to sending your week.'), 'c0.jpg', 4)
        else: full(card('Un día entero con ' + ('EMAX Dosis Máxima' if app == 'app' else 'EMAX Base'), 'Paso a paso: desde que la abres por primera vez hasta que mandas tu semana.'), 'c0.jpg', 4)
        url = f'http://127.0.0.1:{port}/{app}/index.html'; pg.goto(url); pg.wait_for_timeout(2500)
        if mini: pg.evaluate("sessionStorage.vgOK='1'"); pg.reload(); pg.wait_for_timeout(1500)
        for i, (cat, tit, txt, acts, sel, tap) in enumerate(S, 1):
            pg.evaluate("document.querySelectorAll('.vgR,#vgMsg').forEach(e=>e.remove())"); clip = False; shot = None
            for a in acts:
                if isinstance(a, int): pg.wait_for_timeout(a)
                elif isinstance(a, tuple): pg.evaluate(SET, list(a))
                elif a == '@libre': pg.evaluate("sessionStorage.vgOK='1'"); pg.reload()
                elif a == '@demo':
                    pg.evaluate("t=>{rutDo(t);sessionStorage.vgOK='2'}", rut); pg.wait_for_timeout(600); pg.evaluate(SEED, [app == 'app', 'Lucas'])
                    pg.evaluate("for(const k of ['emaxTour','emaxConsent1','emaxApHelp','emaxUpLibre1','emaxSndAsk'])localStorage.setItem(k,'1');localStorage.setItem('emaxGuideSeen','{\"sala\":1,\"reg\":1,\"hist\":1}');localStorage.setItem('emaxWelT',String(Date.now()));for(const k of ['emaxSent','emaxBaseSent'])localStorage.setItem(k,new Date(Date.now()-3*864e5).toISOString().slice(0,10));localStorage.setItem('emaxBkAt',new Date(Date.now()-864e5).toISOString().slice(0,10))"); pg.reload()
                    pg.wait_for_timeout(1500); info['dia'] = pg.evaluate("(window.EMAX_EN&&window.EMAX_tr||String)(rutGet().days[sesDayIdx()].n)")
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
                    shot = None
                    for _ in range(80):
                        if pg.evaluate("document.getElementById('rSum')&&!document.getElementById('rSum').hidden"): break
                        pg.wait_for_timeout(100)
                    pg.wait_for_timeout(700)
                    if not pg.evaluate("document.getElementById('rNum')&&!!document.getElementById('rNum').getClientRects().length"): pg.evaluate("document.getElementById('seqDone').click()")
                elif a == '@efectiva': pg.evaluate("(()=>{for(let i=0;i<9&&!(_seq[_SALA().ari]||{e:1}).e;i++)seqNext.click();tabMet.click();rSum.hidden=true})()"); pg.wait_for_timeout(700)
                elif a == '@apunta':
                    for _ in range(300):
                        if pg.evaluate("!!document.getElementById('efR')"): break
                        pg.wait_for_timeout(100)
                    pg.wait_for_timeout(700)
                elif a == '@rellena': pg.evaluate(FILL, app == 'app')
                elif a == '@resumen': pg.evaluate("document.querySelector('#sumX')||sumShow()")
                elif a == '@abrehoy': pg.evaluate("(()=>{const h=document.querySelector('#hist .hD');const b=h&&(h.matches('button,summary')?h:h.querySelector('button,summary'));if(b&&b.getAttribute('aria-expanded')!=='true'&&!(h.open))b.click()})()")
                elif a == '@mensaje':
                    pg.evaluate("_W.length=0;document.getElementById('semGo').click()"); pg.wait_for_timeout(1200)
                    u = pg.evaluate("_W[_W.length-1]||''"); m = urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get('text', [''])[0] or pg.evaluate('_S')
                    if len(m) < 40: raise SystemExit(f'{app}: «Mandar mi semana» no ha preparado el mensaje')
                    pg.evaluate("m=>{const d=document.createElement('div');d.id='vgMsg';d.setAttribute('data-notr','');d.style.cssText='position:fixed;inset:0;z-index:2147483000;background:#0b141a;padding:14px 12px;overflow:hidden';const b=document.createElement('div');b.style.cssText='margin-left:26px;background:#005c4b;color:#e9edef;border-radius:12px 2px 12px 12px;padding:10px 12px;font:13.5px/1.42 Inter,system-ui,sans-serif;white-space:pre-wrap;overflow-wrap:anywhere';b.textContent=m;d.appendChild(b);document.body.appendChild(d)}", m)
                elif a == '@manana':
                    pg.evaluate("sessionStorage.vgT=String(Date.now()+864e5)"); pg.reload(); pg.wait_for_timeout(1500); n = pg.evaluate("rutGet().days[sesDayIdx()]"); info['man'] = ('rest' if en else 'descanso') if n.get('rest') else n['n']
                else: pg.evaluate(a)
            if sel and not pg.evaluate(MARK, [sel, tap]): pg.screenshot(path=os.path.join(tempfile.gettempdir(), f'dia_falla_{app}_{lang}.png')); raise SystemExit(f'{app}: paso {i} «{tit}»: no se ve {sel}')
            tit, txt = tit.format(**info) if '{' in tit else tit, txt.format(**info) if '{' in txt else txt
            pan = panel(i, cat, tit, txt)
            if clip:   # metrónomo en marcha de verdad: ~13 s de fotos seguidas con su tiempo real
                F = []; t0 = time.time()
                while time.time() - t0 < (11 if mini else 13): F.append((time.time(), pg.screenshot(type='jpeg', quality=90)))
                F.append((time.time(), None))
                for j in range(len(F) - 1): join(F[j][1], pan, f's{i:02d}_{j:03d}.jpg', F[j+1][0] - F[j][0])
                continue
            if not shot: pg.wait_for_timeout(200); shot = pg.screenshot()
            join(shot, pan, f's{i:02d}.jpg', max(4.5, 1.8 + len(tit + txt) / 17) if mini else max(4.2, 1.5 + len(tit + txt) / 30))
        if mini: full(card('Lost?<br>Tap the big button' if en else '¿Te has perdido?<br>Pulsa el botón grande', 'And never delete the app: your workouts are stored on your phone.' if en else 'Y no borres la app: tus entrenos están en tu móvil.', H, PH), 'c1.jpg', 6)
        elif en: full(card('Your day in short', '1 · Check-in<br>2 · Today<br>3 · ' + ('Warm-up sets' if app == 'app' else 'Warm-up') + '<br>4 · ' + ('Effective' if app == 'app' else 'Working') + ' sets with the metronome<br>5 · Log and save<br>6 · On Sunday, send your week<br><br><span style="font-size:14px;color:#a39d90">Anything unclear? Tap “Help”, at the bottom right.</span>'), 'c1.jpg', 7)
        else: full(card('Resumen de tu día', '1 · Check-in<br>2 · Hoy toca<br>3 · ' + ('Aproximaciones' if app == 'app' else 'Calentamiento') + '<br>4 · ' + ('Efectivas' if app == 'app' else 'Series') + ' con metrónomo<br>5 · Registrar y guardar<br>6 · El domingo, mandar tu semana<br><br><span style="font-size:14px;color:#a39d90">¿Algo no te queda claro? Pulsa «Dudas», abajo a la derecha.</span>'), 'c1.jpg', 7)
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
        langs = [_a[4]] if len(_a) > 4 else ['es', 'en']
        for app, lang in [(a, l) for a in ([_a[3]] if len(_a) > 3 and _a[3] != 'todas' else ['app', 'base']) for l in langs]:
            suf = '_en' if lang == 'en' else ''
            work = tempfile.mkdtemp(prefix=f'dia_{app}_')
            try:
                F = record(app, port, work, lang); os.makedirs(os.path.join(out, app), exist_ok=True)
                encode(F, os.path.join(out, app, f'tutorial{suf}.mp4'), work); print(f'{app} {lang}: {sum(d for _, d in F):.0f} s')
            finally:
                if os.environ.get('DIA_FOTOS'): shutil.copytree(work, os.path.join(os.environ['DIA_FOTOS'], app + suf), dirs_exist_ok=True)
                shutil.rmtree(work, ignore_errors=True)
    finally: srv.shutdown()

if __name__ == '__main__': main()
