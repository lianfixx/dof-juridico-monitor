# Paquete de entrega

Genera los cuatro archivos y el correo HTML a partir de `content.js` y `guia.js` (esquema en `content.ejemplo.js`).

```
NODE_PATH=/ruta/node_modules node scripts/paquete/build.js DIR_CONTENIDO DIR_SALIDA   # DOCX del reporte y de la guía
node scripts/paquete/email.js DIR_CONTENIDO DIR_SALIDA                                 # Correo_revision_*.html
soffice --headless --convert-to pdf DIR_SALIDA/*.docx --outdir DIR_SALIDA             # PDF
python3 scripts/paquete/audit.py DIR_CONTENIDO/evidencias.json                          # auditoría literal (100 % o no sale)
node scripts/paquete/estilo.js DIR_CONTENIDO                                           # forma: medidas, comillas, dos puntos, muletillas, apartados de la guía (sin errores o no sale)
NODE_PATH=/ruta/node_modules node scripts/paquete/igualar.js entrada.docx salida.docx  # solo para corregir un Word generado antes del 01/12/2026
```

El Word y el PDF se ven igual (01/12/2026). `build.js` pasa cada DOCX por `igualar.js`, que fija el interlineado de forma que Word, Google Docs y LibreOffice lo lean igual, y da al número de página el formato del pie. Antes, Word y Google Docs mostraban el texto más apretado que el PDF y con otro número de páginas.

Requiere `docx` (npm) y LibreOffice. Los nombres salen `Actualizacion_DOF_SJF_<sufijo>` los martes y `Actualizacion_DOF_<sufijo>` los jueves (sin filas del Semanario cuando `C.sjf` está vacío). El reporte lleva una sola tabla bajo «Lo relevante», sin párrafos de resumen (forma aprobada por Emi el 24/11/2026). Desde el 28/12/2026 el correo es solo para Emi y abre con `resumen`. Comprobar siempre: resumen 80–200 palabras, sin leyendas visibles, y revisar el PDF renderizado.
