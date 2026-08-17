# Inventario y trazabilidad

De dónde salió cada cosa. Si algún día alguien pregunta «¿y esto de dónde lo sacaste?»,
la respuesta está aquí.

---

## De dónde viene el material

| Origen | Fecha | Qué aportó |
|---|---|---|
| `IAvanza Final.pdf` | 18-jul-2026 | Vector oficial: geometría del isotipo, colores exactos, las 11 divisiones, la tipografía Archivo |
| `plantillas para redes IAvanza.ai` (17 páginas, Illustrator 24.2) | 1-ago-2026 | Componentes, patrones, hoja de colores, hojas de márgenes |
| `Elementos para videos de CLAUDE.zip` (20 PNG) | 1-ago-2026 | Los mismos elementos en PNG a alta resolución |
| `IAvanza_Logos_Comunidades` | 1-ago-2026 | 55 SVG + 55 PNG: los 11 lockups de comunidad en 5 variantes |
| `03 Comunidades/_generador/lockup.py` | 7-ago-2026 | Reconstruye la geometría del lockup de comunidad y genera los de **IA Human** e **IA Teachers**. Su prueba: regenera los 11 anteriores **byte a byte** (`python3 lockup.py verificar`) |
| `03 Comunidades/_generador/colores.py` | 7-ago-2026 | El barrido con el que se eligieron `#EF0582` y `#CA5B0E` midiendo ΔE2000 y contraste, no a ojo |
| `01 Video/iavanza-webinar/assets/` | 18-jul-2026 | Isotipo vectorial recoloreable, lockups, subset de Archivo, overlays de vídeo |

Los originales están intactos en **`_fuente/`**. Nada de lo que hay ahí se toca.

---

## Mapa: página del `.ai` → nombre canónico

| Pág. | Nombre del diseñador | Ahora se llama | Colores |
|---:|---|---|---|
| 7 | Elementos para la IA-07 | `logo/iavanza-lockup-oficial.svg` | `#0572DD` `#353535` |
| 1 | Elementos para la IA-01 | `logo/iavanza-lockup-tenue.svg` | `#F3F4F4` |
| 2 | Elementos para la IA-02 | `componentes/pildora-fecha.svg` | `#0572DD` `#353535` |
| 10 | Elementos para la IA-10 | `componentes/pildora-fecha-tenue.svg` | `#F3F4F4` |
| 3 | Elementos para la IA-03 | `componentes/pildora-hora.svg` | `#0572DD` `#353535` |
| 11 | Elementos para la IA-11 | `componentes/pildora-hora-tenue.svg` | `#F3F4F4` |
| 4 | Elementos para la IA-04 | `componentes/pildora-modalidad.svg` | `#0572DD` `#353535` |
| 12 | Elementos para la IA-12 | `componentes/pildora-modalidad-tenue.svg` | `#F3F4F4` |
| 6 | Elementos para la IA-06 | `componentes/banner-expositor-azul.svg` | `#0572DD` `#353535` `#F4F4F4` *(venía en `#0262E5`)* |
| 8 | Elementos para la IA-08 | `componentes/banner-expositor-claro.svg` | `#0572DD` `#F3F4F4` `#353535` *(venía en `#0262E5`)* |
| 15 | Elementos para la IA-15 | `patrones/trama-puntos.svg` *(reescrito paramétrico)* | `#0572DD` |
| 14 | Elementos para la IA-14 | `patrones/fondo-isotipo-9x16.svg` *(reescrito)* | `#0572DD` + `#0263E5` |
| 5 | Elementos para la IA-05 | `co-marca/enlata-wordmark.svg` | `#000000` `#3F1FDB` `#E500DA` |
| 9 | Elementos para la IA-09 | `co-marca/enlata-wordmark-tenue.svg` | `#F3F4F4` |
| 16 | Margenes de logos-01 | `co-marca/margenes/margenes-enlata.svg` | — |
| 17 | Margenes de logos-02 | `co-marca/margenes/margenes-iavanza.svg` | — |
| 13 | Colores de la marca IAVANZA-01 | `_derivados/hoja-colores-diseñador.svg` | la hoja «Colores a usar» |
| — | ISO para animar-01 | `_derivados/isotipo-para-animar.png` | `#0572DD` |
| — | ISO para animar-02 | `_derivados/rayo-para-animar.png` | `#0572DD` |
| — | Fondo blanco para animar-01 | `patrones/lienzo-blanco-9x16.png` | `#FFFFFF` |

*(No existe «Elementos para la IA-13»: la numeración del diseñador se salta el 13.)*

---

## Qué se cambió y por qué

| Cambio | Motivo |
|---|---|
| **El texto se re-tipografió en Archivo** | El `.ai` venía en **Acumin Variable Concept**, que es de Adobe Fonts (de pago) y no se puede empaquetar. Los `.svg` extraídos conservan el trazo original; los `.editable.svg` usan Archivo. |
| **Trama de puntos reescrita** | El extractor la convirtió en 312 paths + 432 stops de degradado = 137 KB. La versión paramétrica pesa **915 bytes** y se puede escalar y recolorear. |
| **Fondo de portada reescrito** | Igual: 5.5 MB de malla de degradado → SVG paramétrico. El original quedó en `_derivados/`. |
| **4 lockups de comunidad recoloreados** | Las versiones `-oscuro` de Desarrolla, JCI y Legal apuntaban a ~2.1:1 contra el fondo oscuro, por debajo del mínimo WCAG de 3:1. Puyadores no tenía versión oscura y también la necesitaba. |
| **Archivo variable instanciada en 5 pesos** | El subset que venía del PDF sólo servía para regenerar los assets existentes. Ahora hay TTF completos y se puede tipografiar cualquier texto. |
| **Nombres en español, sin números** | `Elementos para la IA-08.png` no dice nada. `banner-expositor-claro.svg` sí. |
| **Los 2 banners pasaron de `#0262E5` a `#0572DD`** | Decisión de Piero del 1-ago: el azul de la marca es el del vector oficial. Los originales del diseñador siguen intactos en `_fuente/`. |
| **Todo el texto se convirtió a TRAZO en Archivo** | Ni `font-family` ni `@font-face` en base64 funcionan: el renderizador ignora el segundo y el primero depende de que la fuente esté instalada. A trazo se ve igual en todas partes, con el kerning real de la fuente. Los originales en Acumin quedaron en `_derivados/originales-acumin/`. |
| **Se redibujaron 4 iconos** | globo, personas, certificado y en-vivo. Piero los rechazó; se rehicieron con la misma regla de trazo. |
| **La auditoría de marca se enganchó a los generadores, no a un paso aparte** | Un paso que hay que acordarse de correr no se corre. Ahora cada generador la llama al terminar y va envuelta en try/except: si la auditoría falla, la pieza se genera igual. |
| **El regex de colores tenía agujeros** | Sólo veía `#RRGGBB` y `rgb()` en porcentajes. Un HTML con `#fff`, `rgb(5,114,221)`, `rgba()` o `white` pasaba la auditoría con colores fuera de paleta. |
| **Se añadió la regla de «color retirado»** | Un color puede estar en los tokens y estar prohibido. `#0262E5` lo estaba, y seguía pintándose como fondo de portada en cada build: la auditoría vieja no lo veía porque técnicamente sí estaba en la paleta. |
| **El fondo de portada 9:16 se rehizo** | Su base era el azul retirado `#0262E5` y el isotipo el azul de marca: 1,15:1, o sea invisible. Ahora es azul de marca con el isotipo en blanco tenue, como el rayo del resto del sistema. |
| **La pastilla índigo de Enlata quedó RETIRADA** | Piero la marcó como vieja el 2-ago-2026. La firma la usaba: se cambió a la construcción PLANA del vector del diseñador. ⚠️ **No es sólo otra presentación:** el lettering es distinto, más pesado y más ancho, y lleva el cuadrado índigo y el punto magenta. Arrastra a **todo** `04 Marca/logo_enlata/`, que se trazó con potrace desde ese arte. `python3 build.py retirados` avisa si vuelve a entrar. |
| **La firma de correo rompe la regla del trazo a propósito** | Es la única pieza con texto de verdad. En un correo el texto tiene que poder copiarse y pulsarse, y Gmail descarta el SVG. Documentado como excepción en DESIGN.md, no dejado como incoherencia. |
| **La firma lleva la marca de Enlata, no la de IAvanza** | Lo pidió Piero: la firma es institucional. Sus colores no están en la paleta de IAvanza, así que la auditoría no la mira — y tampoco podría, porque sólo recorre `*.svg`. |
| **La barra de remate sobre azul pasó de ink a cian** | El ink sobre azul da 2,60:1, que es el par que DESIGN.md prohíbe por escrito, y esa mitad de la barra se volvía invisible. Corregido en carrusel, presentación, kit de webinar y post-evento. |
| **La foto del recap va en franja, no de fondo** | Regla permanente de Piero: el texto no tapa rostros. Un fondo a sangre con las cifras encima tapa caras siempre. |
| **Las referencias a secciones de DESIGN.md pasaron a citarse por NOMBRE** | Se citaban por número (`§14`) y cada sección nueva las dejaba apuntando a otra cosa. Ya pasó dos veces. |
| **Los formatos con generador propio ya no llevan plantilla genérica** | `build.py` hacía un `certificado--claro.svg`, un `webinar--claro.svg`, etc. peores que los que sacan sus scripts, y confundían. Ahora los salta y lo dice. En los tokens se marcan con la clave `generador`. |
| **Entraron IA Human e IA Teachers (7-ago-2026)** | Los tokens sólo conocían once comunidades y cualquier pieza con `#EF0582` o `#CA5B0E` fallaba la regla dura `color` de la auditoría con «no está en la paleta». Al darlas de alta salió que **`build.py` genera el isotipo de una comunidad pero NO su lockup** (los 44 del kit sólo se recolorean), y `zoom.py fondos` reventaba a mitad del bucle dejando tres fondos virtuales sin regenerar y sin decirlo. Ahora `build.py logo` avisa de los lockups que falten y `zoom.py` se salta la comunidad incompleta en vez de morirse. |
| **La lámina `rejilla` subió al sistema** | Vivía en `04 Redes/_generador/redes.py` porque necesitaba dos colores que no estaban en los tokens. Ya es un tipo más de `carrusel.py` y se dibuja desde `color.comunidades`: dar de alta una comunidad la mete sola. |
| **La hoja de contacto de los lockups se generó desde los tokens** | La que venía del kit era un PNG suelto que decía «LAS 11 COMUNIDADES» y traía Puyadores en el azul viejo `#0572DD`: mentía en dos cosas y nadie tenía cómo rehacerla. Ahora la escribe `build.py logo` y se llama `_contacto-13-lockups.png`. |
| **El motor de maquetación se mudó a `piezas.py`** | Lo escribí para el carrusel, pero la presentación necesita el mismo apilado por columna con encogido automático. Estaba en `carrusel.py`, y un archivo llamado «carrusel» no es sitio para algo que usa media casa. |
| **Entró la prueba de regresión (7-ago-2026)** | El sistema regeneraba 500 piezas sin forma de saber cuáles se movían con un cambio. `build.py sello` graba el hash de cada una y `build.py regresion` dice el radio de impacto. Los PDF y el `.pptx` quedan fuera del sello porque llevan la fecha dentro: medido, de 503 ficheros repetir el build sólo mueve esos 4. |
| **`flyer.py --help` estaba roto** | El help de `--foto-centro` decía «63 % del ancho» y argparse interpola los help: «% d» es una conversión válida, así que el `--help` entero moría con «%d format: a number is required, not dict». Escapado a `%%`. Comprobado que los 10 CLI del sistema responden a `--help`. |
| **La zona segura se unificó en 269/400 (7-ago-2026)** | Estaba en CINCO sitios con TRES valores, y el generador era más permisivo que el auditor: el flyer de historia acabó con contenido en y=1521 cuando la auditoría prohíbe por debajo de 1520. Ahora vive sólo en `tokens.zona_segura`. |
| **La regla `zona-segura` de la auditoría no disparaba** | Promediaba el detalle de la banda entera y un logo de 260×260 en 1080×335 se diluye: la banda limpia daba 5,96, con logo 9,84, y el umbral estaba en 13,25. Ahora cuenta píxeles de detalle **por fila** (24,8 → 69,6 en el mismo caso). Al arreglarla salió sola la lámina de post-evento con el lockup dentro de la banda. |
| **`seguro_arriba` se leía al revés en dos sitios** | Es la banda que la interfaz TAPA, no un sitio donde colocar cosas. `postevento.py` centraba ahí el logo (con `--comarca` y foto caía en y≈100) y `build.py overlays` la marca de agua. Los dos van ahora justo debajo. |
| **Entró `entorno.py` (7-ago-2026)** | `rsvg-convert` se llamaba en 17 sitios de 11 scripts sin comprobarse nunca. `certificado.py --pdf` sobre un CSV escribía el primer SVG, reventaba y dejaba un lote que parecía bueno pero más corto. Ahora cada generador comprueba el entorno antes de escribir nada, y `python3 build.py doctor` da el informe. |
| **Las licencias OFL entraron en `fuentes/`** | La OFL obliga a que su texto viaje con los archivos y no estaba: redistribuir la carpeta la incumplía. Se bajaron de `github.com/google/fonts` porque su línea de copyright es exactamente la que traen dentro los TTF — comprobado en los 13. |
| **`correo.py` dejó de apuntar a una ruta absoluta** | Era la única que quedaba en el sistema (`una carpeta local…`) y en otra máquina no existe. Ahora se resuelve por `--contenido`, por `IAVANZA_TEXTO_GEW` y por las rutas conocidas, y si no aparece lo dice con las tres que probó. |
| **Vision ya no falla en silencio** | `_vision` se comía cualquier excepción: sin `swiftc`, `caras()` devolvía lista vacía igual que si la foto no tuviera gente, y la pieza salía diciendo «no encontré caras». Ahora hay `vision_motivo()` y las láminas avisan con «NO se comprobó que el texto no tape caras». |
| **Los lockups se rehicieron desde el vector limpio del `.ai`** | El `iavanza-lockup.svg` del kit viejo era una hoja de contacto con tres versiones apiladas; el `viewBox` recortaba a una, así que suelto se veía bien, pero al incrustarlo en otra pieza salían las tres. |
| **El contacto salió del código (8-ago-2026)** | El correo, el celular y el RNC estaban a mano en `correo.py` y `firma.py`, y de ahí horneados en las plantillas: cambiar un teléfono eran **47 ficheros** medidos con la regresión. Ahora viven en `tokens.contacto`, se pisan con `tokens/contacto.local.json` (que no entra en git ni en el sello) y los generadores los leen con `piezas.contacto()`. Los 21 correos del GEW salieron byte a byte idénticos tras el refactor: 20 sin mover y el 21º sólo porque estaba rancio. |
| **`build.py sello` construía después de sellar** | Sellé sin construir tras editar `correo.py`, así que el sello guardó la previsualización del código viejo, y al día siguiente la primera regeneración honesta apareció como «1 fichero cambiado» sin que nadie hubiera cambiado nada. Un sello de una salida rancia miente en la dirección peor: inventa un cambio. Ahora `sello` corre el build entero antes, y `--rapido` lo salta sólo si acabas de construir tú. |
| **Entraron `prepublicar.py` y `empaquetar.py` (8-ago-2026)** | El sistema iba a un repo **público** y llevaba dentro 23 nombres de personas de la comunidad, el celular y el RNC en 45 ficheros, y rutas del disco en `meta.fuentes_de_verdad` — que mi primera versión del escáner **no vio**, porque buscaba `/Users/` y la ruta estaba escrita `~/Downloads/…`. La exención del escáner es **por línea** (`# prepublicar: ok`), nunca por fichero: probado con una fuga escrita dos líneas debajo de una línea exenta, que se sigue marcando. |
| **⚠️ FUGA REAL: se publicó el celular, el correo, el RNC y 5 nombres (9-ago-2026)** | El repo estuvo público **4 minutos** con datos reales dentro, y la puerta había dicho «✓ nada que no deba salir». **Tres causas, y las tres son la misma**: (1) `.gs` no estaba en la lista de 11 extensiones que el escáner leía, y `plantillas/correo-gew/apps-script/Codigo.gs` llevaba 9 datos reales; (2) la regla `persona` se construía leyendo los `champions` del **paquete ya saneado**, o sea vacíos, así que **la regla no llegaba a existir** y 5 nombres pasaron; (3) `skill_md()` escribía `SKILL.md` **después** de sanear, así que nadie la limpiaba. Arreglado: el escáner ya no tiene lista de extensiones —lee todo lo que decodifique como UTF-8—, la lista de nombres se le pasa desde el taller con `--nombres` y **falla declarando «NO SE COMPROBÓ: personas»** si le falta, y lo que se escribe va antes de sanear. Los tres tienen su prueba en `--autoprueba` (dirección 3). |
| **Las pruebas del escáner usaban datos reales** | El celular y el RNC de verdad eran los fixtures de `--autoprueba`, exentos por el pragma… y por tanto igual de publicados. **Una prueba con un dato real es una fuga con coartada.** Ahora los fixtures son ficticios (`809-555-0101`, `RNC 401999999`, `@ejemploficticio.do`). |<!-- prepublicar: ok · esta fila CITA los fixtures ficticios; el pragma va aquí y no en PERMITIDOS, porque exonerar esos dos valores dejaría sin dientes a las reglas telefono y rnc, que son justo las que ellos prueban -->
| **Un force-push NO borra el commit en GitHub** | Tras reescribir el historial, el commit viejo seguía leyéndose por su SHA con la API. Lo único que garantiza el borrado es eliminar el repo y recrearlo. Sin auth daba 404 porque el repo ya estaba en privado, que fue la contención inmediata. |
| **`claude plugin validate` NO comprueba que la fuente del plugin exista** | Pasó en verde con `"source": "./no-existe-esta-carpeta"`. Sólo valida el esquema del manifiesto. Por eso la fuente del `marketplace.json` apunta al repo de GitHub por su nombre —forma documentada— en vez de a la ruta relativa a la raíz, que es lo natural pero no aparece en la documentación y habría fallado al instalar, no al validar. |

---

## Qué NO se tocó

- Los originales de `_fuente/` — intactos, byte por byte.
- `01 Video/iavanza-webinar/assets/` — el pipeline de vídeo sigue leyendo de ahí. Cuando
  quieras, se apunta a este repo con la variable `IAVANZA_ASSETS_DIR`.
- Los 55 lockups de comunidad del kit del 1-ago, salvo los 3 recoloreados por contraste.
  Los 8 de IA Human e IA Teachers son nuevos, y son **byte a byte los mismos** que ya se
  entregaron en `01 Logos/11 IA Human` y `12 IA Teachers`: se comprobaron antes de instalarlos.
- Las 22 láminas de los tres carruseles de `04 Redes`, ya publicados. Al subir la lámina
  `rejilla` al sistema se comprobó que el SVG sale idéntico al publicado, carácter por carácter.
- La carpeta de descargas de Piero. Nada movido, todo copiado.

---

## Estructura

```
iavanza_design_system/
├── LEEME.md           ← el índice. Empieza por aquí.
├── DESIGN.md          ← la especificación normativa.
├── DECISIONES.md      ← lo que falta decidir y lo que falta conseguir
├── INVENTARIO.md      ← este archivo
├── index.html         ← página visual de referencia (doble clic)
├── build.py           ← el motor: regenera todo desde los tokens
├── tokens/
│   ├── tokens.json    ← ⭐ FUENTE DE VERDAD. Lo único que se edita a mano.
│   ├── _sello.json    ← generado — hash de las 500 piezas, para `build.py regresion`
│   ├── tokens.css     ← generado — variables CSS
│   ├── tokens.yaml    ← generado — para los pipelines de vídeo
│   ├── tokens.py      ← generado — para los scripts de ffmpeg/PIL
│   └── paleta.txt     ← generado — para copiar y pegar en Canva
├── logo/              ← isotipo, lockup, 4 variantes de color
│   ├── comunidades/   ← 13 comunidades × 5 variantes + la hoja de contacto
│   └── _png/          ← isotipo a 256/512/1024 para WhatsApp y favicons
├── componentes/       ← píldoras y banners (versión fiel + versión editable)
├── entorno.py         ← ⭐ comprueba rsvg-convert, swiftc y los paquetes ANTES de empezar
├── texto.py           ← convierte texto a trazo en Archivo, con kerning
├── piezas.py          ← píldoras, banner de expositor y el motor de maquetación (Col)
├── guion.py           ← el formato de texto del carrusel y la presentación
├── encuadre.py        ← coloca la foto por el tamaño de la CABEZA; caras con Vision
├── cara.swift         ← VNDetectFaceRectangles. Se compila solo la primera vez
├── flyer.py           ← ⭐ genera el flyer de evento 16:9
├── flyer_vertical.py  ← ⭐ el mismo flyer en historia · retrato · cuadrado
├── certificado.py     ← ⭐ certificados, uno o por lote desde CSV
├── zoom.py            ← ⭐ fondos virtuales, láminas y rótulo para OBS
├── carrusel.py        ← ⭐ carrusel 1080×1350 desde un guion → PNG + PDF
├── presentacion.py    ← ⭐ plantilla .pptx editable + deck exacto en PDF
├── auditoria.py       ← ⭐ revisa el buen uso de marca. La llaman todos los generadores
├── postevento.py      ← ⭐ recap del día siguiente, en 3 lienzos
├── firma.py           ← ⭐ firma de correo, marca ENLATA (HTML, no SVG)
├── correo.py          ← ⭐ los correos de la convocatoria (el TEXTO vive fuera del sistema)
├── prepublicar.py     ← ⭐ la puerta: ¿hay algo que no deba salir a un repo público?
├── empaquetar.py      ← ⭐ arma el repo público del sistema. NO publica
├── zoom/              ← 15 fondos virtuales (13 comunidades + claro + azul) + las 3 láminas (PNG)
├── iconos/            ← 38 iconos × 4 colores + hoja de contacto
├── _salida/           ← lo que generas tú con flyer.py, carrusel.py o presentacion.py
├── plantillas/        ← 6 lienzos genéricos × (claro · azul · guías), más:
│   ├── carrusel/          ← el carrusel de ejemplo, renderizado
│   ├── presentacion/      ← el deck de ejemplo, renderizado
│   ├── postevento/        ← el recap de ejemplo (⚠️ cifras falsas, no publicar)
│   ├── firma/             ← ⭐ la firma de correo + subir/ + COMO-INSTALAR.md
│   ├── presentacion-iavanza.pptx   ← ⭐ la plantilla editable
│   └── *-guion-ejemplo.txt         ← los guiones de ejemplo, para copiar
├── patrones/          ← trama de puntos, fondos
├── co-marca/          ← lockup Enlata × IAvanza, wordmark Enlata, hojas de márgenes
├── fuentes/           ← Archivo (VF + 5 estáticas), Poppins y sus dos OFL
├── overlays/          ← PNG 1080×1920 para vídeo
├── _fuente/           ← originales del diseñador, intactos
└── _derivados/        ← subproductos y referencias (no son producción)
```
