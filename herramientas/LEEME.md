# Cómo actualizar la web

1. `python3 herramientas/fuente.py CARPETA` saca `app.html` y `base.html` de la web actual. **Parte siempre de ahí**: la web va por delante de los artefactos (EMAX App 99d99b10-e7f0-4329-87f0-79cf0fbdf472, EMAX Base 5e6ead9e-d625-452e-a811-8c62bef0bd63) y de las copias de Drive. Mete tus mejoras en esos dos archivos; si un artefacto trae algo nuevo que la web no tiene, pásalo a mano.
   - `build.py` se para si la fuente es más vieja que la web (número `emax-fuente` dentro del archivo). No quites esa comprobación. Si cambias a mano `app/index.html` o `base/index.html`, sube el número en los dos.
2. `python3 herramientas/build.py CARPETA_CON_LOS_HTML RAIZ_DEL_REPO`
   - Mete el manifest, los iconos y la línea de «añadir a pantalla de inicio».
   - En EMAX Base separa los datos con el prefijo `base:` para que no se mezclen con EMAX App en el mismo dominio.
   - Añade la cabecera compacta (`herramientas/cabecera.html`), el orden de «En sala» (`herramientas/sala.html`), el sitio de las explicaciones 🧠 y los «?» (`herramientas/ayudas.html`) y el orden de Historial (`herramientas/historial.html`), y lo plegado en Registrar y Cargas (`herramientas/plegar.html`), y los textos que faltaban en inglés (`herramientas/ingles.html`), y una sola ayuda por tarjeta con las filas más juntas (`herramientas/compacto.html`), la bola y la práctica del metrónomo (`herramientas/ritmo.html`) y el botón «❓ Dudas» con sus respuestas (`herramientas/dudas.html`: para añadir una, copia una línea de `Q`). Para cambiarlos, edita esos archivos, no los `index.html`. `herramientas/toques.html` pone en «En sala» el ejercicio que toca con sus fotos, y botones de un toque en el check-in, el dolor y las repeticiones (los campos de siempre siguen debajo y son los que se guardan).
   - `recupera.html`: plan de recuperación dentro de la app. Lee el mensaje «🩹 Plan de recuperación» del panel, guía cada ejercicio, pregunta el dolor y añade la línea `🩹 Recuperación de …` a «Mi semana», que el panel lee: si cambias ese texto, cámbialo en los dos sitios. También el modo suave (`# suave: Grupo · Ejercicio` en la rutina). Se engancha con el puente `window._RC` de cada `index.html`.
   - `ajustes.html`: ordena los ajustes del metrónomo en apartados (para qué sirve, cómo está, si calibra). Solo coloca lo que crean los otros módulos; si añades un ajuste nuevo, ponlo en `G()`. También pliega «En sala» en cajones (`F`) y escribe «Cómo se usa» (`pasos()`): si cambias el orden de las fases o dónde se respira, revisa ese texto. Y ordena Descanso (`descanso()`) y la lista de «Registrar toda la sesión» (un ejercicio abierto cada vez, `#btPr`; «¿cabía más?» con botones encima del desplegable de siempre). Y Cargas: empezar primero y el resto en cajones (`#fo_wu`, `#fo_mas`, `#fo_cg`); para llegar a algo guardado en un cajón usa `EMAX_abreEl(elemento)`.
3. Commit y push a `main`. GitHub Pages publica en 1–2 minutos.

## Fotos, voces y demás archivos (¡importante!)
Los artefactos no son solo `index.html`: también tienen `ex.json`, `fotos/*.jpg`, `voz/*.mp3` y `awake.mp4`. Todos tienen que estar en `app/` **y** en `base/`; git guarda una sola vez los archivos idénticos.
Cuando se añadan ejercicios con foto nueva:
1. Usa `list_files` del artefacto y compara los sha256 con los de `app/`.
2. Descarga solo los que falten o hayan cambiado, con `read_file paths`, máximo 4 MB por llamada.
3. Cópialos a `app/` y `base/` con la misma ruta.

## Vídeos guía (se regraban cada lunes)
`python3 herramientas/videos.py . guias` graba `guias/app.mp4` y `guias/base.mp4` con la web real (rutinas de demo en `herramientas/demo/`). Hazlo después de `build.py` y súbelo en el mismo commit. Es el vídeo de un minuto, con letra grande. Las apps lo abren con «🎬 Mira cómo va (1 minuto)», en el modo fácil, y desde Historial → ❓ Ayuda. Los pasos están en `steps_mini()`, dentro de `dia.py`. Necesita Playwright, Pillow y ffmpeg.

## Vídeo «Un día entero» (`tutorial.mp4` y `tutorial_en.mp4`, en `app/` y en `base/`)
`python3 herramientas/dia.py . CARPETA` graba los cuatro (dos apps, español e inglés) con la web real y datos inventados y los deja en `CARPETA/app/` y `CARPETA/base/`. Para grabar uno solo añade la app y el idioma: `... CARPETA app en`. Tarda unos 2 minutos cada uno. Míralos y cópialos encima de los del repo.
- Se graba aquí: **no lo sustituyas por el `tutorial.mp4` de los artefactos, que es el antiguo.**
- La versión inglesa de la app abre `tutorial_en.mp4` (lo cambia `herramientas/ingles.html`); si no está, abre el español.
- Los rótulos en inglés están en `EN`, dentro de `dia.py`. Si cambias un título en español, cambia también ahí su clave.
- No hace falta cada lunes: solo cuando cambien las pantallas. Si falta un botón, el programa se para y dice en qué paso.
- Necesita Playwright, Pillow y ffmpeg.

**Historial (`ajustes.html`, último bloque):** cada tarjeta se ve en una línea con su dato y se abre al tocarla. Para llevar a alguien a algo que está dentro, llama antes a `EMAX_abreEl(elemento)`.

**Franja de arriba (`ajustes.html`, último bloque):** `#hcRow` enseña lo pendiente (`hcCk`, `hcWk`, `hcBk`; solo el primero en dorado) y pulsa los botones de siempre; los avisos completos se abren con ▾. Un aviso nuevo se añade a la lista `P`.

**Registrar sin liarse (`carga.html`):** aviso de «mismo peso en todas» (nunca se sube después de la primera), casilla solo para apuntar que se bajó (escribe la misma nota que En sala: `Efectiva 2 con …` o `Bajé a …`), «✓ Guardado», número de ejercicios sin guardar en el menú y «Recuperarlo» para lo que quedó sin guardar otro día (`…BtAy` en el móvil, 7 días). Va suelto justo antes de `</body>`, como `siguiente.html` y `semana.html`: si lo cambias, sustituye ese trozo en las dos apps.

- `peso.html`: «⚖️ ¿Pesa mal? Cámbialo» en «En sala» (serie y descanso). Usa el puente `window.EMAX_w`. Después de la primera efectiva solo deja bajar. Si el ejercicio aún no tiene peso, «🧭 No sé qué peso poner: ayúdame» lo encuentra prueba a prueba (5 como mucho) con las repeticiones y la reserva de la fase; no sale en peso corporal ni en suave. Va justo antes de `facil.html`, al final de la página.
**Modo fácil (`facil.html`):** también pone «Paso 1 de 2 / Paso 2 de 2» en «Registrar» cuando hay un entreno sin guardar y quita «Empezar» al terminar un ejercicio. «Cargas» se abre con un solo botón grande, el paso que toca (guardar lo de otro día → check-in → entrenar → guardar → semana o copia). Solo pulsa los botones de siempre. Lo demás se pliega con la clase `mf` del `body` y sale en «Ver todo»; los avisos de dolor, vuelta tras un parón, descanso y recuperación se ven siempre. Quien llega a Cargas por un enlace ve la pantalla entera. `emaxFacilNo` = siempre abierto. También va suelto justo antes de `</body>`.
- **Final del entreno (`facil.html`)**: el resumen quita los cuadros sin dato, el botón grande es «Listo, he terminado» y los avisos (`window.toast`) salen de uno en uno; los de logros esperan a que no haya nada delante.
- **Dudas (`dudas.html`)**: cuatro preguntas según la pantalla (`YA`), ocho temas (`G`) y buscador que perdona una letra. Cada fila de `Q` es [tema, pregunta, respuesta, question, answer, palabras de búsqueda, [pantalla, sitio]]. Si se cambia el nombre de un botón, revisar las respuestas que lo nombran.
- **Tarjeta de la serie (`#mSerE`, en `facil.html`)**: lee el texto de `#mSerH` y lo enseña con el peso y las repeticiones en grande. `#mSerH` sigue ahí, oculto, porque otras piezas lo leen; si no entiende el texto, enseña la línea de siempre.
- **Cargas en una sola tarjeta (`#mfC`, en `facil.html`)**: arriba, lo de hoy (`#mfL`, cada ejercicio con su peso; tocarlo lleva a hacerlo) y el botón del paso que toca. «Más opciones» (antes «Ver todo») abre debajo lo demás sin repetir el día: la clase `mfA` esconde en `#sesCard` y `#hcRow` lo que ya sale en la tarjeta.
- **«Historial» y «Registrar» cortos (en `facil.html`)**: en los dos se quita la franja de arriba (`#hcRow`), porque todo lo suyo está en «Cargas → Más opciones». En «Historial» las tarjetas plegadas van de dos en dos (`.hiG`, `.hiK`); la que se abre ocupa todo el ancho. En «Registrar», «Registrar toda la sesión» espera plegada (`#btCard.pl`) mientras no haya nada hecho, escrito ni de otro día; «Apuntarlo a mano» o un «Llévame» la abren. Tras el check-in se ve el consejo principal y el resto con «Ver consejos más» (`#ckAdvM`).
