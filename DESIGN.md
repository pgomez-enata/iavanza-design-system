# Sistema de diseño IAvanza — v1.2.0

> Documento normativo. Si algo aquí contradice a un archivo suelto por ahí, **manda esto**.
> Los valores salen de [`tokens/tokens.json`](tokens/tokens.json), que es la fuente de verdad.
> Todo lo demás se genera con `python3 build.py`.

---

## 0. En una frase


IAvanza se ve **azul, geométrica y directa**: un isotipo «iA» que es a la vez rayo y letra,
tipografía Archivo en toda la casa, y una trama de puntos como única textura.
No hay degradados de color, no hay sombras, no hay bordes redondeados salvo los que ya trae
el logo y el banner de expositor.

Y **habla igual que se ve**: semiformal y directo, tú y no usted, frases cortas, el beneficio
antes que la herramienta. Las reglas están en la sección [«Tono de voz»](#21-tono-de-voz).

---

---

## 1. Color


### 1.1 Los roles (usa estos, no los hex sueltos)

| Rol | Color | Para qué |
|---|---|---|
| `primario` | `#0262E5` | isotipo, iconos, fondos de énfasis, botones |
| `sobre-primario` | `#FFFFFF` | texto encima del azul |
| `texto` | `#353535` | titulares y cuerpo sobre fondo claro |
| `texto-suave` | `#3F566D` | texto secundario, pies de foto, metadatos |
| `superficie` | `#FFFFFF` | fondo por defecto |
| `superficie-clara` | `#E8EFEF` | tarjetas, bloques alternos |
| `velo` | `#F3F4F4` | marca de agua: logo o componente sobre foto/vídeo |
| `acento` | `#71DFE2` | **sólo relleno o texto sobre oscuro** |
| `borde` | `#E8EFEF` | líneas divisorias |

**Jerarquía:** el protagonista es **siempre el azul**. `acento` y `texto-suave` son de apoyo:
se usan cuando hace falta contraste o separar niveles, no para decorar. Si una pieza se
resuelve con azul + ink + blanco, se resuelve así.

> ✅ **El azul es `#0262E5`.** Cerrado por Piero el 2-ago-2026, y revierte la decisión del
> 1-ago. Gana el valor que el diseñador **declaró** en su hoja «Colores a usar» (pág. 13 de su
> .ai) sobre el que yo **medí** en el PDF del vector. Todo lo generado se recoloreó, **el
> lockup incluido**: entre los dos azules hay ΔE2000 = 6,2, o sea que se distinguen, y un
> lockup sin tocar dentro de una pieza nueva se leería como dos azules en la misma pieza.
>
> **`#0572DD` no se retira: pasa a segundo tono** y sigue en uso donde el diseñador usa los
> dos azules a la vez —la silueta del rayo (§7.1)—. Lo que cambió es cuál de los dos manda.
> De paso el contraste mejora: blanco sobre azul pasa de 4,71:1 a **5,41:1**.

### 1.2 Reglas duras

- **`#71DFE2` nunca es texto sobre blanco.** Da 1.57:1. Sobre `#353535` da 7.8:1 y ahí sí vale.
- **Nunca azul sobre ink** (`#0262E5` sobre `#353535` = 2.27:1).
- **Sobre azul, el remate va blanco → cian, no blanco → ink.** Es el mismo par de arriba
  y la mitad oscura de la barra desaparecía. Corregido en carrusel, presentación, kit de
  webinar y post-evento.
- El azul sobre blanco da **5.41:1**: pasa AA para texto normal. Para texto largo sigue siendo
  mejor `texto` (`#353535`, 12.27:1).
- **Los dos azules no se ponen uno ENCIMA de otro.** Entre ellos hay 1,15:1: el fondo de
  portada iba así y no se veía nada. Sirven para poner una forma **al lado** de otra.
- Un color de comunidad sobre fondo oscuro necesita **≥ 3:1**. La superficie contra la que
  se mide es el **ink `#353535`**, no el navy: es la más clara de las dos y por tanto el peor
  caso. Cuatro no llegan (Desarrolla, JCI, Legal, Puyadores) y tienen versión aclarada en
  `sobre_oscuro`. Otras dos —IA Human e IA Teachers, en 2.93— tampoco llegan pero **no** la
  llevan: ver la nota al pie de §1.3.

### 1.3 Las 13 comunidades

| # | Comunidad | Color | Sobre oscuro | Sobre ink | Champions |
|---|---|---|---|---|---|
| 01 | IA Design | `#CF5BE8` | — | 3.69 | — |
| 02 | IA Social | `#FF5B5C` | — | 4.03 | — |
| 03 | IA Automate | `#F2CA06` | — | 7.73 | — |
| 04 | IA Desarrolla | `#652FC1` | `#9069D2` | 1.59 | — |
| 05 | IA Datos | `#02B57E` | — | 4.62 | — |
| 06 | IA Maker | `#FB9800` | — | 5.60 | — |
| 07 | IA Finance | `#20A03F` | — | 3.60 | — |
| 08 | IA JCI | `#183170` | `#6F7EA6` | 1.00 | — |
| 09 | IA Safety | `#00BBDA` | — | 5.33 | — |
| 10 | IA Legal | `#02665C` | `#3D8A82` | 1.79 | — |
| 11 | **IA Human** | `#EF0582` | — | 2.93 | **por definir** |
| 12 | **IA Teachers** | `#CA5B0E` | — | 2.93 | **por definir** |
| 13 | Puyadores | `#0262E5` | `#2D7DE9` | 2.27 | Piero · el equipo de la comunidad |

**IA Automate es amarillo**: sobre blanco casi no se ve. Para fondo claro usa la versión
`-mono`, o ponle un fondo oscuro detrás.

**Puyadores no tiene color propio.** Su token dice `hereda_de: primario`: es el azul de la
marca, y cuando el primario cambia, cambia con él. Por eso hoy es `#0262E5` y no el
`#0572DD` con el que salió el kit del 1-ago.

#### ⚠️ Cómo se eligieron los dos colores nuevos (7-ago-2026)

Midiendo, no a ojo. El procedimiento está en
`una carpeta local`, que barre el
espacio sRGB entero y se queda con lo que cumple cuatro reglas: **ΔE2000 ≥ 19** contra las
once anteriores (el par más parecido que ya tenía la paleta —Datos y Finance— está en 11.3,
así que las nuevas no empeoran la separación mínima), **≥ 3:1 sobre blanco** para el avatar
de WhatsApp, **≥ 3:1 sobre el navy `#08182C`**, y **mismo L\* y mismo croma** que la familia
para que no desentonen. Los dos huecos más grandes de la rueda de tono eran Design (322°) →
Social (28°), de 66 grados, y Social (28°) → Maker (69°), de 41. Ahí caen las dos:

| | Color | ΔE2000 mínimo | Sobre blanco | Sobre navy | Sobre ink |
|---|---|---|---|---|---|
| IA Human | `#EF0582` | 19.7 (vs Social) | 4.19 | 4.26 | **2.93** |
| IA Teachers | `#CA5B0E` | 20.3 (vs Maker) | 4.19 | 4.26 | **2.93** |

> ⚠️ **La única regla que no cumplen es la del ink, y por 0.07.** El criterio con el que se
> eligieron fue el navy; el criterio con el que el sistema decide si una comunidad necesita
> variante `sobre_oscuro` es el ink. Con las piezas «logo fondo oscuro» ya generadas y
> repartidas en `01 Logos/11 IA Human` y `12 IA Teachers`, se dejan como están y queda
> escrito en `tokens.json → color.comunidades._pendiente_sobre_oscuro`. Si se decide
> aplicarles el criterio del ink, las aclaradas son `#F01288` y `#CB5E13` —5 % y 2 % de
> blanco, indistinguibles a ojo— y hay que regenerar y volver a repartir esas dos piezas.
> **Es decisión de Piero, no del generador.**

#### Dar de alta una comunidad

1. Añádela a `color.comunidades` en `tokens.json` (`hex`, `nombre`, `contraste_sobre_ink`
   medido, `champions`). El orden del bloque es el orden en que sale en todas partes.
2. Genera sus cuatro lockups con `03 Comunidades/_generador/lockup.py` y déjalos en
   `logo/comunidades/`. **`build.py` NO los genera**: el isotipo sí, el lockup no, porque
   el nombre va trazado con la geometría medida del vector y eso necesita `uharfbuzz`, que
   el sistema no exige. `build.py logo` avisa si falta alguno.
3. Escríbele su descriptor en `carrusel.DESCRIPTOR` (o ponle `descriptor` en su token) para
   que entre en la lámina `rejilla`.
4. `python3 build.py` — de ahí salen solos el isotipo, el fondo de Zoom, la hoja de
   contacto de los lockups y la página de referencia.

---

---

## 2. Tipografía


Una sola familia: **Archivo** (OFL, gratis). El logo ya está hecho con ella, así que todo
el sistema es coherente por construcción.

| Rol | Ejes | Archivo | Para qué |
|---|---|---|---|
| display | wght 800 · wdth 112.5 | `fuentes/Archivo-SemiExpanded-ExtraBold.ttf` | isologo, wordmark VANZA, nombres de comunidad |
| titular | wght 800 · wdth 100 | `fuentes/Archivo-ExtraBold.ttf` | titulares dentro de piezas |
| cuerpo | wght 400 · wdth 100 | `fuentes/Archivo-Regular.ttf` | rótulos, texto corrido, UI |
| subtítulos de vídeo | Poppins 600 | `fuentes/Poppins-SemiBold.ttf` | subtítulos quemados en reels |

Métricas de Archivo: `unitsPerEm 1000`, `capHeight 686`.
Para que una mayúscula mida X px: **`font-size = X / 0.686`**.

> 🚫 **Acumin Variable Concept no se usa.** Es la fuente con la que vino tipografiado el
> `.ai` del diseñador. Es de Adobe Fonts (de pago) y no se puede empaquetar en web ni en
> el pipeline de vídeo. Todo lo que venía en Acumin se re-tipografía en Archivo.

---

---

## 3. Logo


### 3.1 Construcción del lockup

- El isotipo **ya es la «iA»**. Se lee «iA DESIGN», **no** «iA IA Design».
  Nunca escribas «IA» al lado del logo.
- El nombre va **alineado abajo** con el isotipo (misma línea base, **no** centrado
  vertical). El isotipo sobresale por arriba porque es más alto que las mayúsculas.
- `font-size = 1.0759 × alto del isotipo` → la caja alta queda en `0.7393 × alto`.
  *(Verificado: 1.0759 × 0.686 = 0.7381, y lo medido en la hoja oficial es 0.7393.)*
- El texto arranca a `1.64%` del ancho del isotipo desde su borde derecho. El trazo de la
  V se solapa `2.4%` en horizontal con el isotipo: **es anidado, no colisión** (están a
  distinta altura).
- Si el nombre empieza por A, se compone con la A del isotipo:
  AUTOMATE = «iA» + «UTOMATE» → se lee **iAUTOMATE**, con una sola A.

### 3.2 Aire alrededor (clearspace)

- **Mínimo: ⅓ del alto del isotipo** en los cuatro lados.
  *(La hoja oficial mide 0.3135; redondeo hacia arriba para quedar del lado seguro.)*
- **Cómodo: 1 × el alto del isotipo.** Es lo que decía `brand.json` v0; pasa a ser la
  recomendación, no el mínimo.

### 3.3 Tamaño mínimo

- Lockup: **120 px de ancho**. Por debajo, usa sólo el isotipo.
- Isotipo solo: **48 px de ancho**.

### 3.4 Prohibido

- Deformar o cambiar proporciones · rotar · rellenar el hueco triangular de la A
- Escribir «IA» al lado del isotipo
- Poner el isotipo azul sobre fondos de bajo contraste
- Recolorear el isotipo fuera de la paleta de comunidades

> **Detalle técnico que rompe el logo si se pierde:** el path del isotipo necesita
> `fill-rule="evenodd"`. Sin eso, el hueco de la A se rellena.

---

---

## 4. Componentes


### 4.1 Píldoras

Icono a la izquierda + una o dos líneas. Sin caja de fondo. **En uso real la píldora
lleva el dato, no el rótulo genérico**: no dice «FECHA», dice «AGOSTO / 06 DE 2026».

| | |
|---|---|
| Caja alta | `0.43 × el alto del icono` |
| Aire icono → texto | `0.30 × el alto del icono` |
| Interlínea | `0.57 × el alto del icono` |
| Peso | 800 (ExtraBold) |
| Colores | icono `primario`, texto `texto` |

**La regla que hace que cuadren:** con dos líneas, el bloque de texto mide exactamente
lo mismo de alto que el icono. Con una sola línea, el texto va centrado sobre el icono.

Las que hay hechas, en tres colores cada una (azul · blanco · velo):

```
pildora-fecha                 AGOSTO / 06 DE 2026
pildora-hora                  7:00 P. M.
pildora-modalidad-online      MODALIDAD / ONLINE
pildora-modalidad-presencial  MODALIDAD / PRESENCIAL
pildora-lugar                 LUGAR / NOMBRE DEL SITIO
```

Para cambiar el dato: edita `tokens.json → componentes.pildora.contenido` y corre
`python3 build.py componentes`.

### 4.2 Banner de expositor

Bandera con pestaña. Dos variantes: **claro** (pestaña azul, cuerpo `#F3F4F4`, texto ink)
y **azul** (pestaña ink, cuerpo azul, texto blanco).

| Línea | Caja alta | Línea base Y | X | Peso |
|---|---|---|---|---|
| rol (`EXPOSITOR`) | 56.75 | 120.33 | 279.90 | 700 + tracking 0.055 em |
| nombre | 110.02 | 387.55 | 212.60 | 800 |
| puesto | 72.75 | 550.61 | 212.60 | 400 |

*(en el viewBox nativo de 1507.07 × 635.807)*

Para uno con nombre real:

```bash
python3 flyer.py banner "BILLY ROMERO" "CEO Cenntro Electric"
```

#### ⚠️ El texto se ajusta a la placa, y la placa no da para mucho

La placa es una forma **fija** del vector del diseñador: no crece con el nombre. A caja alta
nominal caben unos **13 caracteres** en el nombre, y ni el propio texto de muestra los cumplía
— «NOMBRE APELLIDO» se salía 392 unidades. El componente que se publicaba decía **«NOMBRE
APELL»**, cortado a media palabra, porque rsvg recorta al viewport; y el rótulo de OBS, que va
con `overflow="visible"`, derramaba las últimas letras sobre el vídeo en tinta oscura
(`#353535` sobre negro = 1,71:1). «BILLY ROMERO» entra por 24 unidades: por eso el ejemplo
documentado no lo destapó.

Ahora `Banner` mide cada línea contra el borde real de la placa a la altura de esa línea
(la forma va inclinada, así que no es el mismo para las tres: 909.04 · 1493.07 · 1467.07) y le
exige las **131 unidades** de aire que el diseñador dejó a la derecha de su propio «EXPOSITOR».
Si no cabe, **encoge siempre** —derramar tinta sobre vídeo en directo es peor que un nombre
pequeño— y avisa por consola cuando baja del 62%, que es donde empieza a costar a tamaño de
emisión. Nombres como `ESPERANZA DE LOS REMEDIOS BURGOS` piden 2,1× de lo que entra: hay que acortarlos
a mano.

### 4.3 ⚠️ Por qué el texto va convertido a trazo

El `.ai` del diseñador venía en **Acumin**, que es de pago. Al re-tipografiar en Archivo
había tres caminos y sólo uno funciona:

| | Resultado |
|---|---|
| `<text font-family="Archivo">` | Sólo se ve bien si Archivo está instalada. En la Mac de Piero **no lo está**, así que caía en Helvetica. |
| `@font-face` con la fuente en base64 dentro del SVG | **No funciona.** Probado con rsvg el 1-ago-2026: lo ignora y cae a Helvetica igual. |
| **Texto convertido a trazo** ✅ | Se ve idéntico en cualquier máquina, no depende de nada. Es lo mismo que hace el diseñador al exportar de Illustrator. |

Por eso `texto.py` convierte el texto a paths, **con el kerning real de la fuente**
(24.366 pares leídos del GPOS de Archivo). Los pares como «RO», «AV» o «LL» quedan como
los pensó el tipógrafo.

El precio: el texto de un SVG generado ya no se puede editar como texto. Se vuelve a
generar y ya.

---

---

## 5. Patrones


### 5.1 Trama de puntos

Rejilla **rectangular** (no cuadrada) con degradado de opacidad de izquierda a derecha.

| | |
|---|---|
| Punto Ø | 35.7 |
| Paso X | 100 |
| Paso Y | 112.9 |
| Color | `primario` |
| Opacidad | 0.674 a la izquierda → 1.0 a la derecha |

Medido en el original: Ø 159.8 px, paso X 447.2, paso Y 504.9, 13 columnas × 8 filas.
La versión de este repo es paramétrica (`<pattern>`, 915 bytes en vez de 137 KB): escálala
o recórtala como quieras.

### 5.2 Fondo de portada

Isotipo gigante recortado a sangre + trama de puntos en una esquina.
`patrones/fondo-isotipo-9x16.svg` (y su PNG a 1080 × 1920). El isotipo va en **blanco al
8,5 %**: el diseñador lo dibujó en dos tonos de azul, uno encima de otro, y entre ellos hay
1,15:1 — no se veía nada.

---

---

## 6. Iconografía


**38 iconos** de trazo, dibujados con la misma regla que los tres del diseñador.

| | |
|---|---|
| Caja | 100 × 100 |
| Área de dibujo | de 10 a 90 (80 unidades) |
| Tinta permitida | de **6.9 a 93.1** — el trazo va centrado, así que sobresale medio grosor |
| Grosor de trazo | **6.2** = `0.077 × 80` |
| Remates y uniones | redondeados |
| Relleno | ninguno — todo es trazo |
| Color | `primario` (hay versión en ink, blanco y velo) |

```
evento      fecha · hora · duracion · modalidad · lugar · presencial · virtual
gente       personas · comunidad · ponente · cupo
inscripción inscripcion · gratis · enlace · certificado · check · descarga
contenido   ia · datos · automatizar · idea · objetivo · temario · pregunta
            grabacion · en-vivo · nivel · estrella · aviso
canales     whatsapp · linkedin · instagram · youtube · web · telefono · correo · chat
navegación  flecha
```

Cada uno viene en cuatro colores: `nombre.svg` (azul), `-ink`, `-blanco`, `-velo`.
Hoja de contacto en `iconos/_contacto-iconos.png`.

**⚠️ Los cuatro de plataforma son marca ajena.** `whatsapp`, `linkedin`, `instagram` y
`youtube` están dibujados con nuestra regla de trazo para que una fila de iconos —un pie de
pieza, una firma— no mezcle estilos. Donde la plataforma exija su glifo oficial (una insignia
«Síguenos en», un botón suyo) va el glifo oficial, no éste.

**Lo que NO está, y por qué** (decidido el 2-ago-2026, cuando Piero pidió los que faltaban):

| | |
|---|---|
| micrófono | ya está `ponente`, que **es** un micrófono |
| trofeo | ya está `certificado`, que es una medalla |
| portátil suelto | se pisa con `modalidad`, que es un portátil con un play |
| flechas ↑ ↓ ← | se giran: `transform="rotate(90 50 50)"` sobre `flecha` |
| cerrar · buscar · menú · más | ninguna pieza del sistema es una interfaz |

**El build mide la caja.** `python3 build.py iconos` renderiza cada icono y comprueba que su
tinta cabe entre 6.9 y 93.1. Así se pillaron cinco que se salían —`en-vivo` llegaba a 3 y a
96,8— y que por eso se veían más grandes que sus vecinos en la misma fila. Eso no se nota
mirando un icono solo; se nota en una fila.

**Para añadir uno nuevo:** mete el trazo en el diccionario `ICONOS` de `build.py` y corre
`python3 build.py iconos`. Se generan las cuatro variantes solas.

> No dibujes los logos de WhatsApp, Instagram, LinkedIn o YouTube. Usa los oficiales de
> cada plataforma: dibujarlos a mano viola sus normas de marca.

---

---

## 7. Formatos y rejilla


| Formato | Lienzo | Margen | Logo | Dónde va el logo |
|---|---|---|---|---|
| Post cuadrado | 1080 × 1080 | 72 | 238 px | abajo izquierda |
| Post retrato | 1080 × 1350 | 72 | 238 px | abajo izquierda |
| Historia / reel | 1080 × 1920 | 72 | 238 px | arriba centrado |
| Portada LinkedIn | 1584 × 396 | 104 / 56 | 253 px | izquierda, centrado |
| Miniatura YouTube | 1280 × 720 | 88 | 205 px | abajo izquierda |
| Vista previa de enlace | 1200 × 630 | 80 | 192 px | abajo izquierda |
| **Flyer de evento** | **1920 × 1080** | **128 / 96** | **480 px** | **arriba izquierda** |

**Las reglas detrás de la tabla:**
- Margen = **6.7% del ancho**, redondeado a múltiplo de 8.
- En lienzos más anchos que 2:1, el margen vertical baja a **14% del alto**.
- El lockup ocupa **22% del ancho** (16% en apaisados) y nunca baja de 120 px.
- La trama de puntos entra por la esquina superior derecha, ocupando el 38% del ancho.

**Avisos por plataforma:**
- **LinkedIn**: la portada se recorta por los lados en móvil. Lo importante va en el tercio central.
- **YouTube**: la esquina inferior derecha la tapa el reloj de duración. No pongas nada ahí.
- **Historia**: respeta la zona segura de **269 px arriba y 400 px abajo** — la banda que tapa la
  interfaz. Es un solo número para todo el sistema y vive en `tokens.zona_segura`; ver la sección
  «Zona segura».

Cada formato trae tres archivos en `plantillas/`: `--claro`, `--azul` y `--guias`
(esta última muestra márgenes, caja del logo y zonas seguras; **no se publica**).

### 7.1 El flyer de evento — la composición que usan hoy

Es la pieza más completa del sistema y tiene su propio generador. Anatomía:

```
┌────────────────────────────────┬──────────────────────────┐
│ logo (480 px, y=96)            │  SILUETA DEL RAYO          │
│                                │  · el rayo del isotipo,    │
│ EL ARRANQUE EN AZUL:           │    gigante y a sangre      │
│ EL RESTO EN INK, hasta         │  · el azul de marca detrás │
│ donde haga falta               │    con la trama de puntos  │
│ ▬▬▬▬▬  (regla azul)            │  · foto del ponente encima │
│                                │    y SIN recortar          │
│ Bajada en ink, una o dos       │                            │
│ líneas                         │                            │
│                                │        ┌─────────────┐     │
│ 📅 AGOSTO   🕐 7:00   💻 MODAL. │        │ EXPOSITOR   │     │
│    06 DE 26     P. M.   ONLINE │        │ BILLY ROMERO│     │
│                                │        │ CEO Cenntro │     │
│ [ENLATA.] [aliado]             │        └─────────────┘     │
├────────────────────────────────┴──────────────────────────┤
│ barra azul 0→49%            │ barra ink 49→100%            │
└────────────────────────────────────────────────────────────┘
```

**La forma azul es el RAYO del isotipo**, gigante y sangrando por arriba y por la derecha: la
misma silueta que el diseñador dibujó en la página 14 de su .ai y usó en las tarjetas del IA Lab.
Se coloca con `piezas.silueta_rayo(W, H, alto=1.320, derecha=1.031, arriba=-0.0926)`, tres
números en fracciones del lienzo. Lleva **dos tonos**: el campo grande —el rayo— en el segundo
tono (`azul-vector`, `#0572DD`) y el bloque de detrás en el azul de la marca (`#0262E5`), con la
trama de puntos encima.

> ⚠️ **Los dos tonos se invirtieron el 13-ago-2026** (Piero). Del 2 al 13-ago el campo grande
> llevaba el azul de la marca. Se midieron los cuatro artes limpios de el diseñador y en los cuatro
> `#0262E5` tiene su centroide arriba a la derecha (x≈0,90 del lienzo) y `#0572DD` al centro
> (x≈0,55): la masa grande es el segundo tono. **El azul de la marca no cambia** —sigue siendo
> `#0262E5`, cerrado el 2-ago—; lo que se decidió es a qué capa va cada uno. Se arregla en un
> solo sitio, los defaults de `piezas.silueta_rayo`, porque ninguna pieza pasa el color a mano.

> ⚠️ Hasta el 2-ago-2026 esto era **una curva en S que me inventé**. No era una forma de la
> marca. El ajuste de la silueta contra la tarjeta real da **1,2 px** de error medio, así que lo
> que sale ahora es la forma del diseñador, no una aproximación.

**El titular es de dos colores: el arranque EN AZUL y el resto en ink.** `--antetitulo` es el
arranque y `--titulo` el resto. Aquí el arranque ocupa su propia línea y el título va debajo —esa
distribución es la del flyer de Cenntro y está aprobada—, mientras que en los verticales los dos
colores van seguidos dentro de la misma frase. La **regla de color es la misma en los dos**: se
entra por el azul.

> ⚠️ Hasta el 2-ago-2026 este flyer lo hacía al revés (antetítulo en ink, título en azul) y era
> la única inconsistencia declarada del sistema. Piero la cerró el 2-ago-2026: **el antetítulo en
> azul primero, en los dos formatos**.

La foto va **encima de la silueta y sin recortar**: en las piezas del diseñador el cuerpo se
sale de la forma, y un canto recto le cortaba el brazo en seco. Lo que sí vigila el generador es
que la figura no llegue a la columna de texto, y lo dice si llega.

**Dos cosas se ajustan solas** para que un texto largo no rompa la pieza:
- Si el título no cabe, el generador **baja la caja alta** de 36 hasta 24 hasta que el
  bloque (título + regla + bajada) deja de chocar con las píldoras.
- Si las píldoras no caben a lo ancho, **encogen todas por igual** (mínimo 40 de icono).

Cómo se hace uno:

```bash
python3 flyer.py --antetitulo "ÚLTIMA MILLA INTELIGENTE:" --titulo "Emprender con movilidad eléctrica y modelos de negocio sostenibles" --bajada "El futuro del transporte como oportunidad de negocio" --fecha "AGOSTO|06 DE 2026" --hora "7:00 P. M." --modalidad online --expositor "BILLY ROMERO" --puesto "CEO Cenntro Electric" --foto una carpeta local
```

La foto va **empotrada** en el SVG, así que el archivo se puede mandar solo.
Los saltos de línea se fuerzan con « | ».

### 7.2 El mismo flyer en vertical

La misma pieza en formato alto, y su composición **está medida sobre las tarjetas del IA Lab en
Finanzas** (`04 Marca/linkedin_ia_lab_finanzas/artes/`), que son las piezas reales de IAvanza.

```bash
python3 flyer_vertical.py --formato retrato --antetitulo "GOBERNANZA CORPORATIVA" --titulo "y nivelación en inteligencia artificial" --bajada "Marcos de gobernanza y fundamentos de IA para finanzas" --fecha "AGOSTO|10 DE 2026" --hora "6:00 P. M. A|8:00 P. M." --modalidad online --expositor "PIERO GÓMEZ" --puesto "Facilitador en IA aplicada" --foto ~/piero-recortado.png --png
```

Tres lienzos: **historia** 1080×1920 · **retrato** 1080×1350 · **cuadrado** 1080×1080.

> ⚠️ **Esos tres nombres NO son los lienzos genéricos** `historia` / `post-retrato` /
> `post-cuadrado` de la tabla de formatos. Aquéllos son lienzos en blanco, con sus plantillas
> `--claro/--azul/--guias`; éstos son variantes de **una pieza** con anatomía propia. Conviven a
> propósito, y por eso el token se llama `flyer-vertical` y no reutiliza los otros.

| | |
|---|---|
| Columna izquierda | logo (0.361 del ancho) · titular · regla azul · bajada · filas de datos · wordmark de Enlata al pie |
| Titular | **un solo párrafo de dos colores**: `--antetitulo` arranca en azul y `--titulo` sigue en ink, en la misma frase y con el mismo cuerpo |
| Datos | **una fila por dato**: icono + dos líneas, sin píldora de fondo |
| Silueta | el rayo en `azul-vector`, sangrando arriba y a la derecha, con el azul de marca detrás y la trama |
| Foto | encima de la silueta, sin recortar |
| Banner | abajo a la derecha, solapando la foto |
| Remate | **sí lleva** barra azul/ink al pie, como el 16:9 y como la tarjeta |

> ⚠️ **Lo que había antes no era esto.** El panel azul iba abajo, con la curva del sistema girada
> un cuarto de vuelta, y las píldoras en rejilla de dos columnas. A Piero no le gustaba, y tenía
> razón: esa forma no existe en la marca y ninguna pieza real se parecía a eso.

**Lo que hay que saber para usarlo bien:**

- **El titular es una frase, no dos bloques.** El color arranca en azul y sigue en ink —la misma
  regla que el 16:9—, pero aquí los dos colores van seguidos dentro de la misma oración, sin salto
  y con el mismo cuerpo, porque así lo escribe el diseñador en la tarjeta. En el 16:9 el arranque
  se queda en su propia línea.
- **El corte de línea cae donde cambia el color**, si eso no cuesta un renglón más: «GOBERNANZA
  CORPORATIVA» arriba y «y nivelación en inteligencia artificial» debajo, como en la tarjeta.
  Luego se **equilibra lo que queda libre** —estrechando la caja y quedándose con el reparto más
  parejo—, así que no quedan palabras solas al final. Con **« | »** fuerzas el corte a mano.
  ⚠️ Aquí no vale el criterio de `equilibrar()` («que la última línea lleve más palabras»): ese es
  para texto centrado, y aquí deja la primera línea corta y parte la frase azul en dos.
- **El plano de la foto sale de la tarjeta**: cabeza 0.21 del alto, **eje en el 70 % del ancho** y
  coronilla al 10,6 %. El eje importa más de lo que parece: puesto al 59 % —que fue mi primera
  estimación a ojo— la cara se come el titular.
- **El texto no tapa caras, y se comprueba franja por franja.** El generador mide el canto
  izquierdo de la figura a cada altura y lo compara con cada línea de texto: el titular **puede**
  convivir con la cabeza, que está arriba y a la derecha, y son los hombros los que no deben
  tocarlo. Si hay choque, corre la foto a la derecha lo justo y lo dice; si no puede sin pegar la
  cara al borde (82 % del ancho), avisa y no la mueve.
- **En `historia` el contenido vive entre 269 y 1520 px**, o sea 1251 px de banda útil. Las medidas
  de cuerpo también salen de esa banda, no del lienzo: si salieran del lienzo, el texto vendría
  dimensionado para 1920 px dentro de un hueco de 1251. La silueta y la barra sí sangran bajo la
  interfaz, porque son color.
  > Hasta el 7-ago-2026 esto decía 1620 px, porque el generador reservaba 300 abajo mientras la
  > auditoría exigía 400. Medido: el contenido más bajo caía en y=1521, **un píxel dentro** de la
  > banda prohibida. Con el número unificado hay 91 px de margen. Se perdió la coincidencia
  > 1351 = alto de `retrato`, que era bonita pero no era una razón.
- **El banner va más grande que en la tarjeta** (0.556 del ancho contra 0.289). A su tamaño el
  rótulo «EXPOSITOR» sale a 4,5 pt en un teléfono.
- **La cabeza nunca sube al titular.** El suelo de la coronilla es la **línea de base del último
  renglón del titular**: retrato 27,8 % · cuadrado 26,0 % · historia 30,4 % con un titular de
  dos-tres renglones. Es un suelo, no un valor: si la regla del busto baja más la figura, manda
  esa. Lo cerró Piero el 13-ago-2026 sobre dos piezas concretas, y el número sale de ellas — ver
  DECISIONES.md nº 13. ⚠️ Depende del largo del titular: reescribirlo mueve el plano de la foto.
- **`--coronilla` es lo que arregla un headshot**, y va junto con `--cabeza`. Los planos por
  defecto (coronilla 0.106 en retrato, 0.120 en cuadrado, 0.300 en historia) salen de la
  tarjeta, donde la figura es de medio cuerpo y llega al pie. Con un **retrato corporativo
  cortado al pecho** esos valores dejan la figura arriba y **entre el 45 % y el 55 % del alto
  vacío por debajo del canto recto** de la foto. La salida no es subir `--cabeza` a secas: a
  esa altura la columna de texto es ancha, la figura choca con el titular y el generador la
  corre hasta sacarla por el borde derecho.
  **Se baja la coronilla.** Por debajo del titular la columna es solo la fila de datos, así que
  cabe más grande; y el canto recto acaba **detrás de la pastilla del expositor**, que se dibuja
  encima de la foto. El defecto desaparece sin retocar la foto.
  > **Desde el 13-ago-2026 lo hace el generador solo** en los verticales: detecta la foto de
  > busto y calcula la coronilla que esconde el canto, contra la **placa ancha** del banner
  > —no contra su techo, que es sólo la pestaña— y comprobando que la barbilla no cruce el
  > rótulo. Antes había que dar el número a mano y no se adivina: con la foto del caso 1 salen
  > 0,483 · 0,407 · 0,428 en retrato · cuadrado · historia. Se sigue pudiendo forzar con
  > `--coronilla`, que manda sobre el cálculo.
  > **Si no hay banner** no hay nada detrás de lo que esconderlo, y entonces entra el
  > `--fundido`: el canto se disuelve en el azul con el mismo degradado de la trama.
  > **Cinco casos de foto medidos y documentados**, con las quince piezas para verlos, en
  > `04 Marca/casos-de-foto/CASOS.md`: busto · plano medio ⭐ · brazo extendido · mano junto a
  > la cara · recorte sucio. El rango bueno es **3-3,5 alturas de cabeza de alto y menos de 2,2
  > de ancho**.
  > Medido el 10-ago-2026 con el headshot del caso 1 (silueta 705×747, cabeza 453 px),
  > 635 combinaciones de `cabeza × centro × coronilla` filtradas por las reglas duras. Resultado
  > en las cuatro piezas del taller de Puyadores: cabeza +13 % a +42 %, vacío de abajo del 46-55 %
  > al 14-30 %, desborde lateral 0 px, y el canto recto escondido en las cuatro.
  > ⚠️ El filtro que **no** hace el generador y hay que comprobar a mano: el banner se dibuja
  > encima de la foto, así que al bajar la figura hay que verificar que la **cara** no acabe
  > debajo del banner. Es la regla de que el texto no tapa rostros, y aquí el orden de dibujado
  > la puede romper en silencio.

---

---

### El flyer de evento sin foto del ponente

Hay eventos que no tienen retrato del ponente cuando toca publicar. **El hueco no se deja
vacío: se rellena con contenido.** La técnica es la de rehacer la jerarquía con tipografía y
con información en vez de dejar el sitio donde iba la cara — el panel derecho pasa a ser lo que
se vende, no un espacio muerto.

```bash
python3 flyer.py --sin-foto \
  --punto "web:Publica una web|con URL real" \
  --punto "chat:Un asistente en|WhatsApp y Telegram" \
  --antetitulo "LUNES DE PUYADORES:" --titulo "Tu primera computadora con IA" …
```

**`--sin-foto` es obligatorio y no es cosmético.** Sin él, un flyer sin `--foto` sale con el
rótulo «FOTO DEL PONENTE AQUÍ / PNG con fondo transparente» impreso en el panel: es andamio de
diseño, y sigue ahí a propósito para que nadie publique un hueco por descuido. El flag es el
que dice «este evento va sin retrato», y también el que enciende los `--punto`.

| | |
|---|---|
| **16:9** | los puntos van **en el panel azul**, icono y texto en blanco, desde `x=1240` |
| **Vertical** | van como **filas más, debajo de los datos** — en vertical no hay panel, y el hueco cae ahí |
| Icono | la variante `-blanco` en 16:9 (sobre azul) y la de color en vertical (sobre la columna blanca) |
| Peso | **BOLD, no XBOLD**: el dato del evento tiene que seguir pesando más que el beneficio |
| Cuántos | **4 en 16:9 · 2 en vertical** |

**El límite de 2 en vertical está medido**, no elegido: con 3 puntos y 3 filas de datos, el
título baja a 10-12 px de caja alta —ilegible en un teléfono— y el bloque de texto sigue sin
caber por 123-135 px en los tres formatos. El 16:9 aguanta 4 porque allí los puntos van en la
columna de al lado y no le quitan alto al titular. Pasar más de la cuenta no rompe la pieza: el
generador recorta y **dice en voz alta cuáles dejó fuera**.

**Los verticales suelen pedir su propio texto, más corto.** Es la misma razón por la que en
vertical tampoco va la bajada: el asta del rayo estrecha la columna hacia el pie. «Un asistente
en WhatsApp y Telegram» cabe en el panel del 16:9 y se monta sobre el azul en retrato.

**El cuerpo del texto se ajusta solo, y es común a todos los puntos.** Se busca el mayor tamaño
con el que *todos* caben en dos líneas. Recortar líneas sueltas —lo que hacía la primera
versión— tiraba la mitad del punto y la pieza parecía correcta.

---

### 7.3 Zona segura — el número que la interfaz te tapa

**Un solo número, en un solo sitio: `tokens.zona_segura`.** En 1080×1920 la interfaz de la
plataforma tapa **269 px arriba y 400 px abajo**, así que el CONTENIDO —texto, logos, iconos,
banners, caras— sólo puede vivir entre `y=269` y `y=1520`. El COLOR sí puede sangrar por debajo:
la silueta, los fondos y la barra de remate llegan al borde a propósito.

De dónde salen los números: es el **peor caso de cada borde** entre la interfaz de Instagram
Stories (14 % del alto = 269 arriba) y los estados de WhatsApp (hasta 400 abajo). Se toma el peor
caso de cada borde y no el de una plataforma, porque la misma historia se sube a las dos.

**El nombre engaña, y ya costó dos fallos: `seguro_arriba` es la banda que la interfaz TAPA, no un
sitio donde colocar cosas.** Leído al revés, se pone el logo justo donde no se ve. Pasó dos veces:

- `postevento.py` centraba el logo dentro de la banda → con `--comarca` y foto, el lockup
  Enlata × IAvanza caía en y≈100.
- `build.py overlays` centraba la marca de agua igual → quedaba bajo el avatar de la cuenta.

Hasta el 7-ago-2026 el número estaba declarado en **cinco sitios con tres valores**
(`formatos.historia` 260/320 · `video` 260/320 · `flyer_vertical.py` 269/300 · `postevento.py`
269/400 · `auditoria.py` 269/400 cableado), y **el generador era más permisivo que el auditor**:
el flyer de historia dejaba contenido hasta y=1620 y acabó con el punto magenta de ENLATA en
y=1521, un píxel dentro de la banda que su propia auditoría prohíbe. Se unificó en el más
estricto —el que ya exigía la auditoría—, así nada de lo que pasaba empezó a fallar.

## 8. Certificado de participación


A4 horizontal (841.89 × 595.28 pt, en puntos porque es lo que espera una imprenta).
Tiene generador propio: **funciona por lote desde un CSV**, que es lo que hace falta
después de un webinar con 60 asistentes.

**El orden de lectura, de arriba abajo:** logo · folio · «CERTIFICADO DE PARTICIPACIÓN» ·
«Se otorga a» · **NOMBRE** · «por su participación en» · evento en azul · píldoras de
fecha/duración/modalidad · firmas · co-marca · QR.

| | |
|---|---|
| Nombre | caja alta 40, y **baja hasta 22 si es largo**. Es lo más grande de la pieza |
| Evento | caja alta 17, en azul, hasta 3 líneas |
| Firmas | hasta 3, ancho 210 cada una. Con QR, el grupo se corre 58 px a la izquierda |
| Folio | arriba a la derecha, SHA-256 de nombre+evento truncado a `IA-XXXX-XXXX` |

**El folio es estable:** el mismo nombre en el mismo evento da siempre el mismo código.
No es criptográfico — sirve para buscar en la lista de asistencia y para que dos
certificados no se confundan.

Uno solo:

```bash
python3 certificado.py --nombre "el diseñador Pérez" --evento "Última milla inteligente" --fecha "6 de agosto de 2026" --horas 2 --modalidad online --firma "Piero Gómez|Director Ejecutivo, Fundación Enlata" --firma "Billy Romero|CEO, Cenntro Electric" --qr "https://chat.whatsapp.com/..." --pdf
```

Por lote — el CSV sólo necesita una columna `nombre` (acepta `nombres`, `name`,
`participante`), y **quita los duplicados solo**:

```bash
python3 certificado.py --lote asistentes.csv --evento "Última milla inteligente" --fecha "6 de agosto de 2026" --horas 2 --modalidad online --pdf --unido
```

`--unido` deja además un solo PDF con todos, para archivar o mandar a imprimir.

---

---

## 9. Kit de webinar (Zoom · Meet · Teams)


**Siempre en PNG.** Ninguna de las tres plataformas acepta SVG para el fondo virtual.

### 9.1 Fondos virtuales

> ⚠️ **El centro va limpio a propósito: ahí se pone la persona.** Todo lo de marca vive
> en los bordes. Un fondo con cosas en el medio queda tapado por la cara y por el pecho.

Logo arriba a la izquierda, trama de puntos en dos esquinas, el rayo muy tenue a la derecha,
barra inferior de 44 px.

> ⚠️ **El lockup se escala por el ISOTIPO, no por el ancho.** Los 13 lockups de comunidad
> comparten alto de viewBox (101.29) pero su ancho va de 346 unidades en `JCI` a 943 en
> `DESARROLLA`. Puestos todos a un ancho fijo de 380 px, el isotipo salía entre **40 px**
> (desarrolla) y **109 px** (jci): 2,7× de diferencia en el único elemento de la marca que no
> debe cambiar nunca, y entre piezas hermanas que se usan en la misma serie de webinars. Ahora
> `zoom.py` pide un isotipo de **70 px** —el que ya da el lockup madre a 380 px, así que la
> pieza base no cambia— y lo que varía es el ancho (242 px en jci, 660 px en desarrolla).
> La cuenta la hace `piezas.alto_para_isotipo()`, midiendo el primer hijo del SVG.

**Ojo con la esquina de abajo a la izquierda:** ahí Zoom dibuja el nombre del participante y el
icono de micrófono. Sólo caen encima la trama de puntos y la mitad de color de la barra, que son
decorativos — el logo está arriba y el centro limpio. Es correcto por diseño, pero si algún día
se le mete información a esa esquina, Zoom la tapa.

- `zoom/fondo-claro.png` — el de todos los días
- `zoom/fondo-azul.png` — para cuando el resto de la sala está en claro
- `zoom/fondo-<comunidad>.png` — uno por cada una de las 13, con su lockup y su color.
  Es lo que usan los champions.

```bash
python3 zoom.py fondos
```

**Cómo se pone en Zoom:** ajustes (la rueda, arriba a la derecha) → «Fondo y efectos» →
«Fondos virtuales» → el «+» → «Agregar imagen» → elige el PNG. Marca «Tengo una pantalla
verde» sólo si de verdad tienes una detrás.

### 9.2 Láminas de pantalla

Para compartir pantalla en los momentos muertos. Fondo azul, titular centrado con caja
alta 86 que baja a 62 si no cabe.

| Lámina | Dice | Cuándo |
|---|---|---|
| `comenzamos` | COMENZAMOS EN BREVE + título del evento + fecha y hora | Los 5 minutos de antes |
| `preguntas` | ¿TIENES UNA PREGUNTA? + icono de chat | Al abrir el turno de preguntas |
| `gracias` | ¡GRACIAS POR ACOMPAÑARNOS! + QR del grupo | Al cerrar |

```bash
python3 zoom.py laminas --titulo "Última milla inteligente" --fecha "6 de agosto" --hora "7:00 P. M." --qr "https://chat.whatsapp.com/..."
```

### 9.3 Rótulo del ponente para OBS

PNG 1920×1080 **con transparencia**: sólo el banner, abajo a la izquierda, ancho 620.
Se pone como capa encima del vídeo en OBS, Ecamm o StreamYard.

```bash
python3 zoom.py overlay --expositor "BILLY ROMERO" --puesto "CEO Cenntro Electric"
```

---

---

## 10. El guion — el contenido se escribe, no se maqueta

El carrusel y la presentación no se maquetan a mano: se escriben. El contenido va en un
archivo de texto normal (TextEdit sirve) y el diseño lo pone la máquina. Así el que
escribe no pelea con la caja de texto, y la pieza sale siempre con la misma métrica.

Una lámina empieza con `:: tipo` y debajo van pares `clave: valor`:

```
# Las líneas que empiezan con almohadilla son notas: no salen en la pieza.

:: portada
antetitulo: FINANZAS PARA EMPRENDER
titulo: Cinco errores al pedir un préstamo
bajada: Lo que salió en el webinar del 6 de agosto

:: texto
numero: 01
titulo: Confundir ventas con caja
cuerpo: Vender mucho y cobrar a noventa días te deja sin dinero para la nómina.
- Ponle fecha de cobro a cada factura
- Cobra antes de crecer

:: cita
cita: El crédito no es dinero gratis: es dinero con fecha.
autor: Nombre Apellido, Cargo
```

**Las cuatro reglas:**
- Un valor puede seguir en la línea de abajo, si esa línea no empieza por `clave:` ni por `-`.
- Las líneas que empiezan con `- ` son la lista de esa lámina.
- ` | ` dentro de un texto fuerza un salto de línea donde tú quieras.
- Si el generador no conoce el tipo de una lámina, lo avisa y la salta. No rompe nada.

| Tipo | Carrusel | Presentación | Lleva |
|---|---|---|---|
| `portada` | ✅ | ✅ | antetitulo · titulo · bajada · (autor · fecha) |
| `texto` | ✅ | ✅ | numero · titulo · cuerpo · lista |
| `dato` | ✅ | ✅ | numero · titulo · cuerpo |
| `cita` | ✅ | ✅ | cita · autor |
| `rejilla` | ✅ | — | titulo · cuerpo · *(las comunidades las pone tokens.json)* |
| `cierre` | ✅ | ✅ | titulo · cuerpo · cta · qr |
| `seccion` | — | ✅ | numero · titulo · cuerpo |
| `dos-columnas` | — | ✅ | titulo · rotulo_izq · izquierda · rotulo_der · derecha |

Para arrancar, cópiate el ejemplo:

```bash
python3 carrusel.py --plantilla-guion > mi-carrusel.txt
```

---

## 11. Carrusel — 1080 × 1350

El retrato es el formato que más pantalla ocupa en el feed, así que el carrusel va en
1080 × 1350, una imagen por lámina.

**Lo que llevan todas:** fondo (blanco o azul) · el rayo del isotipo enorme y tenue
saliéndose por abajo a la derecha · trama de puntos en dos esquinas · lockup abajo a la
izquierda (220 px) · contador `03/06` abajo a la derecha · la barra partida de 28 px.

**Los seis tipos, y qué hace cada uno:**

| Lámina | Fondo | Para qué |
|---|---|---|
| `portada` | azul | El gancho. Sólo el titular, y «DESLIZA →» abajo a la derecha |
| `texto` | blanco | El contenido. Con `numero`, sale una chapa azul arriba |
| `dato` | azul | Una sola cifra a todo lo ancho. Es la lámina que se comparte en captura |
| `cita` | blanco | Una frase, con la comilla de apertura del tamaño de un titular |
| `rejilla` | blanco | Las comunidades de un vistazo, cada una con su color y su descriptor |
| `cierre` | azul | Qué quieres que haga el que llegó hasta el final. Admite QR |

### 11.1 La lámina `rejilla`

Es la única que **no lleva contenido propio**: se dibuja desde `color.comunidades` de
`tokens.json`, en dos columnas, con la pastilla del color de cada una y la «iA» en blanco
encima. Del guion sólo salen el `titulo` y el `cuerpo`. Dar de alta una comunidad en los
tokens la mete aquí sin tocar código (§1.3).

```
:: rejilla
titulo: Trece comunidades
cuerpo: Entra a las que te sirvan. Puedes estar en las que quieras, y salir de las que no.
```

- **El descriptor es lo que la hace útil.** Con sólo el nombre, «IA Maker» o «IA Social» no
  le dicen nada a quien llega de fuera. Los descriptores viven en `carrusel.DESCRIPTOR`
  porque son contenido editorial, no dato de marca; una comunidad puede pisar el suyo
  poniendo `descriptor` en su token.
- **Un solo cuerpo de letra para todas**, el que deje caber el nombre más ancho. Calculando
  el tamaño ficha por ficha, «IA Desarrolla» salía más pequeña que «IA Maker» y la columna
  se leía descuadrada.
- **Sin enlaces.** En una imagen no se tocan: el enlace de cada grupo va en el pie del post.
- Nació fuera del sistema, en `04 Redes/_generador/redes.py`, mientras IA Human e IA
  Teachers no estaban en los tokens y hacían fallar la regla dura `color`. Subió aquí el
  7-ago-2026, comprobando que el SVG sale **byte a byte idéntico** al ya publicado.

**Tres decisiones de maquetación que no son gratuitas:**

- **La portada se pega abajo**, no al centro: el titular cae donde el ojo entra en el feed.
- **Las láminas de contenido se pegan arriba**, todas a la misma altura. Si se centraran,
  el título saltaría de sitio al pasar de una a otra y el carrusel se leería a saltos.
- **`dato`, `cita` y `cierre` van centradas**, porque son de una sola idea.

Si un texto no cabe, el bloque **entero** se encoge por igual (hasta el 52%) antes que
recortarse. Y en los textos centrados el reparto de líneas se equilibra, para que la
última no quede con una palabra sola.

```bash
python3 carrusel.py --guion mi-carrusel.txt --nombre finanzas --pdf
```

**Qué se sube dónde** — esto importa, porque cada red quiere una cosa distinta:

| Red | Qué se sube |
|---|---|
| Instagram, Facebook | los **PNG** en orden, todos de una vez |
| LinkedIn | el **PDF**, como «documento». Sale con las flechas de pasar página |
| WhatsApp | el **PDF**. Las imágenes sueltas se pierden en el hilo |

Antes de publicar, mira `_contacto.png`: son todas las láminas en una hoja, y ahí se ve
de un golpe si el orden tiene sentido.

---

## 12. Presentación 16:9

Un deck se edita mil veces, así que hay **dos caminos** y la elección importa:

| | Plantilla `.pptx` | Deck renderizado (PDF) |
|---|---|---|
| Cuándo | El 90% de las veces: hay que escribir y reordenar | Cuando tiene que verse exacto |
| Se edita | Sí, en PowerPoint / Keynote / Slides | No. Se cambia el guion y se vuelve a generar |
| Tipografía | ⚠️ Necesita **Archivo instalada** | Va convertida a trazo: **no hace falta nada** |
| Para qué | Preparar la charla | Mandarla por correo, proyectarla, subirla a LinkedIn |

**La plantilla editable** trae diez láminas: una de cada tipo, ya maquetada —incluidas las dos
de foto, con el hueco y el velo montados—, más una última con las instrucciones (que se borra
antes de presentar). Se duplica la que haga falta y se cambia el texto.

```bash
python3 presentacion.py pptx        # → plantillas/presentacion-iavanza.pptx
```

**El deck renderizado** sale del mismo guion que el carrusel, con dos tipos más:
`seccion` (el separador, para respirar entre bloques y para que el que llega tarde sepa
por dónde va) y `dos-columnas` (un antes/después, con rótulo en cada lado).

```bash
python3 presentacion.py deck --guion mi-charla.txt --nombre charla
```

### 12.1 Las cuatro láminas con foto

| Tipo | Qué es |
|---|---|
| `foto` | Foto a sangre con el titular encima y velo azul. La **zona del texto la elige el generador** |
| `foto-texto` | Media lámina de foto (`lado: derecha|izquierda`), media de texto. Sin velo: el texto no va encima de la foto |
| `ponente` | Quién habla: la silueta del rayo a la derecha con la foto encima, nombre y puesto a la izquierda |
| `galeria` | De dos a cuatro fotos en rejilla, con título y pie. Para los recaps |

**La regla de que el texto no tapa caras aquí se COMPRUEBA, no se confía.** Vision devuelve
todas las cajas de cara de la imagen (`encuadre.caras`, que es el mismo binario Swift que ya
buscaba la barbilla) y el generador prueba las cuatro zonas —izquierda, derecha, abajo,
arriba— y se queda con la primera que no pisa ninguna. Si ninguna sirve, usa la de abajo y
**avisa**. Si Vision no encuentra caras, también lo dice: entonces la regla no se está
comprobando, sólo se está confiando, y eso hay que saberlo.

Se puede forzar la zona con `zona: derecha` en el guion, y entonces el generador comprueba
esa y avisa si tapa una cara.

**El velo va con meseta.** Un degradado que baja recto desde el borde llega al 25 % justo
donde cae la primera línea del titular, y el texto blanco se pierde sobre una foto clara. El
del sistema es plano al 84-90 % en toda la franja del texto y sólo después se funde.

En `ponente`, si la foto es un **recorte con alfa** va suelta encima de la silueta, como en el
flyer; si es una **foto normal** se recorta con la silueta, porque un rectángulo sobre la
forma se ve como un error de montaje.

El PDF se saca a **960 pt de ancho**, que son 13,33 × 7,5 pulgadas: la medida estándar de
una lámina 16:9. Así se importa a Keynote o PowerPoint sin escalar.

**Métrica de la lámina:** margen 120 · lockup 300 px abajo a la izquierda · número de
lámina abajo a la derecha · barra partida de 36 px · el contenido nunca baja de y=913,
que es donde empieza el aire del logo.

---

## 13. Pieza de post-evento

Se publica al día siguiente y hace tres cosas: **dar las gracias, enseñar el tamaño de lo
que pasó, y decir qué viene**. Sale en los tres lienzos de una vez, porque un recap se
publica en varios sitios:

| Lienzo | Medida | Para |
|---|---|---|
| retrato | 1080 × 1350 | feed de Instagram, Facebook y LinkedIn |
| historia | 1080 × 1920 | historia, y de fondo para un reel |
| og | 1200 × 630 | vista previa de enlace y post horizontal de LinkedIn |

```bash
python3 postevento.py --evento "…" --fecha "…" --dato "412|se registraron" --dato "287|llegaron" --proximo "…" --foto foto.jpg --comarca
```

### 13.1 ⚠️ Qué cifras van, y cuáles no

Esto no es una decisión de maquetación, es de coherencia. **Enlata publicó que «medir
asistentes es la métrica más fácil y la más inútil»**, así que un recap cuyo número grande
sea la asistencia se contradice con su propio discurso. Y el formato de asistencia que
Enlata le pide **por escrito** a sus aliados es doble: cuántos se registraron y cuántos
llegaron.

De ahí el orden correcto:

1. **Registrados y llegaron** — los dos, nunca uno solo.
2. **Resultados** — proyectos en marcha, conexiones, acuerdos.
3. Nada más.

> **Si un dato no está medido, se deja fuera. No se rellena.** Hoy no existe ningún dato
> propio de satisfacción, de países ni de horas de ningún evento en RD: esas casillas se
> quedan vacías hasta que alguien los mida.
>
> Y no entra **nada de dinero ni de capital**. Es regla permanente.

Caben hasta cuatro cifras, en rejilla de dos columnas (una sola sale enorme). **Todas
salen al mismo cuerpo** — el mayor que deje caber la más ancha en su celda: con cuerpos
distintos la rejilla parece descuadrada.

### 13.2 ⚠️ La foto va en franja, nunca de fondo

Regla de Piero, no preferencia: **el texto nunca tapa un rostro.** Un fondo a sangre con
las cifras encima tapa caras siempre, por muy bajo que se ponga el velo. Así que:

- La foto ocupa **su propia banda** — 42% del alto (30% en historia) — y se difumina hacia
  el azul por el borde de abajo con un degradado de cuatro paradas.
- **Todo el texto vive sobre azul macizo**, por debajo de la franja.
- En `og` la foto va a la derecha, con degradado horizontal, y el texto en la mitad izquierda.
- El velo sobre la foto es suave (18-34%), no el 72% de la sección de fotografía: ese 72%
  es para cuando el texto va encima, y aquí no va.

### 13.3 Zonas seguras de la historia

Sale de `tokens.zona_segura`, como el resto del sistema: **269 arriba y 400 abajo**, contenido
sólo entre y=269 y y=1520. Ver la sección «Zona segura».

> ⚠️ Aquí había un fallo de los que no se ven: el logo se centraba **dentro** de `seguro_arriba`,
> leyendo ese número como «el sitio donde va el logo» en vez de «la banda que tapa la interfaz».
> Con `--comarca` y foto, el lockup Enlata × IAvanza caía en y≈100 y Stories se lo comía entero.
> Ahora va justo debajo de la banda. Lo cazó la regla `zona-segura` el 7-ago-2026, en cuanto dejó
> de medir la media de la banda.

---

## 14. Firma de correo

**Lleva la marca de ENLATA, no la de IAvanza**: la firma es institucional. Con `--comarca`
sale el lockup Enlata × IAvanza.

```bash
python3 firma.py                 # los datos verificados
python3 firma.py --comarca       # co-marca
python3 firma.py --sin-telefono
```

### 14.1 ⚠️ Dos excepciones deliberadas al resto del sistema

**El texto NO va convertido a trazo.** Es la única pieza del sistema donde no. En un correo
el texto tiene que ser texto de verdad: para que se pueda copiar, para que el enlace se
pueda pulsar, y para que escale con la tipografía del lector.

**Los colores no son los de la paleta de IAvanza**, porque la marca es Enlata:

| Rol | Hex | Nota |
|---|---|---|
| Índigo | `#3F1FDB` | logo, regla vertical, enlaces. Sobre blanco da 8.6:1 |
| Magenta | `#E500DA` | **sólo como superficie**, en la barra de remate |
| Magenta texto | `#B800AF` | si alguna vez hace falta magenta en texto pequeño: el `#E500DA` no pasa contraste |
| Tinta | `#000000` | nombre y líneas de contacto |
| Suave | `#6B6B75` | el cargo |

Por eso `build.py verificar` no la audita, y tampoco podría: sólo recorre `*.svg`.

### 14.2 ⚠️ Gmail no muestra imágenes incrustadas

Comprobado en los datos crudos de caniemail: **`n` en las cuatro plataformas de Gmail**,
re-testeado en mayo de 2024. Tampoco acepta SVG. Eso decide la arquitectura entera: para
que la firma se vea en Gmail, **el logo tiene que vivir en una URL pública**.

De ahí los cuatro archivos, cada uno por una razón técnica:

| Archivo | Cuándo |
|---|---|
| `firma.html` | **la recomendada.** Imagen alojada. La única que se ve bien en Gmail |
| `firma-sin-imagenes.html` | sin una sola imagen: el logo es una celda de color con texto. No puede romperse, y funciona desde el primer día sin subir nada |
| `firma-incrustada.html` | base64. Apple Mail y Outlook de escritorio sí; **Gmail no** |
| `firma.txt` | texto plano |

Y además `subir/` con el PNG que hay que colgar, `COMO-INSTALAR.md` con el paso a paso por
cliente, y `_previsualizacion.html` para ver las tres antes de instalar nada.

> ⚠️ La URL por defecto es **`www.enlata.do`**, con www. El dominio pelado está detrás de
> Cloudflare Access: una imagen ahí saldría rota para todo el mundo.

### 14.3 ⚠️ La pastilla índigo está retirada

Enlata tiene dos construcciones del wordmark en circulación:

| | Cómo es | Estado |
|---|---|---|
| **Pastilla** | «EN LATA.» en blanco sobre una placa índigo redondeada | ❌ **RETIRADA** el 2-ago-2026 |
| **Plana** | Letras en `#000000` + cuadrado `#3F1FDB` sobre la «L» + punto `#E500DA` | ✅ vigente |

**No es sólo otra presentación del mismo logo: el lettering es distinto.** La plana es más
pesada y más ancha, y lleva los dos cuadrados de color. Puestas una encima de otra no
coinciden.

Y arrastra más de lo que parece: **todo el kit `04 Marca/logo_enlata/` se trazó con potrace
desde ese arte** (su `build.py` apunta a `enlata-pill-clean.png`), así que sus SVG, PNG y
PDF llevan el lettering viejo. Los assets de Enlata de `01 Video/` y de la skill de reels
también.

El vector vigente es **`co-marca/enlata-wordmark.svg`**, del `.ai` que entregó el diseñador
el 1-ago-2026. Es lo que usa la firma mientras Piero no entregue el arte definitivo:

```bash
python3 firma.py --logo /ruta/al/arte-nuevo.svg
```

```bash
python3 build.py retirados
```

Ese paso recorre los `.py` del sistema y canta si alguna ruta del arte retirado ha vuelto
a entrar — porque si vuelve, la pieza sale con el logo viejo y nadie se daría cuenta.

### 14.4 El fondo blanco no es decorativo

La firma lleva su propio `bgcolor="#FFFFFF"`. Sin él, cuando el cliente atenúa el lienzo en
modo oscuro, el texto en `#000000` se vuelve ilegible. Sobre un correo normal ese blanco no
se nota; en modo oscuro es lo que salva la firma.

### 14.5 Maquetación

Tablas con CSS **en línea**, no `div` con flex ni grid: Outlook de escritorio en Windows
dibuja los correos con el motor de Word y no los entiende, y Gmail descarta la etiqueta
`<style>`. El PNG se exporta al **doble de tamaño** y se muestra a la mitad, para que se vea
nítido en pantallas retina.

### 14.6 Los datos, y de dónde salen

No hay ninguno inventado: son los de la «Firma común para todos los correos» del GEW 2026 y
el cargo que quedó cerrado el 31-jul-2026.

| Campo | Valor | Aviso |
|---|---|---|
| Nombre | Piero Gómez | |
| Cargo | Presidente | El «Gerente de Operaciones» de decks anteriores está **superado** |
| Organización | Fundación Enlata | **con tilde**: así se llama la página de LinkedIn |
| Correos | `nombre@ejemplo.org` · `hola@ejemplo.org` | |
| WhatsApp | 809-000-0000 | ⚠️ es a la vez el institucional y el celular de Piero. `--sin-telefono` lo quita |
| Web | enlata.do | |
| LinkedIn | `linkedin.com/in/pierogomeztolari` | ⚠️ **no** la vieja con `-1166bb34` |

Si algún día se añade el hub de la comunidad, es **`nas.com/iavanza-do`** — con `.com`, no
`.io`.

---

## 15. La auditoría de marca

**Corre sola.** Cada generador la llama al terminar de escribir la pieza, así que no hay que
acordarse de nada: si algo se sale de la marca, se dice ahí mismo, antes de publicar.

```bash
python3 auditoria.py --todo          # todas las piezas del sistema
python3 auditoria.py mi-pieza.svg    # una
python3 build.py auditar             # como paso del build
```

### 15.1 Dos capas, y la diferencia importa

**Capa 1 — reglas duras.** Python, siempre, exactas, gratis. Es lo que se puede *medir* sin
opinar:

| Regla | Qué caza |
|---|---|
| `color` | cualquier color fuera de la paleta, en **cualquier notación**: `#RRGGBB`, `#RGB`, `rgb()` en enteros o en %, `rgba()`, y los nombres CSS (`white`, `black`…) |
| `color-retirado` | un color que sí está en los tokens pero marcado **RETIRADO**. Así se pilló el `#0262E5` vivo en el fondo de portada |
| `contraste` | franjas a todo lo ancho que quedan por debajo de 3:1 contra el fondo. Así se pilló el ink sobre azul del remate |
| `trazo` | elementos `<text>` sin convertir a trazo — la pieza caería en Helvetica en cualquier máquina sin Archivo |
| `tipografia` | `font-family` que no sea Archivo, Poppins o Anton |
| `arte-retirado` | la **pastilla índigo de Enlata empotrada como data-URI**, reconocida por lo que es (más de un tercio de la imagen es la placa) y no por el nombre del archivo |
| `logo` | piezas compuestas sin logo. Se detecta por el arranque del path del isotipo o por el `viewBox` de cualquier archivo de `logo/` y `co-marca/`, que sobreviven al incrustado |
| `logo-recorte` | el logo se sale del lienzo. Se mide la caja real del `<svg>` incrustado |
| `logo-aire` | al logo le queda menos de un tercio de su alto hasta el borde |
| `trama` | un borde del rectángulo que parte los círculos de la trama por la mitad. La rejilla del `<pattern>` arranca en el (0,0) del lienzo, no en la esquina del rectángulo: si el borde cae dentro de un círculo, salen medias lunas. Así se pilló la fila de guioncitos que llevaban las 16 piezas del kit de webinar |
| `zona-segura` | contenido metido en las bandas de 269 arriba y 400 abajo de una historia. Cuenta **píxeles de detalle por fila** y los compara con los del centro (avisa por encima del 30 %). Las piezas limpias del sistema dan 0,08–0,26 y un logo pegado dentro da 0,40–0,49 |
| `correo` | lo propio del HTML de correo: base64 (Gmail no lo muestra), SVG, flex o grid, `<style>`, falta de tablas, magenta pequeño, y el peso que hace que Gmail recorte |
| `modo-oscuro` | texto negro sin fondo blanco propio |

La regla `trama` deja fuera dos casos a propósito, y se midieron uno por uno antes de exonerarlos:
un borde que **es** el borde del lienzo (ahí la trama sangra y cortar es lo correcto: así están 10
de los 22 cortes del sistema), y un corte que deja el círculo casi entero o casi nada — el del
certificado dejaba un 2% de un punto de 5 unidades y no se ve.

**Las piezas que se entregan en PNG también pasan por aquí.** Zoom no acepta SVG, así que el kit
de webinar sale en PNG y su fuente se borra al convertir. `zoom.py` le pasa el SVG a la auditoría
en memoria (`revisar(..., fuentes={ruta: svg})`), y `auditoria.py --todo` recoge los PNG que no
tienen SVG hermano. Antes de eso, esas 17 piezas no pasaban **ni una sola** regla dura.

**Capa 2 — revisión visual.** Un modelo pequeño y rápido (`claude-haiku-4-5`) mira el PNG y
responde una lista cerrada: si el logo salió cortado o deformado, **si el texto tapa una
cara**, si dos elementos se pisan, si algo no se lee, si al logo le falta aire, si la
jerarquía se entiende. Es lo que no se puede medir con un regex.

> Es **aviso, nunca bloquea**, y se guarda en caché por hash del PNG: la misma pieza sin
> cambios no se vuelve a mandar. Si la capa 2 no puede correr, la 1 sigue funcionando y la
> pieza se genera igual — una auditoría que rompa la generación es peor que no tenerla.

### 15.2 Cómo se enciende la capa del modelo

El CLI **ya está instalado** en esta Mac (`/opt/homebrew/bin/claude`, versión 2.1.220). Falta
un paso, y es tuyo porque pide navegador:

```bash
claude
```

Se abre la sesión interactiva, escribes `/login`, y ya. **Una sola vez.** A partir de ahí la
revisión visual se enciende sola en cada pieza que generes.

La alternativa es la variable `ANTHROPIC_API_KEY`, que va directa y no depende de ninguna
sesión: si está puesta, el script la prefiere.

Mientras no haya sesión, la auditoría lo dice con esas palabras y sigue con las reglas duras.
Y lo intenta **una sola vez por corrida**: en cuanto una pieza contesta «sin sesión», deja de
intentarlo con las demás en vez de fallar 31 veces.

### 15.3 Cómo se apaga

```bash
export IAVANZA_SIN_MODELO=1        # sólo reglas duras
export IAVANZA_SIN_AUDITORIA=1     # nada
```

`IAVANZA_SIN_MODELO` es el que hace falta en los lotes grandes. Aunque los certificados ya se
ocupan solos: **en un lote de 60 se audita uno**, porque la maqueta es idéntica en todos y
sólo cambia el nombre.

### 15.4 Las excepciones están declaradas, no escondidas

Hay piezas que rompen una regla **a propósito**, y están listadas en `EXCEPCIONES`:

| Pieza | Regla que rompe | Por qué |
|---|---|---|
| `plantillas/*--claro.svg`, `--azul.svg` | `trazo` | llevan `<text>` para poder editarse a mano |
| `plantillas/*--guias.svg` | `trazo`, `logo`, `color` | son hojas de guías: enseñan la caja del logo y llevan el magenta delator |
| `plantillas/firma/*` | `color` | la firma es de **Enlata**, y sus colores no están en la paleta de IAvanza |

Si una pieza nueva necesita romper una regla, se añade ahí con el motivo escrito. Lo que no
vale es que la auditoría cante y nadie mire.

### 15.5 ⚠️ Qué caza el modelo pequeño y qué NO

Esto no es una suposición: se midió el 2-ago-2026 pasándole **piezas rotas a propósito** con
el mismo prompt que usa en producción.

| Control | Defecto plantado | Resultado |
|---|---|---|
| 1 | El logo cortado por el borde izquierdo del lienzo | ❌ **no lo vio** — devolvió «ok» |
| 2 | El titular atravesando una fila de rostros | ✅ **lo cazó**, y describió dónde con precisión |

La lectura es clara y cambió el diseño de la auditoría: **el modelo pequeño ve lo semántico y
se le escapa lo geométrico.** Un texto sobre una cara lo entiende; unos píxeles de logo fuera
del lienzo, no.

Así que **la geometría se pasó a la capa 1**, donde es exacta: de ahí salen `logo-recorte` y
`logo-aire`. La regla general para decidir dónde va una comprobación nueva:

> Si se puede **medir**, va en las reglas duras. Al modelo sólo lo que hay que **interpretar**.

Y por eso el resultado limpio de la primera ronda completa —31 piezas, 11 auditores, cero
hallazgos— **hay que leerlo con esa calibración en la mano**: significa que no hay defectos
semánticos evidentes, no que no haya defectos.

> Al escribir la regla nueva salió además un error propio que vale documentar: comparaba las
> coordenadas de los `<svg>` **anidados** contra el lienzo de fuera. El lockup co-marca lleva
> dentro el wordmark de Enlata en `x=0` y el de IAvanza en `x=722`, medidos en sus propias
> 2026 unidades — y la regla cantaba «se sale 1184 px» en un certificado perfectamente
> correcto. Ahora se parsea el XML y sólo se miran los hijos **directos** de la raíz.

### 15.6 Qué NO hace

- **No es una puerta.** No detiene el build ni devuelve error: informa.
- **No mira el `.pptx`.** La plantilla editable es un formato binario; ahí la marca la
  garantiza la maqueta de origen.
- El contraste sólo se comprueba en **franjas a todo lo ancho**: de un color suelto no se
  sabe sobre qué superficie se pinta, y adivinarlo daría falsos positivos. Es una limitación
  a propósito — una auditoría que cría lobos deja de leerse.

---

## 16. Vídeo


Enlaza con `01 Video/iavanza-webinar/config/video-standard.yaml` y con la skill
`enlata-iavanza-reels`.

> ⚠️ 7-ago-2026: se comprobó que **ninguno de los dos lee estos números**. `video-standard.yaml`
> no declara zona segura —sus `zones` son umbrales de calidad— y la skill de reels tampoco. El
> enlace era nominal, y por eso el 260/320 pudo divergir del 269/400 del resto sin que nada
> protestara. El único consumidor real es `build.py overlays`.

- Lienzo vertical **1080 × 1920**
- Zona segura **269 px arriba · 400 px abajo**, la misma de todo el sistema (`tokens.zona_segura`)
- La marca de agua va **debajo** de la banda de arriba, a 295 px del borde. Antes se centraba
  dentro de ella, o sea justo donde Stories pone el avatar y el nombre de la cuenta
- Subtítulos: Poppins SemiBold, blanco con contorno negro
- Endcard: fondo `primario`, lockup blanco, CTA «ÚNETE A LA COMUNIDAD»
- `overlays/watermark-1080x1920.png` y `overlays/endcard-1080x1920.png` se generan con
  `python3 build.py overlays`

---

---

## 17. Fotografía


> Esta sección es **propuesta mía**, no viene del diseñador. Ver [DECISIONES.md](DECISIONES.md).

- **Foto real de la comunidad.** Nunca imagen generada por IA ni banco de imágenes genérico.
- **Cuando va texto encima:** velo de azul **primario** al 72% en multiply, o un degradado del
  primario del 0% en el borde opuesto al 88% en el borde del texto. En `presentacion.py` ese
  degradado va **con meseta** (§12.1): sin ella el velo llega al 25% justo donde cae la primera
  línea del titular.
- **Las caras nunca se tapan** con texto ni con el logo. En las láminas con foto de la
  presentación esto **se comprueba** con Vision, no se confía: ver §12.1.
- Banco de Enlata: `enlata.do/assets/img/galeria/full/NNN.jpg`. Para IAvanza, las fotos de
  los eventos de la comunidad.

---

---

## 18. Co-marca Enlata × IAvanza


> También **deducido** de piezas anteriores, no lo escribió nadie. Ver [DECISIONES.md](DECISIONES.md).

- **Orden:** Enlata primero, IAvanza después. Enlata es la fundación; IAvanza es la comunidad.
- **Proporción:** los dos se igualan por **altura de caja alta**, no por alto total ni por
  ancho. En el lockup de IAvanza la caja alta es `0.7393` del alto (el isotipo sobresale);
  en el wordmark de Enlata la caja alta *es* el alto. De ahí sale que Enlata se dibuje al
  73.93% de la altura de IAvanza.
- **Separador:** línea vertical de `0.06 × caja alta` de grosor, con `0.55 × caja alta` de
  aire a cada lado.
- **Tipografía:** cada marca conserva la suya. Enlata en Anton, IAvanza en Archivo. No se
  re-tipografía ninguna.
- **Fondo:** sobre claro, cada una en su color. Sobre oscuro o sobre foto, las dos en blanco.

Listo para usar: `co-marca/lockup-enlata-x-iavanza-color.svg` y `-blanco.svg`.

### 18.1 Los colores de Enlata
Verificado contra el paquete del diseñador y contra `enlata.do`: **coinciden exacto, no
hay deriva.**

| | |
|---|---|
| Índigo | `#3F1FDB` |
| Magenta | `#E500DA` |
| Ink | `#000000` |

Enlata usa Anton + Poppins; IAvanza usa Archivo. En una pieza co-marca, cada logo conserva
su propia tipografía — no se re-tipografía ninguno.

---

---

## 19. El entorno: qué hace falta en la máquina

```bash
python3 build.py doctor
```

Eso dice qué hay y qué falta, con el comando de instalación de cada cosa. Corre también solo:
`python3 entorno.py`.

| | Para qué | Si falta |
|---|---|---|
| **`rsvg-convert`** | pasar los SVG a PNG y a PDF. Lo usan 11 de los 15 scripts, en 17 sitios | `brew install librsvg`. Sin él no hay ni un PNG |
| **`fontTools`** | leer los TTF y convertir el texto a trazo | `pip3 install fonttools`. Sin él no hay texto |
| **`Pillow`** | medir las piezas y las reglas de zona segura y contraste | `pip3 install pillow` |
| `numpy` | el ajuste de la silueta y el encuadre de fotos | `pip3 install numpy` |
| `swiftc` | compilar `cara.swift`, que localiza las caras | `xcode-select --install`. **Sin él la regla de que el texto no tapa caras deja de comprobarse**, y el generador lo dice con esas palabras |
| `claude` | la revisión visual con modelo | las 14 reglas duras no lo necesitan |

**Se comprueba antes de escribir nada, no a mitad.** Cada generador llama a `exige()` al arrancar.
El motivo es concreto: `certificado.py --pdf` recorre una lista de nombres y convierte uno por
uno; sin `rsvg-convert` escribía el primer SVG, reventaba con un `FileNotFoundError` y dejaba en
la carpeta un lote que parecía bueno pero más corto. Es el fallo que no se ve.

**Un resultado vacío no vale como respuesta.** Si Vision no está disponible, `caras()` devuelve
lista vacía igual que si la foto no tuviera gente. Se distinguen con `encuadre.vision_motivo()`,
y las láminas con foto avisan con la frase «NO se comprobó que el texto no tape caras» en vez de
«no encontré caras», que suena a limpio.

### 19.1 Las fuentes y su licencia

Archivo y Poppins son **SIL Open Font License 1.1**, y la OFL obliga a que su texto viaje con los
archivos. Están en `fuentes/OFL-Archivo.txt` y `fuentes/OFL-Poppins.txt`, sacadas de
`github.com/google/fonts` porque su línea de copyright es exactamente la que traen dentro los
TTF de esta carpeta — comprobado en los 13. La OFL permite el uso comercial, empaquetarlas y
**convertir el texto a trazo**, que es lo que hace todo el sistema.

### 19.2 El contacto: un solo sitio, y fuera del repo

Los datos de contacto —nombre, cargo, correo, celular, RNC, ciudad— viven en
`tokens.contacto` y **en ningún otro sitio**. Los generadores los leen con
`piezas.contacto()`, que superpone `tokens/contacto.local.json` si existe.

Antes estaban escritos a mano dentro de `correo.py` y de `firma.py`, y de ahí se horneaban en
las plantillas generadas. El número exacto, medido con la regresión: **cambiar un teléfono
movía 47 ficheros**. Se hacía a mano, y uno se te olvidaba.

`contacto.local.json` existe por dos motivos a la vez: para que cualquiera use el sistema con
sus propios datos sin tocar la fuente de verdad, y porque **no entra en git ni en el sello**.
Si entrara en el sello, el sello cambiaría de un ordenador a otro y dejaría de servir para
comparar. Al lado está `contacto.local.json.ejemplo` como plantilla.

Lo que **no** se saca del contacto al empaquetar: el nombre, el cargo, la organización, el
LinkedIn y la web. Son públicos, y quitarlos destrozaría la documentación, que atribuye cada
decisión cerrada a quien la tomó. Sale sólo lo raspable o fiscal: correo, teléfono, WhatsApp
y RNC.

### 19.3 Sacar el sistema del taller

`empaquetar.py` convierte el sistema en un repo público. `prepublicar.py` es la puerta que
decide si se puede.

**Qué se considera privado** está declarado en `tokens.meta.privado.punteros`, con su motivo
al lado. Hoy son tres: `contacto`, `color.comunidades.*.champions` —**23 personas reales**,
voluntarias de la comunidad, que nadie consultó— y `meta.fuentes_de_verdad`, que lleva rutas
de carpetas locales. Añadir un puntero ahí es lo único que hace falta para que un dato nuevo
deje de viajar.

**El orden de los pasos no es decorativo.** Se sanea la fuente de verdad y se regenera
DESPUÉS. Al revés, los 47 ficheros que llevan el contacto dentro se hornean con el dato real
y el saneo ya no los alcanza: arreglaría `tokens.json` y dejaría el correo en las plantillas.

**La exención del escáner es por línea, nunca por fichero.** El pragma es
`# prepublicar: ok` en la misma línea. El escáner tiene que llevar dentro valores que parecen
reales —son sus propias pruebas— y exonerar el fichero entero taparía una fuga escrita tres
líneas más abajo. Es la misma trampa que ya se pagó dos veces en `auditoria.py`: una excepción
declarada para una regla no la heredan sus hermanas.

**Lo que el escáner no ve:** texto dentro de imágenes. Los PNG y los SVG con el trazo ya
convertido no se leen. Para las caras está `encuadre.caras()`, que `empaquetar.py` corre sobre
todas las imágenes del paquete; para el texto dentro de una imagen, no hay comprobación, y por
eso lo dice en voz alta al terminar.

**`empaquetar.py` no publica.** Deja la carpeta lista y da los comandos. Un repo público
guarda el historial: un dato que se sube y se borra al día siguiente sigue ahí, y los bots que
raspan GitHub ya lo tienen. Crear el repo es de Piero.

---

## 20. Cómo se mantiene esto

### 20.1 La prueba de regresión: sello y radio de impacto

Tres pasos, y el del medio es tu cambio:

```bash
python3 build.py sello        # 1. hash de cada pieza, antes de tocar nada
python3 build.py              # 2. tu cambio, y regeneras
python3 build.py regresion    # 3. qué se movió, pieza por pieza
```

Lo que responde es **el radio de impacto real**. Sin esto, cambiar un token y correr el build
deja 500 ficheros regenerados sin saber cuáles se movieron, que es el mismo problema del lote
que revienta a la mitad pero al revés: parece que no pasó nada.

Medido el 7-ago-2026: cambiar **una frase** (el CTA del endcard) mueve exactamente **3
ficheros** — el PNG del endcard y los dos volcados de tokens. Si el radio sale mayor de lo que
esperabas, el cambio tocó de más. Al revertir vuelve a cero, byte a byte.

Se sellan **500 piezas**: SVG, PNG, CSS, YAML, TXT, HTML y JSON. **Los PDF y el `.pptx` no
entran**, y no es pereza: llevan la fecha de creación dentro, así que su hash cambia en cada
corrida aunque el contenido sea idéntico. Se comprobó corriendo el build dos veces seguidas: de
503 ficheros, sólo esos 4 se mueven.

`regresion` **no regenera nada**: sólo mide. Y no va en la lista de pasos por defecto, porque
fallaría cada vez que cambies algo a propósito.



```bash
python3 build.py            # regenera todo
python3 build.py verificar  # audita: colores fuera de paleta, piezas que faltan
```

Regla única: **si cambias un color o una medida, cámbialo en `tokens/tokens.json`** y
vuelve a correr el build. Nunca edites a mano `tokens.css`, `tokens.yaml`, `tokens.py`,
`paleta.txt`, los isotipos recoloreados, los patrones ni los overlays: se sobreescriben.

---

---

## 21. Tono de voz


**Decisión de Piero, 2-ago-2026: IAvanza es *semiformal y directo*.**

Esas dos palabras son suyas. Todo lo que sigue es mi lectura de ellas contra las piezas que
ya existen —la campaña del IA Lab en Finanzas y las publicaciones de la comunidad—, así que
si alguna regla no es lo que quiso decir, se cambia `tono` en `tokens.json` y se corrige aquí.

### 21.1 Las cinco reglas

| | |
|---|---|
| **Trato** | **Tú.** Nunca «usted» ni «ustedes». El botón habla en primera persona del que lo pulsa: «Reservar mi lugar», no «Reserve su lugar». |
| **Frase** | Corta. Un punto donde caben tres comas. Si hace falta una segunda subordinada, son dos frases. |
| **Verbos** | Presente e imperativo. «Automatiza conciliaciones», no «podrás automatizar». El condicional es lo que usa quien no está seguro. |
| **Orden** | Primero el beneficio, después la herramienta. «Menos trabajo manual. Más control. Más decisiones» y sólo entonces «con IA». |
| **Registro** | Ni acartonado ni colega. La prueba: ¿lo diría un facilitador delante de un gerente de finanzas al que acaba de conocer? |

### 21.2 Lo que no se dice

- **Superlativos y relleno**: revolucionario, disruptivo, increíble, único, líder, innovador.
- **Una frase de cuerpo entera en mayúsculas.** El TITULAR de un flyer sí va en caja alta —así
  lo hace el diseñador y así sale del generador—; la bajada, el cuerpo y los pies, nunca. Y las
  mayúsculas no son un recurso de énfasis: para eso está el color.
- **Anglicismos que tienen equivalente**: *insight* → hallazgo, *engagement* → participación.
  Se quedan los que la audiencia usa a diario: forecasting, dashboard, prompt.
- **La palabra «IA» de adorno.** Si la pieza no dice *qué* hace la IA, se quita la palabra.
- **Emojis dentro de la pieza gráfica.** En el texto del post, uno como mucho.
- **⚠️ Cifras de dinero recaudado ni capital semilla.** Regla permanente de Piero, en cualquier
  pieza y en cualquier post. El precio de un producto sí se dice; el dinero que ha pasado por
  la comunidad, no.

### 21.3 Antes y después

| Así no | Así sí |
|---|---|
| ¡Descubre el increíble poder de la IA en tus finanzas! | Automatiza conciliaciones y agiliza el cierre mensual |
| Los participantes podrán adquirir conocimientos sobre gobernanza | Marcos de gobernanza y fundamentos de IA para finanzas |
| Reserve su cupo ahora mismo | Reservar mi lugar |
| Somos la comunidad de IA líder de RD | Más de mil personas aprendiendo a usar IA en su trabajo |

### 21.4 El tono también es de la máquina

Los avisos de los generadores están escritos con la misma regla: dicen **qué pasó y qué
hacer**, en ese orden, sin disculparse.

```
⚠  la figura se monta con el texto entre y=306 y y=333 y no puedo correrla 240 px más
   sin pegar la cara al borde.
   Baja --cabeza, o usa un recorte de postura más compacta.
```

No es decoración: un aviso que no dice qué hacer obliga a leer el código, y entonces la
pieza sale mal igual.
