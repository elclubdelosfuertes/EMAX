#!/usr/bin/env python3
"""Graba los vídeos guía de EMAX App y EMAX Base a partir de la web real del repo.

Uso: python3 herramientas/videos.py RAIZ_DEL_REPO [CARPETA_SALIDA]
Salida: guias/app.mp4 y guias/base.mp4 (y guias/version.txt con la fecha).

Es el vídeo de un minuto: solo lo imprescindible y con letra grande. Los pasos están en
`steps_mini()` de dia.py, que es quien graba tocando la app de verdad: si un botón deja de
existir, se para y dice en qué paso. Para uno solo añade app e idioma: `... guias app en`.
Se vuelve a grabar cada lunes. Necesita playwright (chromium), Pillow y ffmpeg.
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

def main():
    import dia; dia.V.ROOT = ROOT
    os.makedirs(OUT, exist_ok=True)
    srv, port = serve()
    SOLO = sys.argv[3:5]
    try:
      for LANG in ('es','en'):
        for app in ('app', 'base'):
            if SOLO and [app, LANG] != SOLO: continue
            work = tempfile.mkdtemp(prefix=f'vg_{app}_')
            name = f'{app}.mp4' if LANG == 'es' else f'{app}_en.mp4'
            try:
                fr = dia.record(app, port, work, LANG, mini=True)
                dia.encode(fr, os.path.join(OUT, name), work)
                print(f'{name}: {sum(d for _, d in fr):.0f} s')
                if os.environ.get('DIA_FOTOS'): shutil.copytree(work, os.path.join(os.environ['DIA_FOTOS'], 'mini_' + name[:-4]), dirs_exist_ok=True)
            finally:
                shutil.rmtree(work, ignore_errors=True)
        open(os.path.join(OUT, 'version.txt'), 'w').write(datetime.date.today().isoformat() + '\n')
    finally:
        srv.shutdown()

if __name__ == '__main__':
    main()
