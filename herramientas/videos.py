#!/usr/bin/env python3
"""Graba los vídeos guía de EMAX App y EMAX Base a partir de la web real del repo.

Uso: python3 herramientas/videos.py RAIZ_DEL_REPO [CARPETA_SALIDA]
Salida: guias/app.mp4 y guias/base.mp4 (y guias/version.txt con la fecha).

Cada vídeo son pantallas reales de la app (con una rutina de demo) con un rótulo
grande abajo que explica qué hacer. Se vuelve a grabar cada lunes, así nunca se
queda desfasado. Necesita playwright (chromium) y ffmpeg.
"""
import os, sys, subprocess, threading, http.server, socketserver, functools, tempfile, shutil, datetime
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'guias'))
DEMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo')
W, H, FPS, HOLD = 390, 844, 30, 4.2

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=ROOT)
    s = socketserver.TCPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, s.server_address[1]

CAP = """([n,t,s])=>{let c=document.getElementById('vgCap');if(!c){c=document.createElement('div');c.id='vgCap';document.body.appendChild(c)}
c.style.cssText='position:fixed;left:10px;right:10px;bottom:76px;z-index:2147483647;background:rgba(0,0,0,.88);border:2px solid #d4a72c;border-radius:16px;padding:12px 14px;color:#fff;font:600 17px/1.3 system-ui;box-shadow:0 6px 24px rgba(0,0,0,.6)';
c.innerHTML='<div style="color:#d4a72c;font-size:12px;letter-spacing:1px;margin-bottom:4px">'+(document.documentElement.lang==='en'||window.EMAX_EN?'STEP '+n+' OF '+t:'PASO '+n+' DE '+t)+'</div>'+s}"""
CLEAN = "document.querySelectorAll('#tourBox,#emaxLock,#cnsBox,#bkRem,#dsWarn,.hqB,[id^=gd_],#rutNewPh,#instBox,#iniB').forEach(e=>e.remove())"
HILITE = """(sel)=>{document.querySelectorAll('.vgHi').forEach(e=>{e.classList.remove('vgHi');e.style.outline=''});const e=document.querySelector(sel);if(!e)return false;
e.scrollIntoView({block:e.offsetHeight>420?'start':'center'});if(e.offsetHeight>420)window.scrollBy(0,-70);e.classList.add('vgHi');e.style.outline='4px solid #d4a72c';e.style.outlineOffset='3px';return true}"""

EN=['Open the link your coach sends you in Safari (iPhone) or Chrome (Android) and add it to your home screen. Always open it from that icon.', "Tap “Paste program” and paste your coach's whole message. The app sorts the days for you.", 'Every day, “Today” tells you what to train. Tap “▶ Start session” when you get to the gym.', 'Tap an exercise and enter your working load once: the app remembers it and works out the plates.', 'In the gym: machine taken or missing? Tap “🔁 Swap”: do another of today’s first or pick a similar one.', 'In the gym: tap “Start”. Follow the ball: it is your weight. Lower when it lowers, lift when it lifts.', "When the set ends tap again: the rest starts by itself and tells you which weight to get ready. All set? Tap “I'm ready”. Tap ◀ to go back to the previous set.", 'Every morning, the check-in: tap a number for each question and save. It takes 20 seconds.', 'When you finish training, log your sets and tap “💾 Save the whole session”.', 'Every Sunday: “📤 Send my week to my coach”. And now and then, “💾 Make a backup”.', "Any questions? Tap “Help” at the bottom right: type it and get your answer. Let's go! 💪"]
LANG='es'
def steps_for(app):
    nav = lambda v: f"document.querySelector('.nav [data-go={v}]').click()"
    first_ex = "document.querySelector('#rutCard .rutH').click()"
    S = [
        ('Abre el enlace que te manda tu entrenador en Safari (iPhone) o Chrome (Android) y añádela a la pantalla de inicio. Entra siempre desde ese icono.', [nav('calc')], 'header'),
        ('Pulsa «Pegar rutina» y pega el mensaje entero de tu entrenador. La app te ordena los días solos.', [nav('calc'), "EMAX_abreEl(document.getElementById('rutNew'))"], '#rutNew'),
        ('Cada día, «Hoy toca» te dice qué entrenar. Pulsa «▶ Empezar sesión» al llegar al gimnasio.', [nav('calc')], '#sesGo'),
        ('Toca un ejercicio y escribe tu carga de trabajo una sola vez: la app la recuerda y calcula los discos.', [nav('calc')], '.rutI.on .rutX'),
        ('En sala: ¿máquina ocupada o no la hay? Pulsa «🔁 Cambiar»: haz antes otro de hoy o elige uno parecido.', [nav('sala')], '#saSw'),
        ('En sala: pulsa «Empezar». Sigue la bola: es tu peso. Baja cuando ella baja y sube cuando ella sube.', [nav('sala')], '#mGo'),
        ('Al acabar la serie vuelve a pulsar: el descanso empieza solo y te dice qué peso preparar. ¿Ya estás? Pulsa «Ya estoy listo», abajo. Con ◀ vuelves a la serie anterior.', [nav('sala')], '#sgB'),
        ('Cada mañana, el check-in: toca un número en cada pregunta y guarda. Son 20 segundos.', [nav('reg')], '#ckSave'),
        ('Al terminar de entrenar, apunta tus series y pulsa «💾 Guardar toda la sesión».', [nav('reg')], '#btSave'),
        ('Cada domingo: «📤 Mandar mi semana a mi entrenador». Y de vez en cuando, «💾 Hacer copia».', [nav('hist')], '#semGo'),
        ('¿Alguna duda? Pulsa «Dudas», abajo a la derecha: escribe tu pregunta y te responde. ¡A por ello! 💪', [nav('calc')], '#navQ'),
    ]
    if LANG=='en':S=[(EN[i],a,b) for i,(t,a,b) in enumerate(S)]
    return S

def record(app, port, work):
    rut = open(os.path.join(DEMO, f'rutina_{app}.txt'), encoding='utf-8').read()
    frames = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, service_workers='block')
        ctx.add_init_script("window.open=()=>null;window.alert=()=>{};window.confirm=()=>true;")
        pg = ctx.new_page()
        url = f'http://127.0.0.1:{port}/{app}/index.html'
        pg.goto(url); pg.wait_for_timeout(1500)
        pg.evaluate("localStorage.clear()")
        if LANG=='en': pg.evaluate("localStorage.setItem('emaxLang','en');localStorage.setItem('base:emaxLang','en')")
        pg.evaluate("for(const k of ['emaxConsent1','emaxGuideSeen','emaxApHelp','emaxUpLibre1']){localStorage.setItem(k,k==='emaxGuideSeen'?'{\"sala\":1,\"reg\":1,\"hist\":1}':'1');localStorage.setItem('base:'+k,k==='emaxGuideSeen'?'{\"sala\":1,\"reg\":1,\"hist\":1}':'1')}")
        pg.reload(); pg.wait_for_timeout(2500); pg.evaluate(CLEAN)
        pg.evaluate("t=>window.rutDo(t)", rut); pg.wait_for_timeout(1200); pg.evaluate(CLEAN)
        # carga de ejemplo en el primer ejercicio
        pg.evaluate("document.querySelector('.nav [data-go=calc]').click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('#rutCard .rutH').click()"); pg.wait_for_timeout(400)
        pg.evaluate("(()=>{const x=document.getElementById('rutTm');if(x){x.value='60';x.dispatchEvent(new Event('input',{bubbles:true}))}})()"); pg.wait_for_timeout(400)
        S = steps_for(app)
        for i, (txt, acts, sel) in enumerate(S, 1):
            for a in acts:
                try: pg.evaluate(a)
                except Exception: pass
                pg.wait_for_timeout(1600)  # deja que los «?» y lo plegado se coloquen en su sitio
            pg.evaluate(CLEAN)
            if i == 6:  # metrónomo en marcha
                try:
                    pg.evaluate("document.getElementById('mPrep').value='0';document.getElementById('mPrep').dispatchEvent(new Event('change'))")
                    pg.evaluate("document.getElementById('mGo').click()"); pg.wait_for_timeout(2600)
                except Exception: pass
            if i == 7:
                try:
                    pg.evaluate("document.getElementById('mGo').click()"); pg.wait_for_timeout(600)
                    pg.evaluate("document.getElementById('seqDone')&&document.getElementById('seqDone').click()"); pg.wait_for_timeout(1500)
                    pg.evaluate("(e=>{if(e)e.hidden=true})(document.getElementById('rSum'))")  # la demo para sin repeticiones
                except Exception: pass
            pg.evaluate(HILITE, sel); pg.wait_for_timeout(350)
            pg.evaluate(CAP, [i, len(S), txt])
            if sel == '#sgB': pg.evaluate("document.getElementById('vgCap').style.bottom='168px'")  # que el rótulo no tape la barra de abajo
            pg.wait_for_timeout(250)
            f = os.path.join(work, f'{app}_{i:02d}.jpg')
            pg.screenshot(path=f, type='jpeg', quality=92)
            frames.append(f)
        b.close()
    return frames

def encode(frames, out):
    work = os.path.dirname(frames[0]); parts = []
    for i, f in enumerate(frames):
        tmp = os.path.join(work, f'part{i:02d}.tmp.mp4'); fin = tmp.replace('.tmp', '')
        fade = f"fade=t=in:st=0:d=0.3,fade=t=out:st={HOLD-0.3}:d=0.3"
        cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f, '-vf', f'format=yuv420p,loop=-1:1,trim=duration={HOLD},{fade}',
               '-c:v', 'libx264', '-crf', '23', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
        subprocess.run(cmd, check=True); os.replace(tmp, fin); parts.append(fin)
    lst = os.path.join(work, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    tmp = out + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    for p in parts: os.remove(p)

def main():
    os.makedirs(OUT, exist_ok=True)
    srv, port = serve()
    global LANG
    try:
      for LANG in ('es','en'):
        for app in ('app', 'base'):
            work = tempfile.mkdtemp(prefix=f'vg_{app}_', dir=os.path.expanduser('~'))
            name = f'{app}.mp4' if LANG == 'es' else f'{app}_en.mp4'
            try:
                fr = record(app, port, work)
                encode(fr, os.path.join(OUT, name))
                print(f'{name}: {len(fr)} pasos')
            finally:
                shutil.rmtree(work, ignore_errors=True)
        open(os.path.join(OUT, 'version.txt'), 'w').write(datetime.date.today().isoformat() + '\n')
    finally:
        srv.shutdown()

if __name__ == '__main__':
    main()
