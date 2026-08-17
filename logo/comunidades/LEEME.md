# Lockups de comunidad

**13 comunidades × 5 piezas vectoriales.** Actualizado el **7-ago-2026**: entraron
**IA Human** e **IA Teachers**, y con ellas Puyadores quedó renumerada de la 11 a la 13.

Esta carpeta es la del **sistema de diseño**: es de la que leen `zoom.py`, `carrusel.py` y
`build.py`. La que se le manda a cada Champion es otra —
`una carpeta local`— y trae además PNG, avatares de WhatsApp y un
`LEEME.txt` por comunidad. **Las dos tienen los mismos archivos, byte a byte.**

## Qué hay aquí

```
lockup-<comunidad>*.svg      ← 13 × 4 variantes
isotipo-<comunidad>.svg      ← 13, más 4 en su variante -oscuro
_png/                        ← los mismos en PNG con fondo transparente (2400 / 1200 px)
_contacto-13-lockups.png     ← las trece de un vistazo. La escribe `build.py logo`
```

| Archivo | Cuándo se usa |
|---|---|
| `lockup-<comunidad>.svg` | **El oficial.** Isotipo en el color de la comunidad + nombre en gris. Fondo claro. |
| `lockup-<comunidad>-blanco.svg` | Todo blanco. **Es el oficial para fondo oscuro**, foto o azul de marca. |
| `lockup-<comunidad>-oscuro.svg` | Isotipo en color + nombre en blanco. Para fondo oscuro cuando quieres que se vea tu color. |
| `lockup-<comunidad>-mono.svg` | Todo gris. Impresión a un solo color, sellos, documentos. |
| `isotipo-<comunidad>.svg` | Sólo la «iA» en el color. Avatar de WhatsApp, favicon, marca de agua. |

> **Ojo con el nombre:** el isotipo **ya es la «iA»**. El lockup se lee «iA DESIGN», no
> «iA IA Design». Cuando pongas el logo, no vuelvas a escribir «IA» al lado.

## Las 13

| # | Comunidad | Clave en tokens | Color | Sobre oscuro | Champions |
|---|---|---|---|---|---|
| 01 | IA Design | `design` | `#CF5BE8` | — | — |
| 02 | IA Social | `social` | `#FF5B5C` | — | — |
| 03 | IA Automate | `automate` | `#F2CA06` | — | — |
| 04 | IA Desarrolla | `desarrolla` | `#652FC1` | `#9069D2` | — |
| 05 | IA Datos | `datos` | `#02B57E` | — | — |
| 06 | IA Maker | `maker` | `#FB9800` | — | — |
| 07 | IA Finance | `finance` | `#20A03F` | — | — |
| 08 | IA JCI | `jci` | `#183170` | `#6F7EA6` | — |
| 09 | IA Safety | `safety` | `#00BBDA` | — | — |
| 10 | IA Legal | `legal` | `#02665C` | `#3D8A82` | — |
| 11 | **IA Human** | `human` | `#EF0582` | — | **por definir** |
| 12 | **IA Teachers** | `teachers` | `#CA5B0E` | — | **por definir** |
| 13 | Puyadores | `puyadores` | `#0262E5` | `#2D7DE9` | Piero · el equipo de la comunidad |

Los colores salen todos de `tokens/tokens.json → color.comunidades`, que es la fuente de
verdad. Esta tabla es una copia: si no cuadran, manda el JSON.

- **Puyadores no tiene color propio.** Su token dice `hereda_de: primario`: es el azul de la
  marca y cambia con él. Por eso hoy es `#0262E5` y no el `#0572DD` del kit del 1-ago.
- **Los dos colores nuevos se eligieron midiendo**, no a ojo: ΔE2000 ≥ 19 contra las once
  anteriores, ≥ 3:1 sobre blanco y sobre el navy, y mismo brillo y croma que la familia. El
  barrido está en `03 Comunidades/_generador/colores.py`; el detalle, en DESIGN.md §1.3.
- **`sobre_oscuro` se mide contra el ink `#353535`**, no contra el navy: es la superficie
  oscura más clara y por tanto el peor caso. IA Human e IA Teachers quedan en 2.93 y **no**
  llevan variante; el porqué está escrito en
  `tokens.json → color.comunidades._pendiente_sobre_oscuro`.

## Cómo se rehace esto

El **isotipo** lo genera `build.py logo` recoloreando `logo/iavanza-isotipo.svg`. El
**lockup no**: lleva el nombre trazado con la geometría medida del vector oficial y lo hace
`una carpeta local`, que necesita
`uharfbuzz` — una dependencia que el sistema no exige, y por eso vive fuera. `build.py logo`
**avisa** si una comunidad de los tokens se quedó sin sus lockups.

```bash
python3 lockup.py verificar    # regenera los lockups ya entregados y los compara
```

Los cuatro números que salen medidos del vector (`IAvanza Final.pdf`, la página de las 11
divisiones):

1. **El nombre va alineado ABAJO con el isotipo.** La línea base de las letras cae
   exactamente en el borde inferior de la «iA» — no van centrados. El isotipo sobresale
   por arriba porque es más alto que las mayúsculas. Si los centras, se nota.
2. **El tamaño de letra es 1,07585 × el alto del isotipo.**
3. **El interletrado es −100** (el «tracking −100» de Illustrator), o sea bien apretado.
   Este es el que más se escapa: sin él el nombre sale **10 % más ancho** y el logo no
   parece de la misma marca.
4. **La pluma del texto arranca en x = 173,976**, con el isotipo escalado a alto 100.

Y una regla que se pasa por alto: **el isotipo ya contiene una «A»**. Por eso el oficial
compone AUTOMATE como «iA» + «UTOMATE» — se lee **iAUTOMATE**, con una sola A. Cualquier
comunidad nueva cuyo nombre empiece con A se arma igual.

## Reglas de uso

- **Espacio libre:** deja alrededor del logo al menos la altura del isotipo.
- **Tamaño mínimo:** por debajo de ~120 px de ancho usa sólo el `isotipo-`, no el lockup.
- **Escala por el ISOTIPO, no por el ancho.** Los 13 comparten alto de `viewBox` pero su
  ancho va de 346 unidades en JCI a 943 en DESARROLLA: a un ancho fijo, el isotipo sale
  entre 40 px y 109 px. La cuenta la hace `piezas.alto_para_isotipo()`.
- **No deformes** (mantén la proporción), no rotes, no rellenes el hueco triangular de la «A».
- **IA Automate es amarillo** (`#F2CA06`): sobre blanco casi no se ve. Para fondo claro usa
  la versión `-mono`, o ponle un fondo oscuro detrás.
- El texto «IAvanza» siempre aparece en tus publicaciones, aunque uses sólo el logo de
  tu comunidad.

## Si necesitas otro formato

Los `.svg` se abren en Illustrator, Figma, Canva (subir → SVG) e Inkscape. El texto ya es
trazo, así que se ve igual en cualquier computadora aunque no tenga la fuente Archivo.

---
*Generado desde `logo/.ia-mark.pathdata` + Archivo Variable instanciada en wght=800 /
wdth=112,5 (= SemiExpanded ExtraBold, comprobado contra el subset del PDF oficial:
coincidencia exacta de anchos).*
