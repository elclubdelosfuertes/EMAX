# Cómo actualizar la web

1. Descarga los HTML vivos de los artefactos EMAX App (99d99b10-e7f0-4329-87f0-79cf0fbdf472) y EMAX Base (5e6ead9e-d625-452e-a811-8c62bef0bd63) como `app.html` y `base.html` en una carpeta.
2. `python3 herramientas/build.py CARPETA_CON_LOS_HTML RAIZ_DEL_REPO`
   - Mete el manifest, los iconos y la línea de «añadir a pantalla de inicio».
   - Hace que la pantalla del código acepte también una copia EMAXCOPIA1.
   - En EMAX Base separa los datos con el prefijo `base:` para que no se mezclen con EMAX App en el mismo dominio.
   - Añade la cabecera compacta (`herramientas/cabecera.html`), el orden de «En sala» (`herramientas/sala.html`), el sitio de las explicaciones 🧠 y los «?» (`herramientas/ayudas.html`) y el orden de Historial (`herramientas/historial.html`), y lo plegado en Registrar y Cargas (`herramientas/plegar.html`). Para cambiarlos, edita esos archivos, no los `index.html`.
3. Commit y push a `main`. GitHub Pages publica en 1–2 minutos.

## Fotos, voces y demás archivos (¡importante!)
Los artefactos no son solo `index.html`: también tienen `ex.json`, `fotos/*.jpg`, `voz/*.mp3` y `awake.mp4`. Todos tienen que estar en `app/` **y** en `base/`; git guarda una sola vez los archivos idénticos.
Cuando se añadan ejercicios con foto nueva:
1. Usa `list_files` del artefacto y compara los sha256 con los de `app/`.
2. Descarga solo los que falten o hayan cambiado, con `read_file paths`, máximo 4 MB por llamada.
3. Cópialos a `app/` y `base/` con la misma ruta.

## Vídeos guía (se regraban cada lunes)
`python3 herramientas/videos.py . guias` graba `guias/app.mp4` y `guias/base.mp4` con la web real (rutinas de demo en `herramientas/demo/`). Hazlo después de `build.py` y súbelo en el mismo commit. Las apps los abren desde Historial → ❓ Ayuda → «▶ Ver el vídeo guía». Si cambian los botones, revisa los selectores de `steps_for()`.
