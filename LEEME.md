# Sistema de diseño IAvanza

Todo lo visual de IAvanza en un solo sitio, con un único archivo que manda sobre el resto.

**Creado el 1-ago-2026** a partir del paquete que mandó el diseñador ese mismo día
(`Elementos para videos de CLAUDE` + `plantillas para redes IAvanza.ai`), del vector
oficial `IAvanza Final.pdf` y del kit de vídeo que ya existía.

---

## Antes de nada, en una máquina nueva

```bash
python3 build.py doctor
```

Dice qué hay instalado y qué falta, con el comando de instalación de cada cosa. Lo
imprescindible son tres: **`rsvg-convert`** (`brew install librsvg`), **`fontTools`** y
**`Pillow`** (`pip3 install fonttools pillow`). Sin el primero no sale ni un PNG.

Los generadores lo comprueban solos al arrancar y se paran antes de escribir nada, así que
un lote de certificados ya no puede quedarse a medias sin avisar.

## Si sólo vas a leer una cosa

📄 **[DESIGN.md](DESIGN.md)** — colores, tipografía, logo, componentes, iconos, formatos, reglas.

## Si vas a decidir algo

📄 **[DECISIONES.md](DECISIONES.md)** — lo que ya está cerrado (el azul es `#0262E5`), lo que
sigue abierto y lo que todavía no existe.

## Si vas a montar un webinar

Tres cosas, en este orden:

```bash
python3 zoom.py fondos
```
Los fondos virtuales (uno por comunidad, para los champions). Se ponen en Zoom desde
ajustes → «Fondo y efectos» → «Fondos virtuales» → «+» → Agregar imagen.

```bash
python3 zoom.py laminas --titulo "Nombre del webinar" --fecha "6 de agosto" --hora "7:00 P. M." --qr "https://chat.whatsapp.com/..."
```
Las tres láminas para compartir pantalla: comenzamos · preguntas · gracias.

```bash
python3 certificado.py --lote asistentes.csv --evento "Nombre del webinar" --fecha "6 de agosto de 2026" --horas 2 --modalidad online --pdf --unido
```
Los certificados, uno por asistente. El CSV sólo necesita una columna `nombre`.

## Si vas a publicar un carrusel

El contenido se escribe en un archivo de texto; el diseño lo pone la máquina.

```bash
python3 carrusel.py --plantilla-guion > mi-carrusel.txt
```

Ábrelo con TextEdit y cambia los textos. Cada lámina empieza con `:: tipo`. Después:

```bash
python3 carrusel.py --guion mi-carrusel.txt --nombre finanzas --pdf
```

Te deja los PNG (para Instagram), el PDF (para LinkedIn, como «documento») y una hoja
`_contacto.png` con todas las láminas juntas, para revisar el orden antes de publicar.

Los tipos de lámina son `portada · texto · dato · cita · rejilla · cierre`. La `rejilla`
pinta **las trece comunidades** con su color y su descriptor y no lleva contenido propio:
sale sola de `tokens.json`, tú sólo le escribes el titular.

## Si vas a dar una charla

Dos caminos, y la elección importa:

```bash
python3 presentacion.py pptx
```
La **plantilla editable**. Se abre en PowerPoint, Keynote o Google Slides, trae una
lámina de cada tipo y una última con las instrucciones. Duplicas la que necesites y
cambias el texto. ⚠️ Necesita que tengas Archivo instalada (ver más abajo).

```bash
python3 presentacion.py deck --guion mi-charla.txt
```
El **deck exacto** en PDF, desde un guion de texto igual que el del carrusel. No hace
falta instalar nada: se ve idéntico en cualquier ordenador o proyector. Es lo que
conviene mandar por correo.

**Hay cuatro tipos de lámina con foto**: `foto` (a sangre, con velo), `foto-texto` (media y
media), `ponente` y `galeria`. En las de foto, **la zona del texto la elige el generador
buscando el lado donde no tape ninguna cara** — usa Vision para encontrarlas y avisa si no
puede cumplir la regla. La ruta de la imagen va en `foto:` dentro del guion.

## Si el evento ya pasó

```bash
python3 postevento.py --evento "Nombre del evento" --fecha "6 de agosto de 2026" --dato "412|se registraron" --dato "287|llegaron" --proximo "Jueves 13: …" --foto foto-del-evento.jpg
```

Saca el recap en los tres lienzos de una vez: retrato para el feed, historia y la
horizontal para LinkedIn.

⚠️ **Dos reglas que no son de gusto.** Van **registrados y llegaron**, los dos —es el dato
doble que Enlata le pide por escrito a sus aliados— y después resultados, no vanidad:
Enlata publicó que «medir asistentes es la métrica más fácil y la más inútil». Y **si un
dato no lo tienes medido, lo dejas fuera**: no se rellena.

La foto va en franja, nunca de fondo, para que el texto no tape ninguna cara.

## Si necesitas la firma de correo

```bash
python3 firma.py
```

Sale con la marca de **Enlata** (con `--comarca`, Enlata × IAvanza) y con los datos ya
verificados. Abre `plantillas/firma/_previsualizacion.html` para verla, y
`COMO-INSTALAR.md` para el paso a paso de Gmail, Apple Mail y Outlook.

⚠️ **Gmail no muestra imágenes incrustadas.** Mientras el logo no esté subido a
`www.enlata.do`, usa `firma-sin-imagenes.html`: no lleva ni una imagen y no se puede romper.

## Si vas a sacar el flyer de un evento

```bash
cd "$(dirname "$0")" 2>/dev/null; python3 flyer.py --plantilla
```

Eso te saca el flyer en blanco. Para uno de verdad, mira el ejemplo completo en
[DESIGN.md, «El flyer de evento»](DESIGN.md). El texto sale ya en la tipografía de la marca —
no hace falta instalar nada.

**El titular es de dos colores y arranca en azul**: `--antetitulo` va EN AZUL y `--titulo` sigue
en ink. Es la misma regla en 16:9 y en vertical.

## Si lo quieres en vertical

```bash
python3 flyer_vertical.py --formato historia --plantilla
```

La misma pieza en alto, en tres lienzos: `historia` (1080×1920, para estados e historias),
`retrato` (1080×1350, para el feed) y `cuadrado` (1080×1080).

La composición está **medida sobre las tarjetas reales del IA Lab en Finanzas**: columna de texto
a la izquierda, silueta del rayo a la derecha con la foto encima, banner solapado y barra azul/ink
al pie. La versión anterior ponía un panel azul abajo con una curva girada; eso ya no está.

**El titular es una frase de dos colores**: `--antetitulo` arranca en azul y `--titulo` sigue en
ink, en la misma oración. Aquí los dos colores van seguidos, sin salto; en el 16:9 el arranque se
queda en su propia línea. Las líneas se cortan solas **donde cambia el color** y se reparten
parejas, así que no queda una palabra sola al final; si quieres el corte en otro sitio, ponle
un « | ».

```bash
python3 flyer_vertical.py --formato retrato \
  --antetitulo "GOBERNANZA CORPORATIVA" \
  --titulo "y nivelación en inteligencia artificial" \
  --fecha "AGOSTO|10 DE 2026" --hora "6:00 P. M." --modalidad online \
  --expositor "PIERO GÓMEZ" --puesto "Facilitador en IA aplicada" \
  --foto ~/piero-recortado.png --png
```

Si le pones foto (`--foto`), el plano se ajusta solo por el tamaño de la cabeza y **la foto se
corre a la derecha lo justo** para no montarse con el texto: la comprobación va franja por
franja, así que el titular puede convivir con la cara pero no con el hombro. Te lo dice por
pantalla.

## Si vas a tocar el sistema

Antes de cambiar un color o un token, saca la foto del estado actual:

```bash
python3 build.py sello
```

Cambia lo que quieras, corre `python3 build.py`, y después:

```bash
python3 build.py regresion
```

Te dice **exactamente qué piezas se movieron**. Cambiar una frase mueve 3 ficheros; cambiar
un teléfono mueve 47; si te salen 200, el cambio tocó más de lo que creías. Si las
diferencias son las que esperabas, vuelve a sellar.

`sello` **construye antes de sellar**, y no es opcional. Sellar sin construir guarda una
salida rancia, y al día siguiente la primera regeneración honesta aparece como «1 fichero
cambiado» sin que nadie haya cambiado nada. Pasó el 7-ago-2026. Si acabas de correr el build
tú mismo, `python3 build.py sello --rapido` se lo salta.

## Si vas a compartir el sistema

Tu contacto no está dentro del código: está en `tokens.contacto`, y se pisa con
`tokens/contacto.local.json` (copia el `.ejemplo` que está al lado). Ese fichero no entra en
git ni en el sello, así que cada máquina tiene los suyos.

Para sacar la versión pública:

```bash
python3 prepublicar.py _salida/iavanza-publico   # ¿hay algo que no deba salir?
python3 empaquetar.py --repo TU-USUARIO/EL-REPO  # arma el repo, y NO publica
```

`empaquetar.py` copia el sistema, sustituye por valores de ejemplo todo lo que
`tokens.meta.privado` declara privado —el contacto, el RNC, los nombres de las personas de
cada comunidad, las rutas de disco—, **regenera dentro del paquete** para que el saneo llegue
a las 47 piezas que llevan el contacto horneado, y al final corre `prepublicar.py` sobre el
resultado. Si encuentra algo, **se para**.

⚠️ Un repo público guarda el historial: un dato que se sube y se borra al día siguiente sigue
ahí. Por eso la comprobación es automática y puede decir «no». `empaquetar.py` deja la carpeta
lista y te da los comandos, pero **no publica**: crear el repo lo haces tú.

## La auditoría corre sola

Cada generador revisa la pieza al terminar: colores fuera de paleta, contrastes por debajo
del mínimo, texto sin convertir a trazo, tipografías ajenas, el arte retirado de Enlata,
falta de logo, logo cortado o sin aire, tramas de puntos partidas por la mitad, contenido en
la zona segura de una historia y los errores propios del HTML de correo. Son **14 reglas** y
no hay que acordarse de nada.

Encima de eso hay una **revisión visual con un modelo pequeño y rápido** (`claude-haiku-4-5`)
que mira la imagen y busca lo que un regex no ve: logo cortado o deformado, texto encima de
una cara, elementos que se pisan, cosas que no se leen.

El CLI **ya está instalado**. Falta un paso que es tuyo, porque abre el navegador:

```bash
claude
```

Escribe `/login` y listo — **una sola vez**. Desde ahí la revisión visual se enciende sola.
Mientras no esté, corren igual las reglas duras y la pieza se genera lo mismo. Nunca bloquea.

```bash
python3 auditoria.py --todo
```

Revisa el sistema entero de golpe. Y para apagarla en un lote grande:
`export IAVANZA_SIN_MODELO=1`.

## Si vas a hacer una pieza en Canva o PowerPoint

📄 **`tokens/paleta.txt`** — los códigos de color para copiar y pegar.
📁 **`logo/`** y **`componentes/`** — los SVG. Canva los acepta: *Subir → SVG*.
📁 **`fuentes/`** — doble clic en `Archivo-Regular.ttf` y `Archivo-ExtraBold.ttf` →
«Instalar fuente». Con eso Canva y PowerPoint te dejan escribir en la tipografía de la marca.

## Si eres un agente o un script

🔧 **`tokens/tokens.json`** es la fuente de verdad. Léelo de ahí, no adivines colores.
Hay espejos generados en CSS, YAML y Python en la misma carpeta.

---

## Cómo se mantiene

```bash
python3 build.py
```

Regenera los tokens derivados, instancia las fuentes, recolorea los logos, redibuja los
iconos, rehace los patrones, el lockup co-marca, las plantillas, el flyer 16:9, el flyer
vertical en sus tres lienzos, el certificado,
el kit de webinar, el carrusel, la presentación, el recap de post-evento, la firma de
correo y los overlays de vídeo;
reescribe `index.html` y saca una hoja de contacto.

```bash
python3 build.py verificar
```

Audita todos los SVG y canta cualquier color que no esté en la paleta. También lista las
decisiones que siguen abiertas. Y `python3 build.py auditar` pasa la auditoría de marca
completa; `python3 build.py retirados`, el arte de Enlata que quedó fuera de uso.

> **La regla:** si cambias un color o una medida, cámbialo en `tokens/tokens.json` y
> vuelve a correr el build. Los archivos generados llevan escrito «NO EDITAR A MANO»
> porque se sobreescriben.

Necesita `python3` con `fonttools`, `Pillow`, `pypdf` y `python-pptx`, más `rsvg-convert`,
`qrencode` y `pdfunite` (`brew install librsvg qrencode poppler`). Todo está ya instalado
en esta Mac.

---

## Estado

| | |
|---|---|
| Colores | ✅ paleta completa con roles, contrastes calculados y auditoría automática |
| Tipografía | ✅ Archivo en 5 pesos + Poppins. Todo OFL, todo empaquetable |
| Logo | ✅ isotipo, lockup, 13 comunidades × 5 variantes, reglas de construcción medidas |
| Componentes | ✅ 5 píldoras (con dato real, incluida PRESENCIAL) + banner de expositor, todo en Archivo |
| Patrones | ✅ trama de puntos y fondo, paramétricos |
| Vídeo | ✅ marca de agua y endcard 1080×1920 generados |
| Iconografía | ✅ **38 iconos** × 4 colores, con la regla de trazo del diseñador. El build comprueba que la tinta cabe en la caja |
| Plantillas por formato | ✅ 6 lienzos genéricos + **8 piezas con generador propio** (flyer 16:9, flyer vertical, certificado, webinar, carrusel, presentación, post-evento, firma) |
| Co-marca | ✅ lockup Enlata × IAvanza igualado por caja alta |
| Certificados | ✅ A4 horizontal, uno o por lote desde CSV, con folio y QR |
| Kit de webinar | ✅ 13 fondos virtuales + 3 láminas + rótulo para OBS. Isotipo idéntico en las 13 piezas (se escala por el isotipo, no por el ancho) |
| Carrusel | ✅ 5 tipos de lámina desde un guion de texto → PNG + PDF + hoja de contacto |
| Presentación | ✅ plantilla editable `.pptx` (10 láminas) + deck exacto en PDF desde guion, con **4 tipos de lámina con foto** que comprueban que el texto no tapa caras |
| Post-evento | ✅ recap en 3 lienzos, con la foto en franja y la regla de qué cifras van |
| Firma de correo | ✅ marca **Enlata**, 3 versiones + guía de instalación. ⚠️ falta subir el logo a `www.enlata.do` |
| **Auditoría de marca** | ✅ corre sola en cada pieza: **14 reglas duras** + revisión visual con Haiku. Alcanza también a las piezas que se entregan en PNG (⚠️ el CLI ya está instalado; falta un `/login` de una sola vez) |
| Fotografía | ⚠️ reglas escritas, pero son propuesta mía — falta que el equipo de la comunidad confirme |
| **Tono de voz** | ✅ **semiformal y directo** (Piero, 2-ago-2026). Reglas, prohibiciones y ejemplos en [DESIGN.md, «Tono de voz»](DESIGN.md) |
| **Estados de UI** | ❌ sin definir (sólo hace falta si tocamos web o app) |

Ver [DECISIONES.md](DECISIONES.md) para el detalle de lo cerrado, lo abierto y lo que todavía no existe.

---

Relacionado: `01 Video/iavanza-webinar/assets/` (kit del pipeline de vídeo, que en algún
momento debería apuntar aquí), `04 Marca/logo_enlata/` (la marca hermana),
y la skill `enlata-iavanza-reels`.
