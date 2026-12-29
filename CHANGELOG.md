# Changelog

Formato inspirado en Keep a Changelog. Versionado SemVer.

## [Unreleased]
### Paquete — 2026-12-29: sin línea doble antes de «Qué estudiar primero»
- Agente: Claude Code (sesión en la nube con Emi, claude-opus-5-6)
- Solicitud: remate del cambio 1.7.0 pedido por Emi el 28/12/2026.
- Cambios: `email.js` separa «Qué estudiar primero» con espacio y ya no con una raya, que quedaba pegada a la última fila de la tabla. Las tareas programadas de cierre del martes y del jueves ya tienen el texto vigente de `prompts/tareas/`. El primer correo con el formato nuevo salió el 29/12/2026 a las 06:35, solo a Emi y con sus cuatro adjuntos.
- Archivos: `scripts/paquete/email.js`, este registro.
- Verificación: `python3 -m pytest -q`, `ia/test_guard.py` y `ia/check_skill.py`.
- Pendiente: ninguno.
### Lector por API — 2026-12-29: unión con la regla de listas de claves (pull request 44)
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); conflicto de este pull request con `main` después de la fusión del 44.
- Cambio: solo documentación y registro. El punto 4 de `references/api.md` conserva la regla del 40 (partir en mitades en llamada directa) y suma la del 44 (lista de claves como respaldo de la tabla numérica). No chocan: la del 44 actúa en `comprobar`, antes de que un bloque quede `SIN_PUBLICACIONES`.
- Verificación: `python3 -m pytest -q` completo en verde.
- Archivos: `references/api.md`, este registro.
### Lector por API — 2026-12-29: un bloque de lista de claves (NIV) que el lector no anota ya no deja la entrega en PARCIAL
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026)
- Hecho que lo motiva: las corridas 52423753203, 52426993700 y 52432241242 (28/12/2026, entrega 2026-12-29) quedaron en `PARCIAL` por un solo bloque de 79: 28122026-MAT, páginas 61 a 90, una lista de números de identificación vehicular (una clave por línea, continuación sin título de una publicación que empezó antes; solo trae además el encabezado de cada página). El lector (Sonnet, dos intentos por llamada directa) no devolvió publicaciones y, aunque la última línea sí coincidió, `comprobar` lo dejó en `SIN_PUBLICACIONES`. El bloque vecino de la misma lista (páginas 91 a 120) salió íntegro con un trozo de continuación sin código. La reparación del 22/12/2026 no lo cubría: `es_tabla_numerica` exige 90 % de dígitos por página y esas páginas dan entre 41 % y 57 %.
- Cambio: función nueva `es_lista_de_claves`. Reconoce un bloque en el que todas las páginas, quitando el encabezado del DOF y las líneas vacías, tienen al menos 95 % de líneas que son una sola clave alfanumérica (mayúsculas y dígitos, sin espacios, de 8 a 40 caracteres, con algún dígito) y al menos 20 claves, sin palabras normativas ni títulos del índice (las mismas exclusiones de `es_tabla_numerica`). Se usa solo como alternativa dentro de `anotar_tabla_sin_notas`: cuando el bloque no trae publicaciones y su última línea se comprobó, el control registra el trozo «Continuación de lista de claves (sin título en el bloque)» con los mismos campos que el de tabla (sin código, `completa_en_bloque` falso, tipo «otro», relevancia «ninguna», «no consta», sin citas, todas las páginas) y un aviso propio; el bloque queda `INTEGRO`. Vale igual en `comprobar` y en la revalidación sin nueva llamada de `resolver`. No cambian `es_tabla_numerica`, `tabla_confirmada` ni el plan: una lista de claves la sigue leyendo el modelo lector y no cuenta en `bloques_tabla_numerica`. El texto del trozo y del aviso de las tablas numéricas tampoco cambia. Una lista de palabras (sin dígitos), una página de prosa, una palabra normativa, un título del índice, una página con menos de 20 claves, varias claves por línea o una última línea que no coincide dejan el bloque como estaba.
- Verificación: cinco pruebas nuevas en `tests/test_lector_api.py`, con claves inventadas (cuatro fallan sin el cambio; la quinta fija que una última línea falsa no se anota); 144 pruebas, `ia/test_guard.py` e `ia/check_skill.py`. Con una copia de los datos reales de la entrega 2026-12-29 y sin llamar a la API: el bloque está en el plan, su sha256 coincide con el de la nota, `es_tabla_numerica` da falso y `es_lista_de_claves` verdadero, la nota se revalida sin lectura nueva (79 de 79 bloques reutilizados, costo de lectura 0, ninguna otra nota cambia) y la entrega queda `INTEGRO`, sin bloques con problema; los dos trozos de la lista heredan el código de la publicación abierta. Barrido sobre las 11 entregas guardadas (702 bloques, 12 742 páginas): la función reconoce solo dos bloques, los dos de esa lista (páginas 61 a 90 y 91 a 120); página por página, solo las páginas 51 a 122 de esa edición. Las 696 notas `INTEGRO` no cambian y el otro bloque en `SIN_PUBLICACIONES` (prosa) sigue sin anotarse.
- Pendiente: como la nota del bloque cambia, la siguiente corrida de esa entrega vuelve a pagar la síntesis. No se sabe por qué el lector no anotó nada en ese bloque.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-29: unión con la skill 1.7.0
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); conflicto de este pull request con `main` después del cambio del 28/12.
- Cambio: solo este registro (las dos entradas quedaron en conflicto por estar arriba). El código del lector no choca con la skill 1.7.0, que toca el paquete, las tareas de cierre y la redacción.
- Verificación: `python3 -m pytest -q` completo en verde.
- Archivos: este registro.
### Skill 1.7.0 — 2026-12-28: el DOF es solo para Emi
- Agente: Claude Code (sesión en la nube con Emi, claude-opus-5-6)
- Solicitud: Emi, 28/12/2026, en chat, sobre para quién es el DOF: «es solo para mí justamente».
- Cambios: ya no se redacta correo ni comentario para el Lic. Castorena. El correo a Emi abre con «Lo principal» (`resumen` en content.js, 80–200 palabras, sin saludo ni firma) y sigue con lo relevante, qué estudiar primero, otros avisos y la nota de control. La guía deja de decir que no forma parte del envío y pierde el comentario sugerido. El reporte, la guía, la lectura íntegra, las compuertas, los horarios, los cuatro adjuntos y los asuntos del correo no cambian. El correo a un tercero se conserva apagado para un trabajo nuevo: solo sale si content.js trae `destinatario`, y `estilo.js` marca error si alguien lo escribe sin eso. El núcleo de redacción, que también lee el lector por API, dice «a un colega» en lugar de «al Licenciado».
- Archivos: `SKILL.md` y sus puentes, `references/redaccion.md`, `references/box.md`, `references/sjf-y-distribucion.md`, `scripts/paquete/` (email.js, build.js, estilo.js, content.ejemplo.js, README.md), `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `templates/`, `docs/`, `README.md` y `tests/`.
- Verificación: `python3 -m pytest -q` (139 aprobadas, con una prueba nueva de este cambio), `ia/check_skill.py`, `ia/test_guard.py` y una entrega ficticia armada y revisada a la vista (correo, reporte y guía). Las dos tareas de cierre se actualizan con el texto de `prompts/tareas/`.
- Pendiente: el lector nocturno y el del viernes aún dicen «para el Lic. Castorena» en su presentación; no redactan nada para él y no cambia su trabajo.
### Lector por API — 2026-12-22: unión con la regla de tablas numéricas sin notas (pull request 43)
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); conflicto de este pull request con `main` después de la fusión del 43.
- Hecho que lo motiva: el 43 cambió el punto 4 de «Cómo garantiza la lectura» (bloque sin publicaciones) y este pull request, con el 40 dentro, también.
- Cambio: solo documentación y registro. Las dos reglas conviven sin choque: la del 43 actúa en `comprobar`, así que una tabla numérica pura con su última línea comprobada nunca llega a `SIN_PUBLICACIONES`; la del 40 (partir en mitades en llamada directa) solo actúa sobre lo que sí queda `SIN_PUBLICACIONES`. El punto 4 de `references/api.md` describe las dos.
- Verificación: `python3 -m pytest -q` completo en verde (144).
- Archivos: `references/api.md`, este registro.
### Lector por API — 2026-12-22: un bloque de tabla numérica que el lector no anota ya no deja la entrega en PARCIAL
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026)
- Hecho que lo motiva: las corridas 50943652328, 50946852112 y 50952965955 (21/12/2026, entrega 2026-12-22) quedaron en `PARCIAL` por un solo bloque de 100: 21122026-MAT, páginas 295 a 299, uno de los 24 bloques de precios promedio del INPC (tabla de claves y cifras, continuación sin título de una publicación que empezó antes). Haiku no devolvió publicaciones, la relectura con Sonnet tampoco (tres intentos en total) y, aunque la última línea sí coincidió, `comprobar` lo dejó en `SIN_PUBLICACIONES`. Los bloques vecinos de la misma tabla salieron íntegros con un trozo de continuación sin código.
- Cambio: función nueva `anotar_tabla_sin_notas`. Cuando un bloque no trae publicaciones, su última línea se comprobó y `es_tabla_numerica` lo confirma (todas las páginas con 90 % de dígitos o más, sin palabras normativas ni títulos del índice), el control registra el trozo de continuación (sin código, `completa_en_bloque` falso, tipo «otro», relevancia «ninguna», campos «no consta», sin citas, todas las páginas del bloque) con un aviso en la nota, y el bloque queda `INTEGRO`. `comprobar` la usa antes de poner `SIN_PUBLICACIONES`; `resolver` la usa para revalidar sin nueva llamada una nota en disco en `SIN_PUBLICACIONES` con el mismo sha256. `tabla_confirmada` no cambió: esa nota la cumple (un trozo, relevancia «ninguna»), así que una tabla que Haiku deja vacía ya no se relee con Sonnet; con más de dos trozos o relevancia alta o media se sigue releyendo. Un bloque que no es tabla pura sigue en `SIN_PUBLICACIONES` y una tabla con última línea que no coincide, en `ULTIMA_LINEA_NO_COINCIDE`. En el preliminar el trozo hereda el código de la publicación abierta del bloque anterior (`heredar_codigos`, sin cambios).
- Verificación: ocho pruebas nuevas en `tests/test_lector_api.py`, con datos sintéticos (seis fallan sin el cambio; las otras dos fijan lo que no debe relajarse); 138 pruebas. Con una copia de los datos reales de la entrega 2026-12-22 y sin llamar a la API: el bloque está en el plan, su sha256 coincide con el de la nota, `es_tabla_numerica` da verdadero, la nota se revalida sin lectura nueva (100 de 100 bloques reutilizados, costo de lectura 0) y la entrega queda `INTEGRO`, sin bloques con problema.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-17: unión con la regla del pie (pull request 42)
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); conflicto de este pull request con `main` después de la fusión del 42.
- Hecho que lo motiva: el 42 (sesión de Emi, fusionado el 17/12) resolvió el mismo bloque del 16/12 con otra regla: el pie «Página n de m» de la última página vale si está en ella. Las dos reglas se complementan (la del pie sirve sin OCR; la de la capa de texto, para cualquier línea final antes del OCR) y se conservan juntas.
- Cambio: `coincide_final` aplica las dos. La prueba de la capa de texto ya no afirma que el pie de una última página sin OCR se rechace (ahora lo acepta la regla del pie) y comprueba lo mismo con otra línea de esa capa. La regla de «casi igual» con los mismos números sigue impidiendo aceptar el pie de la página anterior.
- Verificación: `python3 -m pytest -q` completo en verde; con el bloque real, el pie de la página 89 vale y el de la 88 no.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-17: la regla de «casi igual» exige los mismos números
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); ajuste pedido por la guardia al revisar la reparación anterior del mismo día y hecho por un subagente Fable.
- Hecho que lo motiva: al revisar la reparación anterior con el bloque real, la guardia vio que `coincide_final` también aceptaba el pie de la penúltima página («Página 88 de 193» por «Página 89 de 193») por la regla de «casi igual» (semejanza 0.92 contra 0.85). Eso daría por bueno a un lector que se hubiera detenido una página antes. La regla ya lo permitía sin OCR, cuando el pie es la última línea del bloque; la reparación anterior lo extendió a la capa de texto.
- Cambio: en `_esta_entre`, la regla de semejanza de 0.85 solo vale si las dos líneas traen las mismas secuencias de dígitos. Las demás reglas (idéntica, parte de una, abarca varias, final común) no cambian. Corrige y completa la entrada anterior, que no se reescribe.
- Verificación: prueba nueva en `tests/test_lector_api.py` (`test_casi_igual_exige_los_mismos_numeros`), con texto sintético, que falla sin el cambio y pasa con él: el pie largo de la penúltima página no vale con OCR en la última página ni sin OCR, y el OCR corregido al copiar sigue valiendo cuando los números son los mismos; 135 pruebas. El subagente no lo probó con el bloque real.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-17: la última línea de la capa de texto vale aunque la página traiga OCR
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); reparación hecha por un subagente Fable y revisada por la guardia.
- Hecho que lo motiva: el 16/12/2026, en un anexo de 193 páginas con OCR en todas, un bloque quedó en `ULTIMA_LINEA_NO_COINCIDE` y la entrega en `PARCIAL`. Cada página viaja como capa de texto del PDF, la línea `[OCR de la página n; …]` y el texto del OCR. El lector (lote y llamada directa) copió como última línea el pie impreso de la última página, que es la última línea de su capa de texto; `coincide_final` lo rechazó porque las ocho líneas finales del bloque caían todas dentro del OCR, que reordena las columnas y termina en otra línea. La lectura estaba completa; costó 33 minutos y unos 1.8 USD más, hasta que otra corrida releyó el bloque.
- Cambio: `coincide_final` acepta también, con las mismas reglas (idéntica si es corta; parte, final común o casi igual si es larga), una línea que esté entre las ocho últimas de la capa de texto de la última página del bloque, es decir, entre su marcador `<<<PÁGINA n>>>` y su línea `[OCR de la página n; …]`. Solo de la última página y solo si trae OCR anexado; de las páginas anteriores no vale nada. La comparación pasó a una función auxiliar (`_esta_entre`) que usan las dos listas de líneas; lo demás del lector no cambia.
- Verificación: prueba nueva en `tests/test_lector_api.py`, con texto sintético, que falla sin el cambio y pasa con él; incluye los casos que siguen sin valer (pie de una página anterior, línea de la última página fuera de sus líneas finales, número parecido, última página sin OCR); 134 pruebas. No se probó con el bloque real.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-16: el pie «Página n de m» de la última página vale como línea final
- Agente: Claude Code (Opus 5.5), tarea de Emi en Claude Duet «Averiguar por qué falló el lector del DOF por API»
- Hecho que lo motiva: la corrida 49949317184 (16/12/2026, entrega 2026-12-17) quedó en `PARCIAL` por un solo bloque de 50: el listado de peritos del PJF 2027, páginas 68 a 89. Es una tabla que la extracción deja por columnas, de modo que el pie «Página 89 de 193» queda a media página y el texto termina en la columna de circuitos. El lector dio el pie como última línea y `coincide_final` lo rechazó.
- Cambio: `coincide_final` acepta el pie «Página n de m» cuando n es la última página del bloque y el pie está en el texto de esa página. Sigue rechazando el pie de otra página y uno que no esté en la última.
- Verificación: prueba nueva en `tests/test_lector_api.py` que falla sin el cambio y pasa con él; 130 pruebas. Con los datos reales de la entrega 2026-12-17 (sha256 coincide), la nota de ese bloque se revalida sin llamar a la API y la entrega queda íntegra, 50 de 50 bloques.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-15: un bloque que sale vacío en llamada directa se lee en mitades
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026); reparación hecha por un subagente Fable y revisada por la guardia.
- Hecho que lo motiva: en la entrega 2026-12-15 el mismo bloque (24 páginas, 5 publicaciones) salió con publicaciones por lote y vacío en las cinco llamadas directas de tres corridas (unos 60 tokens de salida, `SIN_PUBLICACIONES`). El arreglo del mismo día impide que esa lectura vacía borre una buena, pero en disco ya quedó la nota vacía: la siguiente corrida lo tendría como único pendiente (sin lote), lo pediría igual por llamada directa y volvería a salir vacío.
- Cambio: en llamada directa con el modelo lector, una respuesta `SIN_PUBLICACIONES` ya no repite la misma petición: el bloque se parte en dos mitades con la misma maquinaria de las respuestas cortadas (`DIVIDIDO`, hasta tres divisiones) y cada mitad se lee aparte. Si hay una lectura previa con más publicaciones se conserva como antes; un bloque que ya no se puede partir se repite una vez y queda con problema.
- Verificación: cuatro pruebas nuevas en `tests/test_lector_api.py` (tres fallan sin el cambio), incluida la reanudación desde una nota vacía en disco con un solo pendiente; 133 pruebas.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-15: una relectura peor ya no borra una lectura buena
- Agente: Claude Code (Opus 5.5), tarea de Emi en Claude Duet «Averiguar por qué falló el lector del DOF por API»
- Solicitud: Emi, 15/12/2026, «AUDITA Y DEJA A LA PERFECCIÓN FUNCIONANDO» y su sí a subir y fusionar este arreglo.
- Hecho que lo motiva: la entrega 2026-12-15 falló tres veces el 14/12 por un solo bloque (11122026-VES, páginas 1 a 24). En la corrida de las 19:18 (lote) el lector trajo las 5 publicaciones, pero copió la penúltima línea con el principio cambiado (semejanza 0.83 contra 0.85) y quedó en `ULTIMA_LINEA_NO_COINCIDE`. Las corridas de las 19:30 y 20:18, con un solo bloque pendiente, lo releyeron por llamada directa sin la nota anterior; esas lecturas salieron casi vacías (0 publicaciones) y sobrescribieron la buena, con 3 títulos del índice sin nota. La suscripción hizo el relevo esa noche.
- Cambio: `coincide_final` acepta una línea larga que comparte con una de las líneas finales un final de al menos 30 caracteres y el 60 % de su largo. La relectura directa recibe como lectura previa la mejor nota con publicaciones (la del lote de la misma corrida o la que dejó en disco una corrida pasada que no quedó íntegra) y, si la repetición no sale íntegra y trae menos publicaciones, conserva la anterior con un aviso.
- Verificación: dos pruebas nuevas en `tests/test_lector_api.py` que fallan sin el cambio y pasan con él; 129 pruebas. Con los datos reales de la entrega 2026-12-15 y la nota del lote de las 19:18, la versión anterior relee el bloque y lo deja sin publicaciones (como pasó); esta lo revalida como íntegro sin llamar a la API y deja 26 de 26 bloques íntegros y 0 títulos sin nota.
- Pendiente: no se sabe por qué la llamada directa de ese bloque devolvió 0 publicaciones tres veces; este cambio impide que borre una lectura buena, pero no hace que la llamada directa la lea.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
### Lector por API — 2026-12-10: la última página en blanco ya no deja la entrega en PARCIAL
- Agente: Claude Code (ejecución programada)
- Solicitud: tarea programada «DOF · guardia del lector por API» (pedida por Emi el 23/11/2026)
- Hecho que lo motiva: la corrida 48447227247 (09/12/2026) quedó en `PARCIAL` por un solo bloque: un anexo de reglas de operación con la última página en blanco (el OCR corrió y no reconoció nada). Esa página solo deja su marcador `<<<PÁGINA n>>>`, que es de verdad la última línea con texto del bloque; el lector lo copió dos veces (lote y directo) y `coincide_final` lo rechazó porque las líneas finales descartan los marcadores. La lectura estaba completa.
- Cambio: `coincide_final` acepta el marcador de la última página del bloque cuando esa página no tiene contenido (tolera espacios alrededor). Sigue rechazando el marcador de una página anterior, uno con otro número y el de la última página si tiene texto; la última línea de la página anterior se sigue aceptando como antes. Una nota previa en `ULTIMA_LINEA_NO_COINCIDE` con publicaciones se revalida sin nueva llamada (condición de `resolver()` sin cambios).
- Verificación: prueba nueva en `tests/test_lector_api.py` que falla sin el cambio y pasa con él; 127 pruebas; con el bloque real (sha256 coincide) el marcador de su última página se acepta, los de otra página no, y su nota previa se revalidaría.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.

### Paquete — 2026-12-03: número de página en el Word aunque la librería parta el campo
- Agente: Claude Code (Opus 5.5), revisión programada de la sesión de chat de Emi
- Hecho que lo motiva: el Word del cierre del jueves 03/12 (`Actualizacion_DOF_02-12_03-12-2026.docx`) salió con el interlineado y la tabla iguales al PDF (3 páginas, 518/488/339 palabras), pero el campo de número de página del pie sin resultado. La librería docx del box pone cada parte del campo PAGE en su propio `w:r`, y `igualar.js` solo reconocía la forma de un solo `w:r`. Word lo recalcula al abrir; la vista previa del teléfono y Pages pueden dejarlo vacío.
- Cambio: `igualar.js` agrega el resultado «1», con el formato del pie, también cuando el campo viene partido. La forma anterior se conserva.
- Verificación: prueba nueva en `tests/test_sincronia.py` que falla sin el cambio y pasa con él; 126 pruebas; el Word del 03/12 pasado por `igualarDocx` conserva 3 páginas y las mismas palabras por página.
- Archivos: `scripts/paquete/igualar.js`, `tests/test_sincronia.py`, este registro.

### Skill 1.6.2 — 2026-12-02: título de SKILL.md al día
- Agente: Claude Code (sesión de chat de Emi, claude-fable-5-2)
- Cambio: el título de `SKILL.md` decía 1.6.1; queda en 1.6.2, como su encabezado y el README.
- Archivos: `SKILL.md`, este registro.

### Skill 1.6.2 — 2026-12-01: el cierre hace el relevo si la noche no corrió
- Agente: Claude Code (sesión de chat de Emi, claude-fable-5-2)
- Solicitud: Emi, 01/12/2026, tras la auditoría: «recuerda que el trabajo no es doble» y «haz todo».
- Hecho que lo motiva: el lunes 30/11 la suscripción llegó a su límite de uso; fallaron al arrancar la lanzadora de las 20:17 y el lector nocturno de las 21:41 (`USAGE_LIMIT_REACHED`). El lector por API sí había corrido (19:17). El cierre del martes usó sus notas sin `RELEVO_API.json`, fuera de su texto, y entregó a tiempo.
- Cambio: los dos cierres hacen el relevo ellos mismos cuando no existe `RELEVO_API.json`: `relevo_lista.py`, `relevo.py comprobar`, lanzamiento único del lector por API si no hay estado (fecha base de ayer, sin lote, espera de 30 minutos), muestra de control y `RELEVO_API.json` con `hecho_por: "cierre"`. Lo que la API dejó íntegro no se relee.
- Archivos: `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `references/api.md`, `SKILL.md` (versión y título), `README.md`, `tests/test_sincronia.py`, este registro. Después se actualiza el texto de las dos tareas programadas de cierre.
- Verificación: `python3 -m pytest -q` aprobado (125).
- Pendiente: Emi guarda la tarjeta de la skill 1.6.2.

### Registro — 2026-12-01: precisión sobre el arreglo del Word (auditoría)
- Agente: Claude Code (sesión de chat de Emi, claude-fable-5-2)
- Solicitud: Emi, 01/12/2026: «Audita por favor a fondo».
- Corrección de dos afirmaciones de las entradas de hoy: (1) «El PDF no cambia» no es exacto. Con `igualar.js` el PDF conserva letras, tabla y distancias, pero las líneas pueden moverse hasta unos 3 puntos por página frente al generador anterior (el interlineado se guarda en 240avos de línea y el título queda unos 2.5 puntos más compacto). Desde ahora el PDF sale del mismo Word ya igualado, así que los dos coinciden por construcción. (2) En la entrega del 01/12, el reporte corregido coincide con su PDF página por página (mismas palabras en cada una); la guía corregida tiene las mismas 4 páginas, pero el salto entre páginas cae unas dos líneas distinto que en el PDF enviado en la mañana.
- Sin probar: Word de escritorio o del teléfono y Pages (no hay en la sesión). Probado: LibreOffice y Google Docs.
- Se descartaron dos variantes: `lineRule="exact"` (LibreOffice igual al PDF, pero Google Docs lo comprime a 3 páginas) y `atLeast` (mismas páginas, texto unos 3 puntos más abajo dentro de cada fila).
- Archivos: este registro.

### Paquete — 2026-12-01: la tabla del Word sin cuadrícula, como en el PDF
- Agente: Claude Code (sesión de chat de Emi, claude-opus-5-5)
- Solicitud: Emi, 01/12/2026, al recibir el Word corregido: «tomaste el otro formato, quiero el de pdf que es una tabla sin bordes».
- Causa: la librería docx da a la tabla un borde negro completo y lo apaga celda por celda con `val="none"`. LibreOffice y Google Docs lo respetan, pero otros visores (Word en el teléfono, Pages, la vista previa de iOS) dibujan la cuadrícula completa.
- Cambio: `igualar.js` deja la tabla sin borde propio, usa `val="nil"` en las celdas (solo queda la línea gris bajo cada fila y la negra bajo el encabezado) y fija el ancho de columnas (`tblLayout` en el lugar que pide el esquema de Word).
- Archivos: `scripts/paquete/igualar.js`, `tests/test_sincronia.py`, este registro.
- Verificación: el PDF de LibreOffice no cambia (4 páginas el 01/12); la importación real en Google Docs sale igual, sin cuadrícula (archivo de prueba a la papelera); el XML de los dos DOCX se valida. `python3 -m pytest -q` aprobado.
- Pendiente: ninguno. Reporte y guía del 01/12 reenviados a Emi.

### Paquete — 2026-12-01: el Word se ve igual que el PDF
- Agente: Claude Code (sesión de chat de Emi, claude-opus-5-5)
- Solicitud: Emi, 01/12/2026, en chat: «la versión final en mis reportes en pdf y word son diferentes, quiero que sea el mismo estilo de pdf por favor, arregla eso».
- Causa: la librería docx escribe el interlineado (`w:line`) sin `w:lineRule`. LibreOffice, que arma el PDF, lo lee como exacto (252 = 12.6 pt) y Word y Google Docs como múltiplo (252 = 1.05 líneas). En la entrega del 01/12 el PDF salió de 4 páginas y el mismo Word abierto en Google Docs de 3, con el texto más apretado. El número de página salía en el PDF con letra por defecto (más grande y con serifas).
- Cambio: `scripts/paquete/igualar.js` convierte cada interlineado en el múltiplo que da la misma distancia que el PDF (`(line / 20) / (1.149 × tamaño de letra mayor del párrafo)`, con `lineRule="auto"`) y parte el número de página en corridas con el formato del pie. `build.js` lo aplica a los dos DOCX. Sirve también como programa para corregir un Word ya generado. El PDF no cambia.
- Archivos: `scripts/paquete/igualar.js`, `scripts/paquete/build.js`, `scripts/paquete/README.md`, `tests/test_sincronia.py`, este registro.
- Verificación: con la entrega ficticia y con la del 01/12, el PDF de LibreOffice y el de Google Docs (importación y exportación reales, archivos de prueba enviados después a la papelera) dan las mismas distancias entre líneas (12.6 pt en el cuerpo, 13.8 pt en el texto gris), el mismo número de páginas (4 de 4 el 01/12) y el mismo corte de filas. `python3 -m pytest -q` aprobado; la prueba de la tabla única comprueba ahora `lineRule` y el número de página.
- Pendiente: ninguno. A Emi se le entregaron el reporte y la guía del 01/12 corregidos.

### Skill 1.6.1 — 2026-11-26: auditoría de la escala de relevancia
- Agente: Claude Code (sesión de la guardia del lector por API, claude-fable-5-2)
- Solicitud: Emi, 26/11/2026, en chat: «Haz todo, tienes mi autorización. Al final audita de fondo por favor».
- Hallazgos de la auditoría y corrección: (1) si `references/relevancia.md` faltara o perdiera sus marcadores, el lector por API habría leído sin escala y sin avisar; ahora `tests/test_lector_api.py` (el archivo que el workflow corre antes de pagar) falla si la escala no está en la instrucción, y `ESTADO_API.json` lo dice en `escala_relevancia`. (2) La tarea del Semanario del viernes seguía con el criterio anterior («fiscal/PLD/administrativa/amparo»), más estrecho que `docs/sjf/METODO.md`; ahora propone también jurisprudencia de trascendencia nacional de otra materia (inconstitucionalidad de normas generales, derechos humanos, laboral y seguridad social, electoral, relevancia social o política), con su sección en `references/relevancia.md`. (3) La guardia comprueba `escala_relevancia` y evalúa la relevancia mal puesta contra la escala.
- Sin cambio: la instrucción que recibe el lector por API es la de la 1.6.0 (la sección del Semanario queda fuera de los marcadores). Costo medido de la escala: unos 770 tokens más por bloque, cerca de 0.02 USD por corrida de miércoles y 0.06 por corrida de lunes, en lote.
- Archivos: `references/relevancia.md`, `prompts/tareas/sjf-viernes.md`, `scripts/api/lector_api.py`, `references/guardia.md`, `references/api.md`, `SKILL.md`, `README.md`, `tests/test_lector_api.py`, `tests/test_sincronia.py`, este registro.
- Verificación: `python3 -m pytest -q` 124 aprobadas; la petición armada con `cuerpo_de` lleva la escala y las materias nuevas. Textos de las tareas «lector nocturno (con relevo)», «cierre martes (con relevo)», «cierre jueves (con relevo)» y «SJF viernes» actualizados igual que `prompts/tareas/`, con autorización de Emi en la conversación.
- Pendiente: la skill instalada en la cuenta de Claude de Emi sigue en la 1.2.1 (solo afecta al uso en chat; las tareas programadas leen este repositorio): se le entrega el ZIP de `scripts/empaquetar_skill.sh` para que la guarde.

### Skill 1.6.0 — 2026-11-26: escala de relevancia común, con lo político, social y de Presidencia
- Agente: Claude Code (sesión de la guardia del lector por API, claude-opus-5-5)
- Solicitud: Emi, 26/11/2026, en chat, al preguntar qué determina la relevancia: «Si, igual temas de relevancia social, de política, cosas de presidencia, todo lo IMPORTANTE debe estar».
- Hallazgo: no había criterio escrito. La API solo recibía «relevancia para un despacho que sigue Fiscal, Compliance y PLD, Administrativo y Amparo» y los lectores de la suscripción «relevancia fiscal/PLD/administrativa/amparo»; el nivel quedaba al juicio de cada modelo. El cierre solo revisaba lo bajo de autoridades fiscales, financieras y jurisdiccionales.
- Cambios: (1) `references/relevancia.md`: escala alta, media, baja y ninguna con ejemplos, que incluye leyes, decretos y acuerdos de Presidencia, programas sociales, reformas electorales, de seguridad, salud, educación y derechos humanos; en la duda, el nivel más alto; y la lista ampliada de autoridades cuyo «bajo» revisa el cierre (Presidencia, secretarías, IMSS, INFONAVIT, CONAMER, Congreso, tribunales, INE y órganos autónomos, además de las fiscales y financieras). (2) `lector_api.py` carga esa escala tal cual en la instrucción del lector (`escala_relevancia()`), agrega las materias `politica` y `social`, y la síntesis propone candidatas de cualquier materia. (3) Textos del lector nocturno y de los cierres: leen la escala, califican con ella y revisan la lista ampliada; el cierre incluye en la tabla lo político, social y de Presidencia que la escala califica alto. (4) SKILL.md 1.6.0, `references/redaccion.md`, `references/api.md`, `docs/SPECIFICATION.md` y README.
- Archivos: `references/relevancia.md`, `scripts/api/lector_api.py`, `prompts/tareas/lector-nocturno.md`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `SKILL.md`, `README.md`, `references/redaccion.md`, `references/api.md`, `docs/SPECIFICATION.md`, `tests/test_sincronia.py`, este registro.
- Verificación: `python3 -m pytest -q` 122 aprobadas; la prueba nueva comprueba que la escala es la misma en la instrucción de la API y en las tareas. Texto de las tareas «lector nocturno (con relevo)», «cierre martes (con relevo)» y «cierre jueves (con relevo)» actualizado igual, con autorización de Emi en la misma conversación.
- Pendiente: primera entrega con la escala, cierre del martes 1/12/2026 (lector por API y nocturno del lunes 30/11).
### Seguridad — 2026-11-25: acciones de GitHub fijadas a su versión exacta
- Agente: claude.ai (sesión en la nube desde Claude in Chrome, claude-opus-5-5)
- Solicitud: Emi, 25/11/2026, en chat: «revisa todo lo demás» de la auditoría del Guardián de la Matriz (`lianfixx/MATRIZ`, `docs/GUARDIAN.md`).
- Cambios: `tests.yml` usaba `actions/checkout@v4` y `actions/setup-python@v5` (etiquetas que pueden moverse); ahora usa los mismos SHA fijos que el resto de los workflows (v4.2.2 y v5.6.0). Mismo comportamiento.
- Archivos: `.github/workflows/tests.yml`, este registro.
- Verificación: YAML válido; los SHA son los de `registro-ia.yml`.
- Pendiente: ninguno.

### Skill 1.5.1 — 2026-11-24: respuestas de Emi sobre la versión final
- Agente: claude.ai (sesión en la nube, claude-opus-5-5)
- Solicitud: Emi, 24/11/2026, 12:10, en chat, a las tres dudas de la 1.5.0: «1.- Cosa de esta semana 2.- Que lo sigas haciendo tú, de manera muy natural, humana y clara por favor 3.- Que siempre lleve frase, solo fue cosa de este reporte».
- Cambios: (1) Se retira el criterio de selección provisional y el tope de filas: la tabla vuelve a ordenarse por importancia para el despacho (fiscal, prevención de lavado, administrativo, amparo) con las filas que la semana amerite; `estilo.js` solo avisa desde trece filas. (2) El correo al Licenciado lleva la opinión de Emi ya escrita por el cierre, natural y en primera persona, en lugar del espacio «Comentario personal: [Espacio para mi opinión antes del envío]»; `estilo.js` da error si aparece ese espacio y avisa si no se ve una opinión en primera persona; el comentario sugerido la desarrolla para Emi. (3) «Por qué importa» vuelve a ser obligatorio (8 a 45 palabras). Lo demás de la 1.5.0 sigue igual (tabla única, sin párrafos de resumen, correo BLUF).
- Archivos: `references/redaccion.md`, `scripts/paquete/estilo.js`, `scripts/paquete/content.ejemplo.js`, `tests/fixtures/entrega_ficticia/content.js`, `tests/test_sincronia.py`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `SKILL.md`, `references/sjf-y-distribucion.md`, `docs/sjf/METODO.md`, `templates/email.md`, `templates/sjf-email.md`, este registro.
- Verificación: `python3 -m pytest -q` 121 aprobadas; contenido ficticio sin errores ni avisos en `estilo.js`. Texto de las cuatro tareas de cierre (dos activas y dos de reemplazo en pausa) actualizado igual.
- Pendiente: primera entrega con estas reglas, jueves 26/11/2026.

### Skill 1.5.0 — 2026-11-24: una sola tabla y correo BLUF, con la versión final de Emi
- Agente: claude.ai (sesión en la nube, claude-opus-5-5)
- Solicitud: Emi, 24/11/2026, 11:49, en chat, con su versión final del reporte: «De las tablas júntalas y el correo hazlo más natural, humano, fluido, claro, completo, entendible BLUF… Los cambios bien documentados y perfectos».
- Qué cambió Emi (comparación del DOCX enviado con el suyo): quitó los párrafos de «Lo relevante»; dejó 5 de 14 filas; partió «Qué ocurrió» en dos párrafos; en «Por qué importa» dejó solo para qué sirve y borró consejos y datos laterales. El detalle con la entrega real está en el repositorio privado (`ejemplos/2026-11-24/`); aquí solo van ejemplos ficticios.
- Cambios: (1) `build.js` y `email.js` arman una sola tabla bajo «Lo relevante» (DOF y después Semanario, columna «Vigencia / obligatoriedad»), sin párrafos de resumen, con «Qué ocurrió» y «Por qué importa» en hasta dos párrafos y emisor y «Por qué importa» opcionales. (2) `estilo.js`: error si hay párrafos de resumen o más de nueve filas, aviso desde siete; «qué ocurrió» de 30 a 90 palabras en dos párrafos como máximo; aviso por «conviene» en «Por qué importa»; correo de 120 a 230 palabras, lo principal en una frase, sin dos puntos y con la clave de cada jurisprudencia de la tabla. (3) `references/redaccion.md`: lo que cambió Emi, la tabla única con sus medidas, un criterio de selección provisional (pendiente de que Emi lo confirme) y la estructura del correo BLUF con un ejemplo ficticio. (4) SKILL.md 1.5.0, README, `references/box.md`, `references/sjf-y-distribucion.md`, `docs/sjf/METODO.md`, plantillas y los textos de los cierres del martes y del jueves con la misma regla. (5) Prueba con contenido ficticio de la misma forma (`tests/fixtures/entrega_ficticia/`): pasa el estilo sin errores y sale en un DOCX y un correo con una sola tabla.
- Sincronía con el lector por API: el núcleo de redacción no cambió, así que su instrucción tampoco. El preliminar de la API sigue proponiendo candidatas con criterio amplio; la selección de filas es del cierre.
- Fuera de uso: `src/dof_monitor/sjf_artifacts.py` y `docs/sjf/OPERACION.md` son la vía anterior en Python, que ninguna tarea usa; conservan su medida de 80–130 palabras.
- Archivos: `scripts/paquete/build.js`, `scripts/paquete/email.js`, `scripts/paquete/estilo.js`, `scripts/paquete/content.ejemplo.js`, `scripts/paquete/README.md`, `references/redaccion.md`, `references/box.md`, `references/sjf-y-distribucion.md`, `docs/sjf/METODO.md`, `templates/report.md`, `templates/sjf-email.md`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `SKILL.md`, `README.md`, `tests/test_sincronia.py`, `tests/fixtures/entrega_ficticia/content.js`, este registro.
- Verificación: `python3 -m pytest -q` 120 aprobadas; DOCX armado con `build.js` y revisado en PDF (una tabla, párrafos separados).
- Pendiente: que Emi confirme el criterio de selección; primera entrega con la regla nueva, jueves 26/11/2026.

### 2026-11-24 · causa real del relevo NINGUNO: el acceso viene de los repositorios de cada tarea
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 24/11/2026, 11:22, en chat: «Audita y arregla de fondo ese error».
- Corrección de la entrada del 23/11 («las tareas cargan add_repo»): era una hipótesis y resultó falsa. La guardia del 24/11 comprobó que en las ejecuciones programadas add_repo no existe ni buscándola; aun así leyó y escribió en `lianfixx/dof-trabajo`, porque se creó desde una sesión que lo tenía adjunto. El lector nocturno y los cierres se crearon el 9/11 desde una sesión que solo tenía el repositorio público.
- Cambios: los textos del lector nocturno, los cierres, la lanzadora y la guardia ya no piden add_repo: clonan el repositorio privado directamente y, si no pueden, lo dicen con una frase fija. `references/api.md` explica la regla. Las tres tareas afectadas se vuelven a crear desde una sesión con ambos repositorios (estado en la respuesta a Emi y en `lianfixx/dof-trabajo`).
- Archivos: `prompts/tareas/lector-nocturno.md`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `prompts/api/lanzador-api.md`, `references/guardia.md`, `references/api.md`, `tests/test_sincronia.py`, este registro.
- Verificación: `python3 -m pytest -q`; evidencia real: commit f784df8 de la guardia en `dof-trabajo` (24/11, 11:31).
- Pendiente: primera noche con relevo real, miércoles 25/11.
### 2026-11-24 · la síntesis del lector por API ya no afirma ausencias que solo valen para un grupo
- Agente: Claude Code (ejecución programada)
- Solicitud: guardia del lector por API, autorización de Emi del 23/11/2026 para reparar scripts/api/.
- Hallazgo: en la corrida real 45312710700 (entrega 2026-11-24) la síntesis se redactó por grupos de unos 45 000 caracteres y cada grupo vio solo una parte de las notas. En varios grupos el redactor escribió afirmaciones de ausencia ciertas para su grupo y falsas para la entrega, y `unir_sintesis` las pegó tal cual. Los ejemplos están en `sombra/2026-11-24.md` del repositorio privado (material de trabajo, no se copia aquí). Es un dato falso en material que usa la sesión de cierre.
- Cambios: dos capas, sin cambiar el método. (1) `S_SINTESIS` avisa al redactor que recibe solo una parte de las notas, le prohíbe afirmar lo que falta o no hay y le pide dejar vacía la sección sin nada. (2) `unir_sintesis` pasa cada parte por `sin_ausencias`, que quita los párrafos y viñetas que empiezan con una afirmación de ausencia de alcance global («Ninguna nota…», «las notas no incluyen/reportan/traen…», «no hay/sin indicadores, avisos, candidatas…», y el rótulo «Indicadores periódicos:» seguido de una negación); si después de esa frase el mismo renglón trae una entrada, solo se va la frase. Es conservador: lo que una ficha dice de su nota («no consta», «la nota no indica…», «ningún transitorio fija plazo») se conserva. Una sección que queda vacía no imprime su encabezado. Como cambia el texto de `S_SINTESIS`, la siguiente corrida redacta la síntesis de nuevo en lugar de reutilizar la anterior.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
- Verificación: prueba nueva `test_sintesis_descarta_las_afirmaciones_de_ausencia_de_cada_grupo` (texto ficticio), que falla con el código anterior (1 falla, 117 aprobadas) y pasa con el cambio; `python3 -m pytest -q` 118 aprobadas, incluida `tests/test_sincronia.py`, sin tocar `prompts/tareas/`, `scripts/box/`, `SKILL.md`, `references/redaccion.md` ni plantillas.
- Pendiente: el preliminar ya publicado de la entrega 2026-11-24 conserva esas frases; la sesión de cierre no debe apoyarse en ellas. La comprobación real es la síntesis de la próxima corrida del lector.

### 2026-11-23 · las tareas cargan add_repo antes de usarlo
- Agente: claude.ai (sesión en la nube, claude-opus-5-5)
- Solicitud: Emi, 23/11/2026, 22:14, en chat, con el resumen del lector nocturno: «¿Todo va bien?».
- Hallazgo: la primera noche con relevo terminó en NINGUNO aunque el lector por API tenía la entrega 2026-11-24 íntegra (9 documentos, 1,128 páginas). La sesión del lector nocturno dijo no tener `add_repo`: es una herramienta diferida que hay que cargar con ToolSearch, y el texto de la tarea no lo decía. Otras tareas programadas de la misma cuenta sí la cargan y suben cambios (selector de modelos, 22/11). La suscripción leyó todo, como prevé el relevo, así que la entrega no corre riesgo; solo se gastó dos veces la lectura.
- Cambios: el lector nocturno, los dos cierres, la tarea lanzadora y la guardia cargan `add_repo` con ToolSearch antes de usarlo y no concluyen que falta sin buscarlo. Prueba nueva en `tests/test_sincronia.py`. Texto de las cinco tareas programadas actualizado igual.
- Archivos: `prompts/tareas/lector-nocturno.md`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `prompts/api/lanzador-api.md`, `references/guardia.md`, `tests/test_sincronia.py`, este registro.
- Verificación: `python3 -m pytest -q`. La prueba real es la tarea lanzadora del miércoles 25/11 a las 19:17 (revisión propia a las 19:27).
- Pendiente: si aun cargándola la herramienta no existe en esas sesiones, el plan B es que el box lea `dof-trabajo` con un token de solo lectura, que tendría que crear Emi.

### 2026-11-23 · actas históricas del Semanario incorporadas; PR 7 y 8 cerrados
- Agente: claude.ai (sesión en la nube, claude-opus-5-5)
- Solicitud: Emi, 23/11/2026, 21:55, en chat: cerrar los dos pull requests viejos del Semanario si es lo correcto.
- Cambios: los PR 7 (30/10, Codex/ChatGPT) y 8 (6/11, Codex) solo agregaban un acta de auditoría de fuentes cada uno y su entrada de registro; nunca se fusionaron y su registro ya no encaja en el actual. Para no perder esa evidencia, las dos actas pasan a `docs/sjf/` sin cambios en su texto y el README las enlaza. Son históricas: describen el bloqueo del portal en esas fechas y el método de entonces (skill 1.1.x); el vigente es `docs/sjf/METODO.md` con el box. Después se cierran los dos PR remitiendo a este cambio.
- Archivos: `docs/sjf/AUDITORIA_FUENTES_2026-10-30.md`, `docs/sjf/AUDITORIA_FUENTES_2026-11-06.md`, `README.md`, este registro.
- Verificación: el texto de cada acta es idéntico al de la cabeza de su PR; `python3 -m pytest -q`.
- Pendiente: ninguno.

### Skill 1.4.1 — 2026-11-23: causa real del reloj de GitHub y tarea lanzadora
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, 21:11, en chat: «Busca y deja todo de manera perfecta sí o sí, soluciona, tienes expreso mi sí de todo».
- Corrección de las dos entradas de abajo: la causa de que GitHub no disparara no es quién firmó el commit. Prueba: en `lianfixx/MATRIZ` la programación también la subió una sesión de Claude y sus corridas programadas salen a nombre de `lianfixx`; pero de una programación de cada 15 minutos GitHub disparó 39 corridas en 12 días (de unas 1,100), con huecos de 5 a 9 horas. GitHub documenta que las corridas programadas pueden retrasarse o descartarse. Que Emi editara el `cron` no habría cambiado nada.
- Cambios: (1) creada la tarea programada de Claude «DOF · lanzar el lector por API» (lunes y miércoles 19:17 y 20:17, Haiku 5.5, sin avisos): lanza el workflow si no hay una corrida válida en los últimos 90 minutos, con un comando que decide solo; su texto es `prompts/api/lanzador-api.md`. (2) En `lianfixx/dof-trabajo`, el workflow tiene un trabajo previo «reloj» que termina sin leer ni gastar la corrida programada que GitHub dispare fuera de lunes o miércoles (antes habría abierto un aviso falso). (3) ADR 0008. (4) SKILL.md 1.4.1, `references/api.md`, `references/box.md` y `references/guardia.md` dicen quién lanza y por qué; la guardia compara también el texto de la tarea lanzadora y avisa si no corrió.
- Archivos: `SKILL.md`, `README.md`, `prompts/api/lanzador-api.md`, `references/api.md`, `references/box.md`, `references/guardia.md`, `docs/adr/0008-quien-lanza-el-lector-por-api.md`, `tests/test_sincronia.py`, este registro.
- Verificación: `python3 -m pytest -q`; el comando de decisión de la tarea probado contra las corridas reales (da 1 con una corrida válida en la ventana); corrida de comprobación en seco del workflow con el trabajo «reloj».
- Pendiente: primera corrida real de la tarea lanzadora, el miércoles 25/11/2026 a las 19:17.

### 2026-11-23 · corrección: la tarea lanzadora no existe todavía
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, 20:53, en chat: «Audita de fondo y arregla por favor».
- Cambios: la entrada anterior daba por creada la tarea «DOF · lanzar el lector por API». No lo está: al crearla, el control de permisos de la sesión lo negó. `references/api.md`, `references/box.md` y `references/guardia.md` ahora dicen lo que es cierto: el texto está listo en `prompts/api/lanzador-api.md`, la tarea queda pendiente de que Emi la pida, y mientras tanto el lector nocturno lanza el workflow cuando falta. También quedó igualado en el box `sjf_fuentes.mjs` con el del repositorio (difería desde el cambio del proxy configurable; mismos valores por defecto), para que ninguna tarea tenga que reescribirlo a mano.
- Archivos: `references/api.md`, `references/box.md`, `references/guardia.md`, este registro.
- Verificación: `python3 -m pytest -q` 116 aprobadas; los diez scripts de `/workspace/dof/bin` del box tienen el mismo SHA-256 que `scripts/box/`.
- Pendiente: decisión de Emi sobre la lanzadora o la edición del `cron` desde su cuenta.

### 2026-11-23 · auditoría del relevo y de la redacción: cinco correcciones
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, 20:53, en chat: «Audita de fondo y arregla por favor».
- Hallazgos y correcciones: (1) GitHub no disparó ninguna corrida programada el 23/11/2026 en `dof-trabajo`, `Cerebro-Castorena-` ni `INDEP` (cero corridas de tipo `schedule` en los tres; en `MATRIZ`, cuya programación no subió una sesión de Claude, sí corren); causa probable, que GitHub asocia la programación con quien firmó el commit. Corrección que no depende de GitHub: tarea de Claude «DOF · lanzar el lector por API» (lunes y miércoles 19:17, Haiku 5.5; `prompts/api/lanzador-api.md`); el lector nocturno ya la lanzaba si faltaba. (2) La lista del box pasa a la sesión copiada por un modelo: un carácter mal copiado en un SHA-256 habría mandado ese documento a la suscripción sin motivo. Ahora la lista lleva una `huella` y `relevo.py` responde `LISTA_MAL_COPIADA` (código 5) si no coincide. (3) «sin `anulado`» en el texto de los cierres era ambiguo, porque el lector nocturno escribe `anulado: false`; `references/api.md` lo define (solo `true` anula). (4) `templates/operator-study.md`, `templates/report.md` y `docs/sjf/METODO.md` contradecían la redacción nueva; ya remiten a `references/redaccion.md`. (5) `estilo.js` daba un error ilegible si faltaba `content.js`.
- Archivos: `scripts/api/relevo.py`, `scripts/box/relevo_lista.py`, `scripts/paquete/estilo.js`, `tests/test_relevo.py`, `tests/test_sincronia.py`, `prompts/api/lanzador-api.md`, `references/api.md`, `references/box.md`, `references/guardia.md`, `templates/operator-study.md`, `templates/report.md`, `docs/sjf/METODO.md`, este registro.
- Verificación: `python3 -m pytest -q` 116 aprobadas (2 nuevas); `relevo_lista.py` actualizado en el box con el mismo SHA-256 del repositorio; comprobación con los datos reales de la entrega 2026-11-24.
- Pendiente: que Emi confirme la causa de la programación (editar una línea `cron` desde su cuenta) y decida si la lanzadora se queda.

### Skill 1.4.0 — 2026-11-23: redacción del reporte y de la guía, relevo en operación y regla de sincronía
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, 20:20, en chat: «la redacción del reporte debe ser muy natural, humana, fluida y completa […] debe parecer escrito realmente por mí […] que no dé hueva leer, súper fácil de entender, técnico también, argumentado, fundado»; «la guía debe ser muy concisa, completa y de los puntos relevantes, debo entenderlo desde cero, teórico, conceptual, fundado, argumentado, no repetitivo»; «cualquier mejora o cambio debe estar tanto en la API como en la suscripción».
- Diagnóstico (entregas del 10 al 19 de noviembre leídas en el box): celdas de veinte renglones con varias reglas encadenadas con punto y coma; cada cifra entre comillas angulares (la auditoría literal metida en la prosa); títulos de fila que eran inventarios; guía que abría con el control de páginas y cuyos temas eran etiquetas con fragmentos que daban por sabido el concepto.
- Cambios: `references/redaccion.md` nueva y obligatoria (núcleo de nueve reglas; reporte con una fila por asunto y medidas por columna; guía que enseña desde cero con siete apartados fijos; correo y comentario con la voz de Emi; antes y después con una fila real; revisión antes de armar). `scripts/paquete/estilo.js` revisa la forma de `content.js` y `guia.js` (medidas, comillas, dos puntos, punto y coma, muletillas, apartados) y no deja armar con errores. El redactor del lector por API carga el mismo núcleo desde ese archivo. Textos de los cierres con la redacción nueva y el revisor. `tests/test_sincronia.py` vigila que la vía de API y la de suscripción no se separen (núcleo, relevo, scripts del box, apartados). SKILL.md 1.4.0: «Lector por API (en relevo)» y regla de sincronía. `docs/QUALITY_GATE.md`, `references/box.md` y `scripts/paquete/` al día. `references/guardia.md` nueva: procedimiento de la tarea de guardia (corridas, reparación, evaluación en real en lugar de la sombra y comparación del texto de las tareas programadas con `prompts/tareas/`); el texto de esa tarea ahora solo remite al archivo.
- Archivos: `references/redaccion.md`, `scripts/paquete/estilo.js`, `scripts/paquete/README.md`, `scripts/paquete/content.ejemplo.js`, `scripts/api/lector_api.py`, `tests/test_sincronia.py`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `SKILL.md`, `README.md`, `docs/QUALITY_GATE.md`, `references/box.md`, este registro.
- Verificación: `python3 -m pytest -q` 114 aprobadas (6 nuevas); `node scripts/paquete/estilo.js` sobre una fila buena (0 errores) y una mala (6 errores).
- Pendiente: actualizar el texto de las tareas de cierre en Claude; primer paquete con la redacción nueva (martes 24); que Emi lo lea y marque lo que aún no suene a él.

### 2026-11-23 · relevo entre el lector por API y la suscripción (fin de la sombra)
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, 20:20, en chat: «implementa desde esta corrida que viene o la próxima, que si la API no lo hace de manera perfecta, ya entre mi suscripción de Claude (para no hacer lo mismo dos veces), ya ejecutemos todo a la realidad y evaluemos»; «cualquier mejora o cambio debe estar tanto en la API como en la suscripción, ambas deben estar sincronizadas».
- Cambios: `scripts/api/relevo.py` (veredicto determinista TOTAL, PARCIAL o NINGUNO, documento por documento: mismo SHA-256, mismas páginas e íntegro) y `scripts/box/relevo_lista.py` (lista compacta del inventario del box; `arranque.sh` ya lo exige). `lector_api.py` anota en `ESTADO_API.json`, por documento, tipo, páginas, bloques e `integro`. Textos de las tareas: «lector nocturno» con el paso B2 (comprobar, lanzar el lector por API si GitHub no lo corrió, esperar hasta 50 minutos, muestra de control, `RELEVO_API.json` en el box, leer solo lo que quede por suscripción); cierres de martes y jueves con el paso B (notas de la API desde el repositorio privado) y la evaluación en la doble lectura (`lectura_api.diferencias` en la bitácora). `references/api.md` (sección «Relevo con la suscripción» y regla de sincronía), `references/box.md` y ADR 0007. Hallazgo de auditoría: el 23/11/2026 GitHub no disparó la corrida programada de las 19:17; por eso el lector nocturno lanza el workflow cuando falta.
- Archivos: `scripts/api/relevo.py`, `scripts/api/lector_api.py`, `scripts/box/relevo_lista.py`, `scripts/box/arranque.sh`, `tests/test_relevo.py`, `prompts/tareas/lector-nocturno.md`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `references/api.md`, `references/box.md`, `docs/adr/0007-relevo-api-suscripcion.md`, este registro.
- Verificación: `python3 -m pytest -q` 108 aprobadas (9 nuevas).
- Pendiente: actualizar el texto de las tres tareas programadas en Claude con estos archivos; primera noche con relevo y primer cierre con notas de la API.

### Skill 1.3.2 — 2026-11-23: horario 19:17 con reintento, aviso por issue, guardia y comprobación real de las tablas
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: «revisa que esté bien sincronizado, ajustado y programado por si un día falla, entres para arreglar de fondo con Fable alto o medio o con Opus alto dependiendo que esté disponible y si no se puede continúe en mi suscripción»; hacer la comparación de la sombra en automático.
- Cambios: SKILL.md 1.3.2 (sección «Lector por API (en sombra)») y `references/api.md` con el horario nuevo del workflow privado (19:17 y reintento 20:37, en vez de 20:00 en punto), el issue de aviso que se cierra solo y la tarea programada «DOF · guardia del lector por API» (martes y jueves 11:23, Opus 5.5; repara con subagente Fable u Opus; compara la sombra). Comprobación real de las tablas numéricas (corrida 45286205364 del repositorio privado, `releer_tablas=2`): dos bloques de tabla leídos por lote con Haiku 5.5, `INTEGRO`, 0.0056 USD en total, ninguna relectura, síntesis reutilizada.
- Archivos: `SKILL.md`, `README.md`, `references/api.md`, este registro.
- Verificación: `python3 -m pytest -q` 99 aprobadas; corrida citada.
- Pendiente: cuatro comparaciones en sombra; guardar la skill 1.3.2 en Claude (tarjeta enviada a Emi).

### 2026-11-23 · lector por API: `--releer-tablas N` para comprobar el modelo barato sin tocar notas a mano
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: auditar de fondo y dejar todo verificado.
- Cambios: `lector_api.py` acepta `--releer-tablas N`: vuelve a leer N bloques de tabla numérica aunque ya tengan nota. Permite comprobar en real el camino del modelo barato (por lote y con salida estructurada) sin editar a mano `fuentes/` del repositorio privado, que solo escribe el workflow.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, este registro.
- Verificación: `python3 -m pytest -q` 99 aprobadas (1 nueva).
- Pendiente: corrida de comprobación con dos bloques en el repositorio privado.

### 2026-11-23 · lector por API: las tablas de pura cifra las lee el modelo barato
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: «si de manera segura y sólida observas que no afecta en lo absoluto la mejora que propones, implementa».
- Cambios: `lector_api.py` manda a `--modelo-tablas` (Haiku 5.5) los bloques que el código reconoce como tabla numérica: todas sus páginas con al menos 90 % de dígitos, sin palabras normativas y sin títulos del índice oficial. Auditoría previa con las 1 128 páginas reales de la entrega 2026-11-24: la regla marca los 24 bloques de precios promedio del INPC (0.99 en todas sus páginas) y ninguno más (el siguiente más alto, 0.53; y trae palabras normativas). Doble seguro: una nota con más de dos trozos, con relevancia alta o media, o una falla del modelo barato, hacen que el bloque lo relea el modelo lector. Estimado de lectura de esa entrega, por lote: de 4.34 a 2.99 USD. `ESTADO_API.json` anota `bloques_tabla_numerica` y `tablas_releidas_con_el_lector`.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, `docs/adr/0006-lector-por-api.md`, este registro.
- Verificación: `python3 -m pytest -q` 98 aprobadas (4 nuevas; 5 mutaciones de la regla detectadas).
- Pendiente: comprobación real con dos bloques de tabla en el repositorio privado.

### 2026-11-23 · lector por API: corrida real completa, en sombra desde hoy
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: que la API funcione para el DOF, medir y cuidar los costos.
- Cambios: solo este registro y la medición en `references/api.md`. Corrida 45279097570 del repositorio privado (entrega 2026-11-24): `INTEGRO`, 78 de 78 bloques íntegros y ya leídos (0 USD de lectura), síntesis completa en 5 grupos (18 candidatas, 37 avisos secundarios, 31 enlaces del índice oficial), 0.96 USD. Gasto total del día en el espacio `castorena-dof`: 12.10 USD (9.07 de la primera corrida con llamadas directas, 2.07 y 0.96 de las dos siguientes). Estimado de una entrega de lunes como esta, ya por lote: 4.3 USD de lectura más cerca de 1 USD de síntesis. Se eliminó en Claude Console la llave `dof-github-actions`; el secreto de este repositorio público quedó con una llave muerta y lo borra Emi (GitHub pide su passkey).
- Archivos: `references/api.md`, este registro.
- Verificación: `ESTADO_API.json`, `bitacora/2026-11.md` y `notas/PRELIMINAR_API.md` del repositorio privado.
- Pendiente: cuatro entregas en sombra (24 y 26 de noviembre, 1 y 3 de diciembre) comparadas con la lectura de la suscripción; después, decisión de Emi sobre el relevo. La tarea «lector nocturno» no cambió.

### 2026-11-23 · lector por API: síntesis por grupos y nota mínima para edictos (tras la corrida real de la versión 2)
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: auditar de fondo cada paso y arreglar; cuidar los costos.
- Cambios: la corrida real de la versión 2 (45276910098 del repositorio privado, entrega 2026-11-24) quedó `INTEGRO`: 78 bloques íntegros (69 reutilizados sin costo, 4 por lote, 5 directos tras 3 divisiones), lote terminado en 142 s, 0 títulos del índice sin nota, 2.07 USD. Dejó dos ajustes: (1) la síntesis se cortó por longitud con 138 000 caracteres de notas; ahora el redactor recibe una unidad por publicación, en grupos de 45 000 caracteres, el programa une los resultados en «Candidatas» y «Avisos secundarios» y un grupo cortado se rehace en mitades; (2) las páginas de edictos y convocatorias producían respuestas de hasta 14 000 tokens por seis páginas y cortes; ahora llevan nota mínima cuando su relevancia es baja o ninguna.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, este registro.
- Verificación: `python3 -m pytest -q` 94 aprobadas (3 nuevas). Repetición sobre las notas reales, sin llamar a la API: 5 grupos para el redactor, 78 bloques reutilizados.
- Pendiente: corrida real para confirmar la síntesis completa; cuatro entregas en sombra.

### Skill 1.3.1 — 2026-11-23: lector por API, versión 2 (lo que enseñó la primera corrida real)
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: «cada paso que hagas audita de fondo y arregla sí o sí»; cuidar los costos; que la API funcione perfecto para el DOF.
- Cambios: la primera corrida real (periodo del 20 al 23 de noviembre: 9 documentos, 1 128 páginas, 75 bloques) leyó 71 bloques, costó 9.07 USD y se cayó antes de escribir `ESTADO_API.json` por una nota sin lectura; terminó en rojo, como debe, y la suscripción trabajó normal. `lector_api.py` versión 2: (1) ningún bloque tumba la corrida y el estado se escribe siempre; (2) una respuesta cortada parte el bloque en mitades en vez de repetirse igual, y todo lo cobrado cuenta en el tope; (3) la «última línea» se busca entre las líneas finales (número de página, OCR) y las notas anteriores se revalidan sin nueva llamada; (4) lectura por lote a mitad de precio con plazo de 35 minutos, cancelación y relevo por llamadas directas, sin repetir cuando no se sabe si el lote cobró; (5) el inventario y «por verificar» los arma el código, la síntesis solo redacta candidatas y secundarios y se reutiliza si las notas no cambiaron; (6) los trozos de continuación sin título heredan el código de la publicación abierta; (7) comprobación de que las notas cubren todas las páginas y de bloques con texto sin publicaciones; (8) cada nota guarda su uso y su costo.
- Archivos: `scripts/api/lector_api.py`, `tests/test_lector_api.py`, `references/api.md`, `docs/adr/0006-lector-por-api.md`, `SKILL.md`, `README.md`, este registro.
- Verificación: `python3 -m pytest -q` 91 aprobadas (19 nuevas; siete mutaciones del código detectadas por las pruebas). Repetición sobre los datos reales de la corrida, sin llamar a la API: 69 de 75 bloques íntegros (65 más 4 revalidados), 0 títulos del índice sin nota, 29 códigos heredados, estimado en lote 4.33 USD.
- Pendiente: corrida real de la versión 2; cuatro entregas en sombra; guardar la skill 1.3.1 en Claude.

### Skill 1.3.0 — 2026-11-23: lector previo por la API de Claude (en sombra)
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: «tratemos de utilizar la API para el DOF y que funcione todo perfecto»; que corra antes y que, si un día falla, su suscripción lo haga de manera normal. Autorizó workflows, fusión y el repositorio privado `lianfixx/dof-trabajo`, que él mismo creó.
- Cambios: `scripts/api/lector_api.py` (lector por bloques con comprobación de última línea, citas literales, códigos del índice y cruce con el índice oficial; tope de gasto; reanudable) y `scripts/api/fuentes_api.sh` (mismo periodo del box, sin Semanario). `references/api.md` y ADR 0006. SKILL.md 1.3.0 con la sección «Lector por API (en prueba)». Resultado de la prueba del Semanario desde GitHub: el portal dejó colgada la conexión los 15 minutos del tope y la Corte no ofrece vía oficial para programas; el Semanario sigue en el box. Las tareas programadas, sus textos y el box no cambian.
- Archivos: `scripts/api/lector_api.py`, `scripts/api/fuentes_api.sh`, `tests/test_lector_api.py`, `references/api.md`, `docs/adr/0006-lector-por-api.md`, `SKILL.md`, este registro.
- Verificación: `python3 -m pytest -q` 72 aprobadas (12 nuevas, sin llamadas reales). Primera corrida real, en el repositorio privado.
- Pendiente: cuatro entregas en sombra y decisión de Emi sobre el relevo; guardar la skill 1.3.0 en Claude.

### 2026-11-23 · sjf_fuentes.mjs: el proxy del box pasa a ser configurable
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: llevar el lector nocturno a la API; prueba de factibilidad.
- Cambios: `sjf_fuentes.mjs` tenía fijo el proxy local del box (`127.0.0.1:3128`), que no existe en un servidor de GitHub. Ahora lo toma de `SJF_PROXY` (vacío = salida directa) y Chrome de `SJF_CHROME`; sin esas variables se comporta exactamente igual que antes en el box. La prueba de fuentes corre el Semanario con `SJF_PROXY` vacío y muestra el final del registro.
- Archivos: `scripts/box/sjf_fuentes.mjs`, `.github/workflows/prueba-fuentes.yml`, este registro.
- Verificación: `python3 -m pytest -q` aprobadas; corrida de la prueba después de fusionar.
- Pendiente: el box toma la copia nueva del script en su siguiente arranque (el del repositorio manda).

### 2026-11-23 · prueba de fuentes desde GitHub: el DOF coincide byte por byte; se agrega el Semanario
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: llevar el lector nocturno a la API; prueba de factibilidad.
- Cambios: resultado de la primera corrida: un servidor de GitHub bajó en 50 s el periodo del 3 de noviembre (ediciones 297 a 300, 544 páginas, 4 anexos aparte, 0 errores) y los SHA-256 de los cuatro PDF y de los cuatro anexos son idénticos a los del inventario del box (`fuentes/2026-11-03`). Se agrega al mismo workflow la prueba del Semanario con `sjf_fuentes.mjs` y Chrome.
- Archivos: `.github/workflows/prueba-fuentes.yml`, este registro.
- Verificación: aprobado para el DOF (corrida 23/11/2026); Semanario, en la corrida siguiente.
- Pendiente: repositorio privado para las notas del lector por API (lo crea Emi).

### 2026-11-23 · prueba de fuentes desde un servidor de GitHub
- Agente: claude.ai (sesión en la nube, claude-fable-5-2)
- Solicitud: Emi, 23/11/2026, en chat: llevar el lector nocturno a la API con créditos de Claude; autorizó crear workflows. Primer paso: prueba de factibilidad.
- Cambios: workflow manual `prueba-fuentes.yml`: corre `scripts/box/dof_fuentes.py` y `paginas.py` en un servidor de GitHub sobre las fechas que se le den y deja en el registro solo edición, número, páginas y SHA-256, para cotejar con el manifiesto del box. No guarda nada, no usa llaves, no lee ni redacta. No cambia la skill, las tareas programadas ni el box.
- Archivos: `.github/workflows/prueba-fuentes.yml`, este registro.
- Verificación: corrida manual después de fusionar; resultado en la entrada que siga.
- Pendiente: según el resultado, decidir si las fuentes del lector por API salen de GitHub.

### 2026-11-09 · 301/2026 y 302/2026 también al paquete del martes 10/11
- Agente: Claude Code (sesión en la nube, claude-opus-5-5), a petición de Muse con instrucción de Emi (11:16): tampoco consta la entrega de la matutina 301/2026 y la vespertina 302/2026 del miércoles 4/11; darlas por no entregadas e incluirlas con la 303/2026; una sola nota en el correo al Licenciado para las tres; no enviar nada.
- Cambios: `no_entregadas.json` del box con 301, 302 y 303 y una nota común; `dof_fuentes.py` toma siempre la nota y la decisión vigentes del registro, también para ediciones ya inventariadas; los cierres incluyen cada `nota_correo` distinta una sola vez (tareas programadas actualizadas).
- Archivos: `scripts/box/dof_fuentes.py`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, este registro.
- Verificación: `python3 -m pytest -q` 60 aprobadas; entrega 2026-11-10 en el box: 301, 302 y 303 nuevas con `no_entregada_antes` (OCR 11/11, 2/2 y 46/46), 304–306 sin cambios, números 301–306 consecutivos, una sola nota, `compuerta_fuentes.listo` = true → aprobado.
- Pendiente: ninguno para este punto.

### 2026-11-09 · ediciones no entregadas (303/2026 al paquete del martes 10/11)
- Agente: Claude Code (sesión en la nube, claude-opus-5-5), a petición de Muse con instrucción de Emi (11:06): no consta la entrega del cierre del jueves 5/11 (ni en el box ni en Gmail); darlo por no entregado e incluir la matutina 303/2026 en el paquete del martes 10/11; no enviar nada.
- Cambios: registro `/workspace/dof/fuentes/no_entregadas.json` (fuera del repositorio) que `dof_fuentes.py` respeta: esas ediciones nunca se marcan `ya_reportada`, su fecha entra al periodo, se vuelven a procesar si una corrida anterior las había marcado, y dejan de incluirse en cuanto una entrega anterior del box las tiene como nuevas o llevan `reportada_en`. Las demás ediciones de una fecha añadida solo por ellas quedan `ya_reportada`. `manifiesto.py` las lista en `dof.no_entregadas_incluidas` y las acepta como referencia de continuidad. Los cierres de martes y jueves ponen su `nota_correo`, tal cual, en el correo al Licenciado y después anotan `reportada_en`; tareas programadas actualizadas. Documentado en `references/box.md`; 3 pruebas nuevas.
- Archivos: `scripts/box/dof_fuentes.py`, `scripts/box/manifiesto.py`, `prompts/tareas/cierre-martes.md`, `prompts/tareas/cierre-jueves.md`, `references/box.md`, `tests/test_box_scripts.py`, este registro.
- Verificación: `python3 -m pytest -q` 60 aprobadas; en el box, entrega 2026-11-10 relanzada: 303/2026 nueva con `no_entregada_antes`, 46/46 páginas con OCR; 304, 305 y 306 sin cambios; `compuerta_fuentes.listo` = true → aprobado.
- Pendiente: resuelto en la entrada siguiente (301 y 302 incluidas).

### Skill 1.2.1 — 2026-11-09: auditoría del sistema automático (box, tareas, vigía)
- Agente: Claude Code (sesión en la nube, modelo claude-opus-5-5), a petición de Muse (asistente de Emi) con instrucción de Emi: «audita, mejora y deja todo perfecto»; condición: no actualizar la imagen del box a v14 antes del SJF del viernes.
- Solicitud: auditar y corregir la skill 1.2.0 instalada, los scripts del box «main», las cuatro tareas programadas, la vigía de TinyFish y la prueba del DOF del 06/11/2026; documentar todo aquí.
- Auditado: skill instalada en claude.ai idéntica al commit 11a8cb1 (sin diferencias salvo .gitignore); scripts del box idénticos al repositorio (SHA-256); cuatro tareas programadas (horario, modelo, conectores, texto); vigía; prueba del 06/11; conector de Gmail (adjuntos).
- Hallazgos y correcciones:
  - Huecos entre cortes: las vespertinas y extraordinarias del martes y del jueves (posteriores al cierre de las 05:50/06:05) no entraban en ningún periodo. Ahora cada entrega empieza en el día del cierre anterior (`--corte`); lo ya cubierto se marca `ya_reportada` y solo prueba la continuidad de números (ADR 0005).
  - OCR incompleto: solo se reconocían páginas con menos de 80 caracteres. El 06/11/2026, 30 páginas de formatos del SAT tenían el formato completo en imagen bajo un poco de texto (p. 10: 9 renglones de texto, 45 en la imagen). Ahora `paginas_ocr` incluye las páginas con imagen de 300×100 px o más; OCR en dos procesos, reanudable, también para anexos del SJF.
  - Tope de 600 s por llamada al shell del box: nuevos `bin/lanzar.sh` (segundo plano con setsid, comprobado que sobrevive al reinicio) y `bin/estado.sh`.
  - Fallos que lo detenían todo o pasaban en silencio: `dof_fuentes.py` registra errores por edición sin abortar, guarda el inventario tras cada edición y reintenta con esperas cuando `nota_to_pdf.php` no redirige (falla real del 05/11/2026 MAT, resuelta al reintentar); `sjf_fuentes.mjs` registra errores de detalle y anexos, trata el 404 de la lista de anexos como «sin anexos», recarga la página ante el muro anti-bots (ocurrió en la prueba) y marca su control EN_CURSO hasta terminar; `fuentes.sh` corre todos los pasos y deja `estado.json` (OK / CON_FALLOS); `manifiesto.py` publica `compuerta_fuentes` (listo / faltantes).
  - `sin_edicion` no se limpiaba al reintentar una fecha que ya tenía edición; el número de publicación podía confundirse con la fecha de la portada; los enlaces de anexos partidos en dos renglones no se detectaban; `arranque.sh` no comprobaba que estuvieran los scripts ni reintentaba apt tras reiniciarse el disco de sistema. Corregidos.
  - Tareas programadas: usaban `fuentes.sh` en primer plano (rebasa 600 s) y `fuentes.sh dof <fecha>` hacia la carpeta equivocada; no decían cómo adjuntar en Gmail. Texto nuevo en `prompts/tareas/` y aplicado a las cuatro tareas (mismo horario y modelo): lanzador, `compuerta_fuentes`, páginas de `paginas_ocr`, ediciones `ya_reportada`, consulta de la vigía y adjuntos como referencia `sha256:<hash>:<ruta>`.
  - README desactualizado (decía skill 1.1.2 y «parche 1.2.0 no aplicado»; horas viejas): corregido. Nuevo `scripts/empaquetar_skill.sh` para el ZIP de claude.ai con un solo SKILL.md.
- Vigía: monitor TinyFish «DOF Castorena · vigía» (id 3adb2cba-2cba-4f1e-90ee-2a24c6060c2d), portada `https://dof.gob.mx/index.php`, lunes a jueves cada hora de 13:00 a 20:00, creado el 09/11/2026 con aprobación de Emi; sin webhook, por eso los cierres lo consultan con `get_monitor`.
- Archivos: `SKILL.md` (1.2.1), `README.md`, `references/box.md`, `docs/adr/0005-corte-anterior-y-fuentes-en-segundo-plano.md`, `scripts/box/` (arranque.sh, fuentes.sh, lanzar.sh, estado.sh, dof_fuentes.py, ocr.py, manifiesto.py, sjf_fuentes.mjs), `scripts/empaquetar_skill.sh`, `prompts/tareas/` (4), `tests/test_box_scripts.py`, `.gitignore`, este registro.
- Verificación: en el box, prueba del cierre del jueves 05/11 (corte 03/11 en el box: 300 ya reportada → 301, 302, 303, consecutivos; falla real de `nota_to_pdf` registrada y resuelta al relanzar) → aprobado; entrega real del martes 10/11 bajada hoy con el modo noche (303 ya reportada → 304, 305, 306; 119 + 2 + 2 páginas y 13 de anexos con OCR, 0 pendientes; SJF del 06/11: 28 tesis, 11 J y 17 aisladas, 16 ejecutorias, 14 votos, 1 acuerdo, 25 anexos, 0 errores; `compuerta_fuentes.listo` = true) → aprobado; scripts del box = repositorio (SHA-256) → aprobado; `python3 -m pytest -q` 57 aprobadas; `ia/check_skill.py` e `ia/test_guard.py`: ver resultado del commit.
- Estado del box: `/workspace/dof/fuentes/2026-11-10/` ya tiene fuentes y OCR del periodo del martes (el lector de esta noche solo bajará lo nuevo, como la vespertina del lunes); carpetas de prueba `prueba-2026-11-05-jueves` y `prueba-2026-11-06` (esta última con el formato anterior); respaldo de los scripts previos en `bin.respaldo-2026-11-09/`.
- Pendiente: (1) subir el ZIP 1.2.1 a claude.ai (`sh scripts/empaquetar_skill.sh`) para que la skill instalada coincida; las tareas programadas ya leen el repositorio; (2) actualizar la imagen del box a v14 después del SJF del viernes 13/11 y correr `bash bin/arranque.sh`; (3) confirmar con Emi si el cierre del jueves 05/11 se entregó: no está en el box ni en Gmail; el martes 10/11 toma su matutina (303/2026) como ya reportada; (4) primera semana en modo vigilado.

### 2026-11-09 · instalación de la skill 1.2.0 en claude.ai
- Agente: Muse (asistente de Emi). Registro preparado por Claude (chat) como «registro pendiente para el repositorio» y aplicado en este commit.
- Cambios: se instaló la skill dof-castorena 1.2.0 (commit 11a8cb1) en claude.ai en lugar de la 1.1.2. El primer ZIP fue rechazado («Zip must contain exactly one SKILL.md file. Currently there are 3.») porque los puentes de `.agents/` y `.claude/` cuentan como SKILL.md; se reempaquetó con solo el SKILL.md canónico. Se creó la vigía de TinyFish y se probó el box con el DOF del 06/11/2026.
- Verificación: aparece una sola vez en la lista; SKILL.md dice 1.2.0 y trae la sección «Fuentes con el box y ejecución automática»; prueba de chat aprobada; prueba del box: matutina 304/2026 de 358 páginas y vespertina 305/2026 de 8 páginas, páginas reales = declaradas, números consecutivos, OCR en español funcionando → aprobado.
- Pendiente: actualizar la imagen del box a v14 después del SJF del viernes.
### 2026-11-08 · paquete de entrega reutilizable
- Agente: Claude (sesión en la nube, claude-fable-5-1).
- Cambios: `scripts/paquete/` (build.js, email.js, audit.py, content.ejemplo.js, README) generan los cuatro archivos y el correo HTML desde `content.js` y `guia.js`; `references/box.md` lo enlaza.
- Verificación: DOCX idéntico al paquete del 3/11/2026 salvo los ids internos de hipervínculo; `python3 -m pytest -q` 45 aprobadas.

### Skill 1.2.0 — 2026-11-08: fuentes con el box y ejecución automática
- Agente: Claude (sesión en la nube, modelo claude-fable-5-1) — ejecución programada no; solicitud directa de Emi.
- Solicitud: Emi, 8/11/2026: combinar TinyFish, el box de Simular, la nube de Claude y su Mac con planes A, B y C por paso; velocidad, precisión y cero errores; reportes de martes y jueves automáticos, listos a las 07:30; todo en este repositorio, que sigue público.
- Cambios: `scripts/paquete/` (build.js, email.js, audit.py, content.ejemplo.js, README: generan los cuatro archivos y el correo HTML desde content.js y guia.js; probado: DOCX idéntico al paquete del 3/11/2026), `scripts/box/` (arranque.sh, fuentes.sh, dof_fuentes.py, paginas.py, ocr.py, manifiesto.py, sjf_fuentes.mjs), nueva `references/box.md` (reparto de papeles, hechos comprobados de los portales, calendario de tareas, planes A/B/C, compuertas), SKILL.md 1.2.0 (sección «Fuentes con el box y ejecución automática», horas de cierre 05:50/06:05 y lector nocturno, vía A del PDF por el box), `references/desbloqueo.md` (el box antes de pedir archivos a Emi), `references/claude-code.md` (programación con tareas de Claude).
- Verificación: regresión contra el periodo del 3/11/2026 en el box: DOF 30/10 MAT 144 pp. (297/2026), 30/10 VES 12 pp. (298), 02/11 156 pp. (299), 03/11 232 pp. (300), 4 anexos aparte localizados (2 en imagen, OCR en español); SJF del 30/10: 31 tesis (17 J, 14 aisladas), 16 ejecutorias, 4 votos, 0 acuerdos, 26 anexos con SHA-256 idénticos al paquete entregado a mano → aprobado. Lector subagente leyendo del box con `read_file` → aprobado. `python3 -m pytest -q`, `ia/check_skill.py` e `ia/test_guard.py`: ver resultado en el commit.
- Pendiente: crear las cuatro tareas programadas y el monitor; primera semana en modo vigilado; medir créditos del box por corrida.

### 2026-11-04 · corrección: puentes de skill con YAML válido

- Agente: Claude Code (sesión en la nube)
- Solicitud: autocorrección de Claude Code al revisar la skill matriz-castorena (4/11/2026).
- Cambios: los puentes `.claude/skills/` y `.agents/skills/` copiaban la descripción sin comillas; si contenía «: » el YAML quedaba inválido (afectaba a tareas-maestria y meta-ads-client-onboarding). Ahora va entre comillas, `ia/check_skill.py` rechaza valores que rompan el YAML y el control previo al commit revisa también los puentes.
- Archivos: `ia/check_skill.py`, `ia/politica.json`, `ia/REGLAS.md`, puentes de skill (si existen) y este registro.
- Verificación: `python3 ia/test_guard.py` → aprobado; `python3 ia/verificar.py inicio` → aprobado.
- Pendiente: ninguno.

### 2026-11-04 · corrección: flag de push mal formado

- Agente: Claude Code (sesión en la nube)
- Solicitud: autocorrección de Claude Code al revisar su propio comando (4/11/2026).
- Cambios: la regla que prohíbe forzar el push no atrapaba flags cortos mal formados que contienen `f` o `d` (por ejemplo `-f-never`); el patrón ahora es `-(?!-)\S*[fd]\S*`. Se añadió el caso a las pruebas. Ese push concreto (rama de mes.) fue de avance lineal y no borró historial.
- Archivos: `ia/politica.json`, `ia/REGLAS.md`, `ia/INSTRUCCIONES_PROYECTO.md` y este registro.
- Verificación: `python3 ia/test_guard.py` → aprobado; `python3 ia/verificar.py inicio` → aprobado.
- Pendiente: ninguno.

### 2026-11-04 · frenos de git también para Codex, ChatGPT y Gemini

- Agente: Claude Code (sesión en la nube)
- Solicitud: Emi, 4/11/2026: que los frenos de git funcionen también con Codex y ChatGPT, no solo con Claude.
- Cambios: `python3 ia/verificar.py inicio`, que `AGENTS.md` pide ejecutar a cualquier IA al empezar, ahora también activa los hooks de git si faltan (antes solo lo hacía el hook de Claude Code). Así Codex, ChatGPT con terminal y Gemini CLI quedan con los mismos frenos de commit y push. `AGENTS.md` e `ia/INSTRUCCIONES_PROYECTO.md` lo indican.
- Archivos: `ia/verificar.py`, `ia/test_guard.py`, `ia/INSTRUCCIONES_PROYECTO.md`, `AGENTS.md` y este registro.
- Verificación: `python3 ia/test_guard.py` → aprobado; `python3 ia/verificar.py inicio` → aprobado.
- Pendiente: ninguno.

### 2026-11-04 · arranque común entre IA (protocolo 1.1.0)

- Agente: Claude Code (sesión en la nube)
- Solicitud: Emi, 4/11/2026: «haz lo que tengas que hacer para que entiendas» las reglas al trabajar.
- Cambios: `python3 ia/verificar.py inicio` resume al empezar rama, último commit y su IA, reglas, registro vigente y hooks de git; en Claude Code corre solo con un hook `SessionStart` y activa los hooks de git si faltan. `ia/PROTOCOLO.md` pasa a 1.1.0; `AGENTS.md`, `GEMINI.md` e `ia/INSTRUCCIONES_PROYECTO.md` indican el comando a las demás IA.
- Archivos: `.claude/settings.json`, `ia/verificar.py`, `ia/test_guard.py`, `ia/PROTOCOLO.md`, `ia/INSTRUCCIONES_PROYECTO.md`, `AGENTS.md`, `GEMINI.md` y este registro.
- Verificación: `python3 ia/test_guard.py` → aprobado; `python3 ia/verificar.py inicio` → aprobado.
- Pendiente: ninguno.

### Skill 1.1.2 — 2026-11-04: registro obligatorio y trabajo entre IA
- Agente: Claude Code (sesión en la nube; modelo según la sesión)
- Solicitud: Emi, 4/11/2026: auditar y documentar las mejoras, hacerlas funcionar igual con ChatGPT, Gemini u otra IA, y documentar siempre todo cambio, use la IA que use, bajo las mismas reglas.
- Cambios: capa común `ia/` (protocolo común 1.0.0 basado en el de Mes, `REGLAS.md` generadas de `politica.json`, frenos para Claude Code, hooks de git para cualquier IA, workflow `registro-ia.yml`, `INSTRUCCIONES_PROYECTO.md` para ChatGPT y Gemini, plantillas de petición y entrega); `GEMINI.md`; sección «Trabajo entre IA» en `AGENTS.md`; `.claude/settings.json` apunta a `ia/guard.py` (se retira `.claude/hooks/`); auditoría en `ia/AUDITORIA_2026-11-04.md`. Skill 1.1.2: sección «Registro y continuidad entre IA» y nota de portabilidad en `references/claude-code.md`; el método no cambia.
- Archivos: ver `ia/AUDITORIA_2026-11-04.md`, sección «Archivos cambiados».
- Verificación: `python3 ia/test_guard.py` → aprobado; `python3 ia/verificar.py reglas --check` → aprobado; `python3 -m pytest -q` → aprobado (45).
- Revisión independiente: 17 hallazgos sobre el código común; corregidos los reproducidos, con pruebas de regresión (detalle en `ia/AUDITORIA_2026-11-04.md`).
- Pendiente: activar los hooks de git en cada copia (`sh ia/instalar.sh`); opcionalmente exigir el check `registro-ia` con protección de rama en GitHub.

### Skill 1.1.1 — 2026-11-04
- SKILL.md más ligero: «Módulo semanal SJF — obligatorio», «Operación SJF asistida y recuperación de documentos» y «Distribución semanal definitiva — aprobada 20/10/2026» pasan literalmente a `references/sjf-y-distribucion.md`; el «Protocolo obligatorio de desbloqueo con intervención de Emi — 20/10/2026» y sus portales oficiales, a `references/desbloqueo.md`. Solo se ajustaron rutas relativas de enlaces. Conservan su fuerza y sus reglas de precedencia.
- SKILL.md conserva un resumen de invariantes de calendario y destinatario, con la orden de leer íntegra la referencia antes de operar SJF, distribución o bloqueos.
- Nueva sección «Terminado y trabajo en Claude Code»: criterio de terminado verificable, entrevista solo en entregas extraordinarias o cambios de formato/alcance (nunca en las ejecuciones programadas) y pasos de máxima profundidad.
- Nuevos `references/claude-code.md` (hooks, reparto en paralelo, `/goal`, `/loop`, programación, navegador) y `scripts/headless.sh` (ejemplos de `claude -p`; no se activa al instalar).
- Descripción fusionada con la instalada en claude.ai para mejorar el disparo, sin perder el SJF semanal ni la exclusión.
- Prueba nueva que comprueba que el texto movido está completo en `references/` y que sus enlaces existen.
- El método jurídico, las reglas de verificación, privacidad y envío, el estilo aprobado y el calendario no cambian. Esta versión no es el parche independiente 1.2.0, que sigue sin aplicarse; el paquete Python sigue en 1.0.0.

### Maintenance — 2026-11-03
- Se modernizó el frontmatter de la skill para Codex sin cambiar la versión 1.1.0 ni el método jurídico.
- La descripción distingue el encargo DOF/SJF de la redacción jurídica genérica.
- Se añadió un extra reproducible de pruebas y el comando local correspondiente.

### Changed — 2026-10-20: calendario definitivo de entregas
- Viernes: preparación SJF interna sin correo ordinario separado.
- Martes: un único paquete DOF + SJF de cuatro adjuntos.
- Jueves: exclusivamente DOF, cuatro adjuntos, sin correcciones SJF.
- Independencia de auditoría DOF jueves y bloqueo de cierre conjunto martes cuando falte DOF o SJF.
- Se conservan horarios y reglas de lectura íntegra; el parche 1.2.0 continúa independiente.



### Audit follow-up (2026-10-20)
- Propuesta PR #2: controles fail-closed de evidencia DOF/SJF, rangos sin huecos, hashes declarados y estados de envío; pruebas unitarias y esquema de manifiesto.
- Documentación del Quality Gate y flujo SJF alineada. No implica integración automática con Gmail, lectura efectivamente realizada ni aplicación del parche independiente 1.2.0.

### Added
- Módulo documental SJF con lectura integral, estudio, opinión, continuidad y síntesis en el DOF del martes.
- Guía didáctica y plantillas de reporte, estudio y correo con lenguaje claro y fuentes verificables.
- Auditoría jurídica/editorial y ADR 0004 para distinguir publicación, obligatoriedad, efectos y cobertura.
### Scope
- Sin cambios al código, schemas, calendario DOF existente ni versión publicada. El módulo no aplica el parche 1.2.0 ni acredita una edición semanal leída.

## [1.1.0] - 2026-10-07
### Added
- Skill portable `SKILL.md` para reportes DOF Castorena.
- Formato minimalista blanco/negro/grises, enlaces oficiales identificados dentro de cada fila.
- UX de correo personal con cuatro adjuntos, comentario sugerido independiente y correo BLUF íntegro.
### Clarified
- Revisión profesional proporcional al encargo distinta de certificación exhaustiva de cobertura.
- Prohibición de afirmar «cobertura completa» sin cerrar todas las ediciones, publicaciones y anexos.

## [1.0.0] - 2026-10-02
### Added
- Especificación autónoma del monitor DOF.
- Doble vía de cobertura.
- Quality Gate jurídico/editorial.
- Prompt Maestro neutral.
- Adaptadores ChatGPT, Claude, Gemini y Grok.
- Schemas de cobertura/reporte.
- Plantillas de reporte, guía y correo.
- Librería Python mínima y pruebas.
- ADRs para decisiones de cobertura y separación de entregables.

### Changed
- Consolidación de las iteraciones desarrolladas durante septiembre-octubre de 2026 en una fuente de verdad independiente.

### Operación SJF asistida (2026-10-20)
- Nuevo registro local de PDF, hashes, páginas y controles jurídicos por edición con estado inicial PENDIENTE.
- Procedimiento de recuperación manual desde fuentes oficiales, sin sustituir lectura por índices.
- Pruebas para rechazar documentos faltantes, duplicados y cierres sin evidencia. Sin automatización de Gmail ni generación documental implícita.
