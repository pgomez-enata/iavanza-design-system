---
name: iavanza
description: >-
  Genera cualquier pieza gráfica de IAvanza y de la co-marca Enlata × IAvanza
  desde su sistema de diseño: flyers de evento (16:9, historia, retrato,
  cuadrado), carruseles de Instagram y LinkedIn, presentaciones y decks,
  certificados por lote, fondos virtuales y láminas de Zoom, recap de después
  del evento, firma de correo, correos, iconos, logos y lockups de las 13
  comunidades. Úsala SIEMPRE que Piero pida un flyer, un carrusel, un deck, un
  certificado, un recap, una portada, un fondo de Zoom, una firma o «una pieza»
  de IAvanza o de Enlata; cuando pregunte por el azul de la marca, un color, la
  tipografía, un icono, el logo, la zona segura o el tono de voz; o cuando haya
  que auditar si una pieza cumple la marca — aunque no diga «skill». Para editar
  VÍDEO usa `enlata-iavanza-reels`, y para invitaciones a la Dominicana Tech
  Week, `invitacion-dtw`.
---

# IAvanza — sistema de diseño co-marca

El sistema es **`tokens.json` + 15 scripts en Python** que generan todas las piezas y se
auditan solas. Tú no dibujas: escribes el contenido y llamas al generador que toca.

## ⚠️ Este es el paquete público

Vienes del repo [pgomez-enata/iavanza-design-system](https://github.com/pgomez-enata/iavanza-design-system). El motor viaja DENTRO de este plugin,
así que funciona sin nada más instalado: `python3 build.py doctor` te dice si falta alguna
herramienta del sistema.

Dos cosas que NO viajan, a propósito:

- **El contacto** está con valores de ejemplo («Tu Nombre», `nombre@ejemplo.org`). Copia
  `tokens/contacto.local.json.ejemplo` a `tokens/contacto.local.json`, pon los tuyos y corre
  `python3 build.py`. Ese fichero no entra en git.
- **Los nombres de las personas** de cada comunidad se quitaron. Son voluntarios reales y
  nadie les preguntó si querían salir en un repo público.

**Los logotipos son marca registrada de la Fundación Enlata y NO están bajo la licencia MIT
del código.** Están aquí para que el sistema funcione y se pueda auditar, no para que se
usen en material de terceros. Lee `LICENSE` antes de publicar nada con ellos. Si vas a usar
el sistema para tu propia organización, sustituye `logo/` por tu marca: el motor está hecho
para eso.

**Fotografía y Co-marca son propuestas, no norma.** Las escribió Claude a partir de lo que ya
se hacía; el diseñador de la marca todavía no las ha revisado. Cuando una pieza dependa de
esas dos secciones, dilo en voz alta en vez de darlas por cerradas.

## Dónde vive el motor

El sistema **no viaja dentro de esta skill a propósito**: vive en el workspace de Piero, que es
donde él lo edita. Una copia aquí dentro se separaría de la buena en la primera corrida, y
entonces habría dos verdades. Se resuelve en este orden:

1. `$IAVANZA_DIR`
2. `${CLAUDE_PLUGIN_ROOT}` — la carpeta de este plugin, que ES el sistema

Contrapartida: en una máquina donde no esté el repo, esta skill no puede generar nada. El
`doctor` de abajo lo dice en la primera línea.

```bash
cd "${IAVANZA_DIR:-${CLAUDE_PLUGIN_ROOT}}"
python3 build.py doctor
```

Corre eso **antes de la primera pieza de la sesión**. Comprueba `rsvg-convert`, `swiftc`, los
paquetes y los ficheros del repo, y dice el comando de instalación de lo que falte. Los
generadores lo comprueban también solos y se paran **antes de escribir nada**.

## Reglas de oro — feedback permanente de Piero, no se re-preguntan

1. **El azul de la marca es `#0262E5`.** `#0572DD` es el **segundo tono** y sigue en uso (el
   diseñador usa los dos a la vez en la silueta del rayo); no está retirado. Nada de colores
   inventados: si no está en `tokens.json`, no existe.
2. **Logos completos, nunca recortados.** IAvanza = isotipo **+ palabra**. Enlata = wordmark
   «EN LATA.». ⛔ La **pastilla índigo de Enlata está RETIRADA** y la auditoría avisa si vuelve.
3. **El texto nunca tapa un rostro.** No es preferencia: es regla. En las piezas con foto lo
   comprueba Vision, y si no puede comprobarlo lo dice con esas palabras — un «no encontré
   caras» y un «no pude mirar» no son lo mismo.
4. **La zona segura de 1080×1920 es 269 px arriba y 400 abajo**, y es la banda que la interfaz
   **tapa**: ahí no va contenido. El color —silueta, fondos, barra de remate— sí puede sangrar.
   Leer ese número al revés ya causó dos fallos; el sitio del logo es *debajo* de la banda.
5. **Lo ya publicado no se retoca.** Piero, 2-ago-2026: todo lo nuevo sale del sistema; las
   piezas en la calle se quedan como están, aunque lleven el azul viejo.
6. **Tono semiformal y directo.** Tú y nunca usted, frases cortas, presente e imperativo, el
   beneficio antes que la herramienta.
7. ⛔ **Nunca se menciona dinero recaudado ni capital semilla** en ninguna pieza ni en ningún
   post. Regla permanente, sin excepciones.
8. **Ninguna cifra sin fuente.** Asistencia, alcance, inscritos: se señala de dónde sale o se
   dice que no se tiene. Un número que suena bien es el fallo más caro, porque sale publicado.
9. ⛔ **La skill genera; Piero publica.** No se publica, no se envía, no se borra, no se crea
   ningún código sin que él lo confirme.

## Qué generador para qué pieza

Todos aceptan `--plantilla` para ver la pieza en blanco, y todos llaman a la auditoría al
terminar. Los saltos de línea se fuerzan con « | ».

| Pieza | Comando |
|---|---|
| Flyer de evento 16:9 | `python3 flyer.py --antetitulo … --titulo … --fecha "AGOSTO\|06 DE 2026" --hora … --modalidad online --expositor … --foto … --png` |
| El mismo en vertical | `python3 flyer_vertical.py --formato historia\|retrato\|cuadrado …` |
| Carrusel IG/LinkedIn | `python3 carrusel.py --guion mi.txt --nombre finanzas --pdf` |
| Presentación editable | `python3 presentacion.py pptx` |
| Deck exacto en PDF | `python3 presentacion.py deck --guion mi.txt` |
| Certificados por lote | `python3 certificado.py --lote asistentes.csv --evento … --fecha … --horas 2 --pdf --unido` |
| Kit de webinar | `python3 zoom.py fondos` · `python3 zoom.py laminas --titulo … --qr …` |
| Recap del día después | `python3 postevento.py --evento … --dato "412\|se registraron" --dato "287\|llegaron" --foto …` |
| Firma de correo | `python3 firma.py` (marca Enlata; `--comarca` para Enlata × IAvanza) |
| Correos de convocatoria | `python3 correo.py` (el texto vive fuera: `--contenido` o `IAVANZA_TEXTO_GEW`) |
| Regenerar el sistema | `python3 build.py` |
| ¿Se puede publicar esto? | `python3 prepublicar.py <carpeta>` · `--autoprueba` para probar el escáner |
| Armar el repo público | `python3 empaquetar.py --repo USUARIO/REPO` (**no publica**) |

**El contacto no se escribe a mano en ningún sitio.** Está en `tokens.contacto` y se lee con
`piezas.contacto()`. Para datos propios, `tokens/contacto.local.json` (copia el `.ejemplo`),
que no entra en git ni en el sello. Medido: cambiar un teléfono mueve **47 ficheros**.

**El contenido de carruseles y presentaciones se escribe, no se maqueta.** El formato de guion
está en `guion.py` y se saca una plantilla con `--plantilla-guion`. Cada lámina empieza por
`:: tipo`. Los tipos con foto (`foto`, `foto-texto`, `ponente`, `galeria`) eligen solos el lado
del texto buscando dónde no haya caras.

**Titular de los flyers**: `--antetitulo` va **en azul** y `--titulo` en ink, en los dos
formatos. En 16:9 el arranque ocupa su línea; en vertical los dos colores van seguidos en la
misma frase, y el corte cae donde cambia el color.

## Antes de entregar

```bash
python3 auditoria.py --todo        # las 14 reglas duras sobre el sistema entero
```

Cada generador ya la corre sobre su pieza. **Un resultado vacío no es una respuesta**: si la
auditoría no dijo nada, comprueba que corrió. La revisión visual con modelo se enciende cuando
Piero haya hecho `/login` una vez; hasta entonces corren sólo las reglas duras y **se dice**.

**Y se mide, no se estima.** Nada de «debería caber» ni «se ve bien»: si la pieza se ve, se
oye o se imprime, va un número en la entrega. El fichero es el entregable: se manda, no se
describe.

## Si vas a tocar el sistema

Tres pasos, en este orden. Sin esto, cambiar un token deja 500 ficheros regenerados sin saber
cuáles se movieron:

```bash
python3 build.py sello        # 1. foto del estado actual
python3 build.py              # 2. tu cambio, y regeneras
python3 build.py regresion    # 3. qué se movió, pieza por pieza
```

Cambiar una frase del endcard, por ejemplo, mueve exactamente 3 ficheros. Si el radio es mayor
de lo que esperabas, el cambio tocó de más.

`sello` **construye antes de sellar**. No es opcional: sellar sin construir guarda una salida
rancia y al día siguiente aparece un «cambio» que nadie hizo. `--rapido` lo salta sólo si
acabas de correr el build tú mismo.

## Si te piden compartir el sistema

`python3 empaquetar.py --repo USUARIO/REPO` deja un repo público listo en
`_salida/iavanza-publico/`: sanea todo lo que `tokens.meta.privado` declara privado —el
contacto, el RNC, los **23 nombres** de las personas de cada comunidad, las rutas de disco—,
regenera dentro del paquete, y al final corre `prepublicar.py` sobre el resultado. **Si
encuentra algo, se para.**

**No publica, y no se publica por él.** Crear el repo, hacer el commit y el push son de Piero:
un repo público guarda el historial, así que un dato que se sube y se borra sigue ahí. Se le
dan los comandos y se espera.

Los **logotipos son marca de la Fundación Enlata y no están bajo la licencia MIT del código**.
Si una pieza o un paquete los va a repartir, se dice.

**`tokens.json` es lo único que se edita a mano.** Todo lo demás se genera. Y una regla del
propio sistema: las secciones de `DESIGN.md` se citan **por nombre**, nunca por número — ya se
rompieron las referencias tres veces al insertar una sección.

## Los documentos del repo

| | |
|---|---|
| `DESIGN.md` | la especificación normativa. Colores, tipografía, logo, formatos, zona segura, entorno, tono |
| `DECISIONES.md` | lo cerrado (con la frase de Piero), lo abierto y lo que no existe |
| `INVENTARIO.md` | de dónde salió cada cosa y qué se cambió, con el motivo |
| `LEEME.md` | el índice, en lenguaje de a pie |

## Lo que decide Piero, no la skill

Tono, precio, prioridad, qué marca y qué se publica. Se le preparan las opciones con su
consecuencia y se espera. Y siguen abiertas dos reglas que **son propuesta mía, no norma**:
las de **Fotografía** (velo al 72 %, nunca tapar caras) y las de **Co-marca** (orden y
proporción Enlata × IAvanza). Están deducidas de piezas anteriores y falta que el diseñador las
confirme: si una pieza depende de ellas, dilo.
