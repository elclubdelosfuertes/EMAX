# Cómo actualizar la web

1. Descarga los HTML vivos de los artefactos EMAX App (99d99b10-e7f0-4329-87f0-79cf0fbdf472) y EMAX Base (5e6ead9e-d625-452e-a811-8c62bef0bd63) como `app.html` y `base.html` en una carpeta.
2. `python3 herramientas/build.py CARPETA_CON_LOS_HTML RAIZ_DEL_REPO`
   - Mete el manifest, los iconos y la línea de «añadir a pantalla de inicio».
   - Hace que la pantalla del código acepte también una copia EMAXCOPIA1.
   - En EMAX Base separa los datos con el prefijo `base:` para que no se mezclen con EMAX App en el mismo dominio.
3. Commit y push a `main`. GitHub Pages publica en 1–2 minutos.
