# Decisiones

---

## ✅ Cerradas

### 1. El azul es `#0262E5` — cerrado el 2-ago-2026 (revierte el 1-ago)

Hay dos azules circulando, a 18 unidades RGB de distancia y **ΔE2000 = 6,2**: lo suficiente
para notarse cuando quedan uno al lado del otro, y lo suficiente para no notarse cuando están
separados. Por eso había pasado desapercibido.

El 1-ago cerré esto en `#0572DD`, que es el valor **medido** en el PDF del vector. El 2-ago
Piero contestó `#0262E5`, que es el valor **declarado** por el diseñador en su hoja «Colores a
usar» (pág. 13 de su .ai). Manda el declarado.

| `#0262E5` (gana) | `#0572DD` (segundo tono) |
|---|---|
| La hoja «Colores a usar» del diseñador | El isotipo y el lockup, en el vector oficial `IAvanza Final.pdf` |
| El banner de expositor, en las dos variantes | Los iconos del diseñador (FECHA, HORA, MODALIDAD) |
| El tono interior de la silueta del rayo (pág. 14) | El tono exterior de esa misma silueta |
| | Los 55 lockups de comunidad |

**Y no es que uno esté mal: el diseñador usa los dos a la vez.** La silueta del rayo de su
página 14 son dos copias de la misma forma, una en cada azul. Así que `#0572DD` **no se retira**:
pasa a `azul-vector`, segundo tono, y sigue en uso donde hace falta poner una forma al lado de
otra. Lo que cambió es cuál de los dos manda.

**Hecho:** todo lo generado se recoloreó, **el lockup incluido** (`gen_logo` lo recolorea desde
`iavanza-lockup-oficial.svg`, que se queda intacto). Sin eso, un lockup en `#0572DD` dentro de
una pieza en `#0262E5` se lee como dos azules en la misma pieza, que es exactamente el problema
que esta decisión venía a cerrar. La comunidad **Puyadores**, cuyo token dice
`hereda_de: primario`, cambió con él y sus lockups también.

**De paso mejora el contraste:** blanco sobre azul pasa de 4,71:1 a **5,41:1**, y el cian sobre
azul de 3,00:1 a 3,44:1 — con lo que desaparece el único aviso de contraste que quedaba abierto.

**⚠️ Lo que hay en la calle sigue en `#0572DD`:** las tarjetas del IA Lab, la marca de agua y el
endcard de los reels ya publicados. Puestas al lado de una pieza nueva, se distinguen.

**Nada de eso se regenera.** Piero, 2-ago-2026: *«si ya las piezas están publicadas se dejan así,
a partir de ahora todo es con el nuevo sistema.»* O sea: **no se retoca nada publicado** —ni el
azul ni el orden del titular— y **toda pieza nueva sale del sistema**, sin excepciones. Si algo
publicado hay que rehacerlo por otra razón, sale ya con el sistema nuevo; no se reproduce el viejo
para que pegue.

### 2. `#71DFE2` y `#3F566D` son colores de apoyo

Se usan **para dar contraste cuando hace falta**, no para decorar. El protagonista es
siempre el azul. Codificado en `tokens.json → color.roles._jerarquia`.

- `#71DFE2` → `acento`. Sólo relleno, o texto sobre fondo oscuro. Sobre blanco da 1.57:1.
- `#3F566D` → `texto-suave`. Sobre blanco da 7.6:1 (AAA).

*Sigue en pie el aviso:* `#71DFE2` se parece a `#00BBDA`, que es el color de IA Safety. Si
el cian se usa mucho, IA Safety pierde distintividad.

### 3. Conviven «divisiones» y «comunidades»

`divisiones` = capa de marca (lo que dice el vector oficial).
`comunidades` = capa operativa (lo que existe en WhatsApp).
Ambas en los tokens, con el mapeo explícito:

| Vector oficial | Operación real |
|---|---|
| HUMAN → | IA Social |
| CONTENT → | IA Design |
| BUSINESS → | IA Maker |
| TRAINERS → | IA JCI |
| DEVELOP → | IA Desarrolla |
| DATA → | IA Datos |
| AUTOMATE · FINANCE · SAFETY · LEGAL | igual |
| **TESTERS** (`#EF0707`) | *sin comunidad* |
| — | **Puyadores** (usa el azul principal) |

### 4. Los dos grises claros no eran conflicto, eran dos roles

- `#F3F4F4` → **velo**: el logo o un componente puesto sobre foto o vídeo.
- `#E8EFEF` → **superficie clara**: fondo de tarjeta, bloque alterno.
- `#DBDBDB` (de `brand.json` v0) → obsoleto, fuera.

*(Detalle menor pendiente con el diseñador: el texto «EXPOSITOR» de los banners está en `#F4F4F4`,
un dígito distinto de `#F3F4F4`. Es invisible, pero conviene unificarlo.)*

### 5. El clearspace: mínimo ⅓, cómodo 1×

`brand.json` v0 decía «1 × la altura del isotipo». La hoja oficial de márgenes mide
**0.3135 ×**, tres veces menos aire. Resuelto: el 0.31 (redondeado a ⅓ hacia arriba) es el
**mínimo**; el 1× pasa a ser el margen **cómodo**. Así ninguna de las dos reglas queda
desmentida.

*(En la hoja de Enlata los cuatro márgenes ni siquiera son iguales entre sí — 654, 659, 675
y 776 px. Están puestos a ojo. Por eso los normalicé.)*

---

### 6. Los iconos — cerrado el 2-ago-2026

Piero: *«dame los iconos que faltan, hazlo tú.»* Se dibujaron **17 más, 38 en total**, elegidos
por lo que las piezas reales necesitan y no por catálogo:

| | |
|---|---|
| Canales | `whatsapp` `linkedin` `instagram` `youtube` `web` `telefono` — el CTA de la comunidad es un grupo de WhatsApp y la firma lleva teléfono; no había ninguno |
| Lo que se enseña | `ia` `datos` `automatizar` `idea` `objetivo` `temario` `pregunta` `grabacion` `aviso` `estrella` — es una comunidad de IA y no había un icono que dijera «IA» |
| Gente | `comunidad` — `personas` son dos; un grupo son tres |

**Y lo que NO se dibujó, con el motivo escrito** (en `tokens.json → iconografia._no_estan`):
micrófono (ya está `ponente`, que es un micrófono) · trofeo (ya está `certificado`, que es una
medalla) · portátil suelto (se pisa con `modalidad`) · flechas ↑↓← (se giran) · iconos de
interfaz (ninguna pieza del sistema es una interfaz).

**⚠️ Los cuatro de plataforma son marca ajena.** Van con nuestra regla de trazo para que una fila
de iconos no mezcle estilos; donde la plataforma exija su glifo oficial, va el suyo.

Al meterlos salió un defecto de los 21 viejos: **cinco se salían de la caja de dibujo** —
`en-vivo` llegaba a 3 y a 96,8 de 100 — y por eso se veían más grandes que sus vecinos en la
misma fila. Corregidos, y ahora `build.py iconos` lo mide en cada corrida.

Lo único que sigue abierto es lo contrario: si alguno de los 21 originales no se va a usar nunca,
se quita.

### 7. El tono de voz — cerrado el 2-ago-2026

Piero: *«IAvanza es Semiformal y directo.»*

Esas dos palabras son la decisión. Todo lo demás —tú y no usted, frases cortas, presente e
imperativo, el beneficio antes que la herramienta, y la lista de lo que no se dice— es mi lectura
de ellas contra las piezas que ya existen, y está en [DESIGN.md, «Tono de voz»](DESIGN.md) y en
`tokens.json → tono`. Si alguna regla no es lo que quiso decir, se cambia ahí.

⚠️ Dentro va escrita también la **regla permanente**: no se mencionan cifras de dinero recaudado
ni capital semilla en ninguna pieza ni en ningún post.

### 8. El titular del flyer arranca en azul — cerrado el 2-ago-2026

Piero: *«el antetitulo en azul primero en los dos.»*

Era la última inconsistencia declarada del sistema: el 16:9 ponía el antetítulo **en ink** arriba y
el título **en azul** debajo (venía del flyer de Cenntro), y el vertical lo hacía al revés, con el
azul arrancando la frase. Ahora los dos entran por el azul: `--antetitulo` en azul, `--titulo` en
ink.

Lo que **no** se unificó es la maqueta, porque las dos vienen de piezas reales: en 16:9 el arranque
ocupa su propia línea y el título va debajo; en vertical los dos colores van seguidos dentro de la
misma oración, sin salto.

El reparto de las líneas también se arregló al pasar por aquí: el corte del titular cae **donde
cambia el color** («GOBERNANZA CORPORATIVA» / «y nivelación en…», como en la tarjeta) y lo que
queda libre se equilibra, así que ya no aparecen palabras solas al final. El « | » funciona
también en el titular del vertical, por si quieres forzar el corte a mano.

⚠️ Las piezas ya publicadas tienen el orden viejo y **se quedan así** (ver §1).

---

### 9. La zona segura es 269 / 400 — cerrado el 7-ago-2026

Estaba declarada en **cinco sitios con tres valores distintos**, y lo peor no era eso: el
generador era **más permisivo que el auditor**. `flyer_vertical.py` reservaba 300 px abajo y la
auditoría prohibía por debajo de 1520 (o sea 400), así que el flyer de historia acabó con el punto
magenta de ENLATA en **y=1521**, un píxel dentro de la banda que su propia auditoría prohíbe.

Se unificó en **269 arriba / 400 abajo** —el más estricto, y el que la auditoría ya exigía—, y
ahora vive en un único sitio: `tokens.zona_segura`. Lo leen `flyer_vertical.py`, `postevento.py`,
`auditoria.py` y `build.py`; nadie más lo declara.

**Lo que costó:** en historia la banda útil baja de 1351 a 1251 px y la composición se reescala un
7 %. Se pierde la coincidencia 1351 = alto de `retrato`, que era cómoda pero no era un argumento.
A cambio, el flyer pasa de −1 px a **91 px de margen**.

**Y salieron tres cosas más, todas de la misma confusión** —leer «la banda que la interfaz tapa»
como «el sitio donde poner el logo»:

- `postevento.py` centraba el logo dentro de la banda: con `--comarca` y foto, el lockup
  Enlata × IAvanza caía en y≈100 y Stories se lo comía. Arreglado.
- `build.py overlays` hacía lo mismo con la marca de agua de vídeo. Arreglada: ahora va a 295 px.
- **La regla `zona-segura` de la auditoría no disparaba nunca.** Promediaba el detalle de la banda
  entera, y un logo de 260×260 en una banda de 1080×335 diluye su detalle entre cinco veces su
  área: la banda limpia daba 5,96 y con el logo dentro 9,84, con el umbral en 13,25. Ahora cuenta
  **píxeles de detalle por fila**: el mismo caso pasa de 24,8 a 69,6. Con la regla arreglada
  apareció sola la primera de las tres cosas de esta lista.

⚠️ El token `video.zona_segura_*` decía enlazar con `video-standard.yaml` y con la skill de reels.
Se comprobó: **ninguno de los dos lee esos números**. Por eso pudo divergir sin que nada
protestara.

---

### 10. Los dos tonos de la silueta van invertidos — cerrado el 13-ago-2026

El rayo grande lleva el **segundo tono** (`azul-vector`, `#0572DD`) y el bloque de detrás —el que
asoma arriba a la derecha y lleva la trama de puntos— lleva el **azul de la marca** (`#0262E5`).
Del 2 al 13-ago era al contrario.

**El azul de la marca no cambia.** Sigue siendo `#0262E5`, cerrado el 2-ago. Lo único que se
decidió es a qué capa va cada tono, así que `tokens.json` no se toca en su paleta y no se mueve
ningún fichero de los que hornean el contacto.

**De dónde sale.** el diseñador mandó los cuatro artes limpios (1:1, 9:16, 4:5 y 16:9, los cuatro con
0,00 % de error de proporción) y en los cuatro el reparto es el mismo:

| tono | centroide | superficie (4:5) |
|---|---|---|
| `#0262E5` | x ≈ 0,90 · y ≈ 0,27 del lienzo — arriba a la derecha | 86.333 px |
| `#0572DD` | x ≈ 0,55 · y ≈ 0,33 — al centro, es la masa grande | 222.172 px |

Ya estaba escrito en `piezas.py`: *«El diseñador pintó la masa grande en #0572DD y el bloque de
arriba a la derecha en #0262E5»*. La inversión no fue un descuido, fue la **consecuencia** de
darle el campo grande al azul que ganó el 2-ago. Esta decisión revierte esa consecuencia y deja
la asignación del diseñador, manteniendo su azul.

**Hecho:** los defaults de `piezas.silueta_rayo`. Ninguna pieza pasaba el color a mano, así que
el cambio vive en un solo sitio. Se movieron **8 ficheros** —los 4 SVG con silueta y sus 4 PNG de
ejemplo—, ni uno más, y la auditoría de marca queda sin fallos ni avisos.

> ⚠️ **Sin cerrar:** la tabla de la decisión 1 dice que `#0262E5` es *«el tono interior de la
> silueta»* y `#0572DD` *«el exterior»*, leído de la página 14 del .ai. No sé mapear
> «interior/exterior» a «delante/detrás» con seguridad, y con la masa grande medida en `#0572DD`
> las dos frases podrían contradecirse. No toqué esa fila. Hay que verla con el .ai delante.

---

### 11. La foto va RECORTADA con la silueta — cerrado el 13-ago-2026

En **retrato y cuadrado** la figura se recorta con la forma del rayo, terminando en su curva de
abajo. En **historia y 16:9 no**, y el motivo está medido, no es pereza.

**De dónde sale.** Las **9 piezas** de el diseñador que se midieron ese día —las 4 tarjetas del IA Lab,
su flyer 4:5 y los artes del webinar— recortan **todas**. Ninguna deja la figura sangrando hasta
el pie. Se confirmó a 2× en la tarjeta del 24-ago: curva grande y limpia, con la trama de puntos
cayendo *sobre* la chaqueta.

**Lo que costó.** Con el encuadre de la tarjeta (0,705) el corte **se comía la cara**: 14 % del
rostro en retrato, 33 % en cuadrado y 74,8 % en historia, medido con Vision sobre el render.

**El encuadre NO es una constante.** Estuvo un rato fijado en 0,80 y 0,86, y era un
sobreajuste a una sola foto. Probado con una segunda (el caso 1, un busto de 1,65 cabezas de alto
frente a las 5,45 de la de Piero): el 0,80 no le hacía falta y le sacaba **el hombro por el canto
derecho —139 px contra 0** con el encuadre base—. Ahora se parte de 0,705 y el generador **empuja
lo justo**, con tope en 0,88, igual que ya corría la foto para no montarse con el texto:

| foto | cabezas de alto | empuje que calcula | rostro perdido |
|---|---|---|---|
| Piero, brazo extendido | 5,45 | 0,705 → **0,805** | 0,0 % |
| caso 1, busto | 1,65 | 0,705 → **0,765** | 0,0 % |

El generador compara la caja de cara con el canto de la silueta y **avisa** si el corte se lleva
parte del rostro. Probado en las dos direcciones: a 0,72 dispara y el rostro pierde el 8 %; a
0,80 calla y pierde 0 px.

> ⚠️ **Lo que queda abierto y es el fondo del asunto.** el diseñador pone la cara en **0,652-0,719** del
> ancho (Vision sobre sus 4 artes), o sea MÁS a la izquierda que nuestro encuadre nuevo. Que a él
> no se le coma la cara con ese encuadre y a nosotros sí apunta a que **la silueta no está donde
> la suya**, no a que el encuadre estuviera mal. Intenté medir su canto y no salió fiable
> (diferencias de −0,29 a +0,24 sin patrón: el detector agarra unas veces la forma de delante y
> otras la de detrás). Mientras no se mida, subir el encuadre es compensar en el sitio
> equivocado — y por eso historia y el 16:9 no tienen solución por esta vía.

> ⚠️ **El sello no cubre esto**: ninguna pieza sellada lleva foto, así que el build salió «ni un
> byte distinto» después del cambio. Si esto se rompe, la regresión no lo va a cantar.

---

### 12. Nada de caras encerradas en círculos — cerrado el 13-ago-2026

**Lo decidió Piero, en una frase: «no puedes encerrar caras en círculos».** El círculo no es
una forma de la marca —la marca es el rayo— y una foto metida en un disco con filo blanco saca
la pieza de la línea gráfica, por mucho que resuelva el problema técnico.

Qué se retiró:

| Dónde | Qué había | Estado |
|---|---|---|
| `flyer.py` | `--foto-circulo`, `_retrato_circular()`, `CIRC_*`, `PUNTOS_MAX_CIRC` | **borrado** |
| `flyer_vertical.py` | `--foto-circulo`, `CIRCULO`, `CIRC_ANILLO` | **borrado** (nunca se publicó) |
| `04 Marca/flyer_puyadores_zo/variante-B-circulo-16x9.png` | la pieza ya publicada con círculo | **se queda como está**: lo ya publicado no se retoca |

**Qué se hace ahora con una foto de busto.** El problema es real: una foto que no llega al pie
del lienzo deja su canto recto flotando a media altura, con la forma azul vacía debajo. Las
cuatro salidas medidas con la foto del caso 1 (1,65 alturas de cabeza) el 13-ago-2026:

| Salida | Medida | Veredicto |
|---|---|---|
| Ampliar hasta que sangre por abajo | cabeza al 43–54 % del alto; figura de 1143 px en un lienzo de 1080 | **no**: la cara se come la pieza y el texto le caería encima |
| Meterla en un círculo | resuelto, pero fuera de la línea | **no** — esta decisión |
| **Bajar la figura hasta esconder el canto detrás del banner** | el canto suelto pasa de 433–442 px de ancho a **5** | **sí, es la primera opción** |
| Fundir el canto en el azul | el rastro de figura en la última franja baja de 315/312/485 a **21/23/32** sobre 765 | **sí, de repuesto**: cuando no hay banner detrás del que esconderlo |

**La vía buena no es nueva: es la del sistema.** Bajar la coronilla ya estaba medida el
10-ago-2026 (635 combinaciones de `cabeza × centro × coronilla`) y publicada en las cuatro
piezas de Puyadores. Lo que faltaba era que el generador la calculase solo — hasta hoy había
que darle el número a mano y no se adivina: con esta foto salen **0,483 · 0,407 · 0,428** según
el formato, contra los 0,106 · 0,120 · 0,300 de defecto.

Dos cosas que el cálculo tiene que respetar y que costaron una medida cada una:

- **El banner no tapa desde su techo.** Arriba sólo está la pestaña de «EXPOSITOR», que es
  estrecha; la placa ancha arranca en y=251,88 de 635,81 del vector. Calculando contra el techo,
  la foto asomaba **250 px de ancho** justo al lado de la pestaña, en los tres formatos, y el
  generador informaba de que estaba tapada.
- **La barbilla se comprueba.** Bajar la figura la lleva hacia el banner, y el banner se dibuja
  ENCIMA de la foto: si la barbilla cruza su techo, el rótulo tapa el rostro. Con esta foto
  quedan 74 · 58 · 77 px de aire. Si no quedara, no se baja y se avisa.

> ⚠️ Las dos vías **tapan el síntoma, no arreglan la foto**. La respuesta buena sigue siendo
> pedir un retrato de medio cuerpo. El aviso del generador lo dice cada vez.

---

### 13. La cabeza no llega al titular — cerrado el 13-ago-2026

**Lo decidió Piero sobre las piezas, no sobre una regla:** de las 21 de `04 Marca/casos-de-foto/`
eligió dos como las mejores terminaciones y sobre una de ellas dijo «**en la que tiene los brazos
cruzados, la cabeza no debe llegar a la frase de "tu primera computadora con IA"**».

El número sale de comparar esas dos piezas, no de ojo:

| Pieza | Coronilla | Última línea del titular | |
|---|---|---|---|
| plano corto · cuadrado (la que le gustó) | y=287 | y=281 | **6 px por debajo** ✓ |
| brazos cruzados · retrato (la que mandó corregir) | y=143 | y=376 | **233 px por encima** ✗ |

Así que el **suelo de la coronilla es la línea de base del último renglón del titular**. Es un
suelo, no un valor: si algo baja más la figura —el caso del busto—, manda ese.

| Formato | Coronilla de defecto | Suelo nuevo |
|---|---|---|
| retrato | 10,6 % (y=143) | **27,8 %** (y=376) |
| cuadrado | 12,0 % (y=130) | **26,0 %** (y=281) |
| historia | 30,0 % (y=576) | **30,4 %** (y=583) |

Con `--coronilla` manda el número que se dé: es un ajuste a mano y no se pisa.

**Qué se movió al aplicarlo**, medido sobre las 21 piezas de casos-de-foto: el suelo entra en las
21 (todos los defectos estaban por encima del titular), pero **el resultado final sólo cambia en
las fotos que no se bajaban por otra razón**. Las tres del caso 1 acaban en la misma coronilla que
antes —39,5 · 41,7 · 27,5 %—, porque la regla del busto ya las llevaba más abajo. Y las 21 siguen
con **0 caras tapadas por el banner**.

> ⚠️ Depende del LARGO del titular: en historia el titular ocupa 2 renglones y el suelo queda en
> el 30,4 %, casi igual que el defecto. Con un titular de 4 renglones el suelo bajaría bastante
> más. Es lo correcto —la regla es «debajo del texto», no «en tal porcentaje»— pero significa que
> el plano de la foto se mueve al reescribir el titular.

**Corregido el 16-ago-2026, dos cosas que dejaban la regla a medias:**

1. Los **8 px de aire** estaban puestos en la CONDICIÓN y no en el RESULTADO, así que la coronilla
   caía clavada en la línea de base. Medido en las tres piezas de historia que fallaban: y=583,00
   · 583,29 · 583,50 contra una línea de base en 583.
2. Encima de la coronilla «dura» (alfa>128) está la **pluma del recorte**, y se ve MULTIPLICADA
   por la escala de la pieza. La foto de un panel va ampliada 2,94× y sus 2 px de pluma son 6 px
   metidos entre las últimas letras del titular. Por eso el suelo ahora depende de la escala:
   `y_fin_tit + 8 + pluma × escala`, con la pluma medida en `encuadre.coronilla_suave`.

Antes: 3 piezas con 107-466 px de foto dentro del anillo del titular, crónicas desde el 13-ago.
Después: **0 px en las 40**.

---

### 14. Las dos reglas del 16:9 — cerrado el 13-ago-2026

Sobre el pase de las 7 fotos por el flyer 16:9, Piero cerró dos reglas en una frase cada una:

**«La cara no debe pasar de la línea de LUNES DE PUYADORES.»** El alto de la CARA —la caja de
Vision, no la coronilla— arranca en la línea de base del antetítulo (`TIT_BASE = 300`). La figura
se baja lo que haga falta; nunca se sube. Medido en las 7: bajó 125-153 px y el alto de la cara
queda en y=298-305.

**«La foto no debe estar por detrás de los textos.»** Cero solape. Correr la figura a la derecha
no siempre alcanza —faltaban 136 px con el brazo extendido y 165 con el recorte sucio—, así que
cuando no alcanza se **encoge la cabeza** hasta que despeja: al 85 % y al 80 % respectivamente.
La misma regla entró en el vertical (el brazo extendido encoge al 95 %). Una figura más pequeña
es un compromiso; una figura por debajo del texto es un defecto, y hasta hoy salía publicada.

**El fallo que habría dejado muerta la segunda regla:** `--foto-centro` valía `0.253` por defecto,
así que `not a.foto_centro` era **siempre falso** y la corrección no habría corrido nunca. Pasó a
`None` y el defecto se resuelve dentro. Regresión: el 16:9 publicado de Puyadores, que lleva el
flag a mano, sale con el `<image>` en las mismas coordenadas exactas (993, 203, 689×730).

Y el suelo de la coronilla del vertical (decisión 13) pasó a llevar **8 px de aire** bajo la línea
de base, que es lo que tenía la pieza que Piero eligió (6 px). A ras, el pelo se metía entre las
últimas letras del titular: 107 px medidos en historia.

**Cómo se comprueba**, sin fiarse del registro del generador: `04 Marca/casos-de-foto/verificar.py`
compara cada pieza contra la misma pieza sin foto, engorda la tinta del texto 5 px y cuenta
píxeles de foto en ese anillo — el texto va encima, así que si la foto estuviera detrás asomaría
por los huecos de las letras. Último pase: **25 de 28 a cero**; las 3 de historia dan 107-205 px
en la franja de 5 px bajo la línea de base, que es el borde suave del pelo (comprobado en el zoom:
hay blanco entre el texto y la cabeza).

> ⚠️ **Tres versiones de ese comprobador midieron mal antes de dar una buena**, y están escritas
> en su cabecera para no repetirlas. La que las descartó todas fue la **prueba negativa**: forzar
> una pieza mala con `--foto-centro` y exigir que la marque. La marca con 7.231 px.

---

### 15. Un busto se apoya en algo — cerrado el 16-ago-2026

Viendo el 16:9 y la historia de la foto del caso 1, Piero cerró el movimiento que faltaba:
**«el busto puede ir más grande y hacer límite lo más bajo posible, para que no parezca mal
montada»**, y en el vertical, **«un poco más grande la imagen y mejor ajustada»**.

El defecto es medible y salía publicado: una foto de busto tiene 1,6 cabezas de alto y la
composición pide 3-4, así que el **corte recto del pecho** queda dentro de la pieza con la forma
azul vacía debajo. En el 16:9 caía en y=733 con 299 px de azul hasta la barra del pie; en la
pieza publicada de Puyadores está en y=932.

**En el 16:9 la figura se apoya en la BARRA DEL PIE**, que es lo único que se dibuja después de
la foto. Primero se BAJA, que no cuesta tamaño, y sólo se CRECE lo que falte. El tope de bajar es
duro: el banner del expositor se dibuja encima de la foto, así que la barbilla no cruza su techo
—3 % del alto de aire— o el rótulo taparía el rostro. Con eso el tamaño no se tantea, se despeja:
del mentón al canto hay *(perfil_y1 − barbilla)* px de foto y tienen que cubrir del tope al suelo.
Medido en la foto del caso 1: baja 85 px, se hunde otros 77, y la cabeza pasa del 30 % al 46 % del
alto. Caso 6 (plano corto) llegó al suelo **sólo bajando**, sin crecer.

**En el vertical la figura crece mientras el banner siga pudiendo taparle el canto ENTERO**, que
es el límite de verdad: el ancho de la pastilla. Se le permite correrse a la izquierda lo justo
para que el canto quepa, nunca a la derecha. Cuatro topes duros: el titular por arriba, la
barbilla por abajo, el ancho del banner, y no montarse con ninguna franja de texto. En historia
la cabeza pasa del 15 % al 20,2 % del alto y el eje del 70 % al 61,9 % del ancho; en retrato del
21 % al 28,4 %; en cuadrado del 24 % al 27,6 %. Si ninguna talla mayor esconde el canto entero,
se queda la de siempre — que es lo que llevan las piezas publicadas.

**Dos defectos que aparecieron por el camino:**

- El aviso de «la figura sobresale N px por la derecha del banner» medía la **tinta global** en
  vez del **canto**. Cantaba 10 px de sobrante en piezas que tenían el canto entero escondido.
  Son cosas distintas: en una figura de cuerpo entero la tinta global la marcan los brazos y el
  canto son los pies, 25 veces más estrecho (1.195 px contra 46 en `5-recorte-sucio`).
- En cuadrado, el paso del recorte corría la figura a la derecha **después** de colocarla y
  deshacía el trabajo: 117 px de canto a la vista. Ahora la búsqueda comprueba el recorte
  **dentro**, y descarta las tallas que dejarían el rostro fuera de la silueta.

**Cómo se comprueba**, sin fiarse del generador: `verificar.py` ganó `canto_recto()`. Un corte de
pecho es un salto de color fuerte en la MISMA fila a lo largo de cientos de columnas; un hombro
de verdad es diagonal y reparte ese salto entre muchas filas. Se cuenta fila a fila, saltando el
banner y las filas de la barra.

> ⚠️ **Dos versiones de ese detector midieron mal.** La primera comparaba contra el arte sin foto
> y daba «limpio» en las 28, la mala incluida — el modelo sin foto pone un velo blanco al 10 %
> sobre todo el panel, así que las 950 columnas difieren de arriba abajo. La segunda contaba
> cualquier salto y marcaba una **camisa de cuadros** (105 columnas en y=863 del caso 4): sus
> líneas horizontales cruzan cientos de columnas igual que un corte. La buena exige además que
> lo de debajo del salto sea **azul liso del panel**.
> Validada en las dos direcciones con **tres controles reales**: la pieza publicada (244 columnas
> en y=932), el estado anterior a esta decisión (200 en y=733) y la misma pieza con el
> automatismo apagado (133 en y=596). Las 7 nuevas dan 46 columnas como mucho.

**Y el detector se metió DENTRO del generador el mismo día**, al pasar tres fotos nuevas por el
sistema. `flyer.py`, cuando saca el PNG con foto, se lo mide a sí mismo y avisa. Hace falta porque
el modelo no puede ver este defecto: el generador coloca la figura por el píxel más bajo de cada
columna, así que una foto de un panel —con una fila de butacas cortada en horizontal a media
altura— le parece que llega al suelo. En las 10 fotos del banco el aviso salta **una sola vez**,
en la única que tiene el defecto: 117 columnas en y=972. Es la comprobación de frente 7 aplicada
a las fotos: lo que el modelo no puede ver, se mide sobre el resultado.

---

## ⏳ Abiertas

### 16. Las reglas de fotografía son propuesta mía

Nadie las ha escrito. Lo que puse (sección «Fotografía» de DESIGN.md): foto real de la comunidad, velo azul
al 72% cuando lleva texto encima, y nunca tapar caras. Es coherente con lo que ya se hace,
pero conviene que el diseñador lo confirme o lo cambie.

### 17. Las reglas de co-marca están deducidas, no escritas

El lockup Enlata × IAvanza (sección «Co-marca» de DESIGN.md) lo construí igualando por **altura de caja
alta** y poniendo Enlata primero. Está deducido de piezas anteriores. Falta que alguien
diga si el orden y la proporción son los correctos.

---

## 📋 Lo que todavía no existe

| | Qué falta | Por qué importa |
|---|---|---|
| 🟠 | **Vector oficial actualizado de el equipo de la comunidad** | El `.ai` que mandó son elementos sueltos, no el manual. Y su hoja de colores dice `#0262E5` mientras su lockup está en `#0572DD`: con el archivo maestro eso se cierra de una vez. |
| 🟡 | **Estados de UI** | Si el sistema va a tocar web o app: hover, foco, deshabilitado, error. |
| 🟡 | **Animación** | Hay dos PNG «para animar» (isotipo y rayo) pero ninguna regla: duración, curva, cuándo entra el logo. La cortina ya existe en `01 Video/edicion de videos/iavanza-logo-cortina`. |
| 🟡 | **Apuntar el pipeline de vídeo aquí** | `01 Video/iavanza-webinar/` sigue leyendo su propia copia de los assets. Se cambia con la variable `IAVANZA_ASSETS_DIR`, pero hay que probarlo antes. |
