#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
piezas.py — los bloques con los que se arma cualquier pieza de IAvanza.

Todo el texto se convierte a TRAZO en Archivo (ver texto.py), así que las piezas se ven
igual en cualquier máquina y no dependen de que la fuente esté instalada.

    from piezas import Pildora, Banner, envolver
    p = Pildora("fecha", ["AGOSTO", "06 DE 2026"])
    svg, ancho = p.svg(x=0, y=0, alto=58)
"""

from pathlib import Path
import base64, json, re, sys
from texto import Texto

RAIZ = Path(__file__).resolve().parent
TOK  = json.loads((RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))
PRIM = {k: v["hex"] for k, v in TOK["color"]["primitivos"].items()}
ROLE = {k: PRIM[v["ref"]] for k, v in TOK["color"]["roles"].items() if not k.startswith("_")}

XBOLD   = Texto(RAIZ / "fuentes" / "Archivo-ExtraBold.ttf")
BOLD    = Texto(RAIZ / "fuentes" / "Archivo-Bold.ttf")
REGULAR = Texto(RAIZ / "fuentes" / "Archivo-Regular.ttf")


def contacto(clave=None, por_defecto=""):
    """Los datos de contacto, de `tokens.contacto` con `tokens/contacto.local.json` encima.

    ⭐ UN solo sitio. Antes el correo y el teléfono estaban a mano en correo.py y en firma.py,
    y de ahí horneados en 51 plantillas: cambiar un teléfono eran 51 ediciones y una de ellas
    se te olvidaba. `contacto.local.json` existe para que cualquiera use el sistema con sus
    propios datos sin editar la fuente de verdad — y por eso NO entra en git.
    """
    global _CONTACTO
    if _CONTACTO is None:
        _CONTACTO = {k: v for k, v in TOK.get("contacto", {}).items() if not k.startswith("_")}
        local = RAIZ / "tokens" / "contacto.local.json"
        if local.exists():                       # pisa solo las claves que traiga
            try:
                _CONTACTO.update({k: v for k, v in json.loads(
                    local.read_text(encoding="utf-8")).items() if not k.startswith("_")})
            except json.JSONDecodeError as e:
                raise SystemExit(f"tokens/contacto.local.json no es JSON válido: {e}\n"
                                 f"Arréglalo o bórralo; sin él se usan los de tokens.json.")
    if clave is None:
        return dict(_CONTACTO)
    return _CONTACTO.get(clave, por_defecto)


_CONTACTO = None


def zona_segura(w=1080, h=1920):
    """(arriba, abajo) en px que la interfaz de la plataforma tapa, para un lienzo vertical.

    ⭐ El número vive en UN solo sitio: `tokens.zona_segura`. Antes estaba declarado en cinco
    con tres valores distintos, y el generador era más permisivo que el auditor. Cualquier
    lienzo que no sea 1080×1920 no tiene interfaz encima y devuelve (0, 0).
    """
    if (w, h) != (1080, 1920):                 # el único lienzo con interfaz encima
        return (0, 0)
    z = TOK["zona_segura"]["vertical_1080x1920"]
    return (z["arriba"], z["abajo"])


def envolver(cuerpo, w, h, titulo="IAvanza", cabecera=""):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n{cabecera}'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}">\n<title>{titulo}</title>\n{cuerpo}\n</svg>\n')


def inline(ruta, prefijo, x=0.0, y=0.0, ancho=None, alto=None):
    """Incrusta un SVG dentro de otro con <svg> anidado: viewport propio y recorte."""
    ruta = Path(ruta)
    s = ruta.read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([\d.\s-]+)"', s).group(1)
    vw, vh = [float(t) for t in vb.split()][2:]
    cuerpo = s[s.index(">", s.index("<svg")) + 1: s.rindex("</svg>")]
    for pat in ("glyph-", "clip-", "surface", "pts", "fade", "pt-"):
        cuerpo = cuerpo.replace(f'id="{pat}', f'id="{prefijo}{pat}')
        cuerpo = cuerpo.replace(f'href="#{pat}', f'href="#{prefijo}{pat}')
        cuerpo = cuerpo.replace(f'url(#{pat}', f'url(#{prefijo}{pat}')
    if alto and not ancho:
        ancho = alto * vw / vh
    ancho = ancho or vw
    alto = alto or ancho * vh / vw
    return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{ancho:.1f}" height="{alto:.1f}" '
            f'viewBox="{vb}" overflow="visible">{cuerpo}</svg>')


_RATIO_ISOTIPO = {}


def alto_para_isotipo(ruta, isotipo_px):
    """Qué alto hay que darle a un lockup para que su ISOTIPO mida `isotipo_px`.

    Los lockups hay que escalarlos por el isotipo, no por el ancho total. Los 11 de comunidad
    comparten alto de viewBox (101.29) pero su ancho va de 346 unidades en JCI a 943 en
    DESARROLLA: puestos todos a un ancho fijo de 380 px, el isotipo salía entre 40 px
    (desarrolla) y 109 px (jci) — 2,7× de diferencia en el único elemento de la marca que no
    debe cambiar nunca. El isotipo es el primer hijo del SVG en todos ellos.
    """
    ruta = Path(ruta)
    clave = str(ruta)
    if clave not in _RATIO_ISOTIPO:
        import subprocess, tempfile, os
        import xml.etree.ElementTree as ET
        from PIL import Image
        NS = "{http://www.w3.org/2000/svg}"
        s = ruta.read_text(encoding="utf-8")
        vb = re.search(r'viewBox="([\d.\s-]+)"', s).group(1)
        vh = [float(t) for t in vb.split()][3]
        raiz = ET.fromstring(re.sub(r"<\?xml[^>]*\?>|<!--.*?-->", "", s, flags=re.S))
        primero = ET.tostring(list(raiz)[0], encoding="unicode").replace("ns0:", "").replace(
            ":ns0", "")
        with tempfile.TemporaryDirectory() as d:
            p, o = os.path.join(d, "i.svg"), os.path.join(d, "i.png")
            open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">'
                               f'{primero}</svg>')
            subprocess.run(["rsvg-convert", p, "-h", "400", "-o", o], check=True)
            im = Image.open(o).convert("RGBA")
            caja = im.split()[-1].getbbox()
        _RATIO_ISOTIPO[clave] = (caja[3] - caja[1]) / im.size[1] if caja else 1.0
    return isotipo_px / _RATIO_ISOTIPO[clave]


# ─────────────────────────────────────────────────────────────────── píldora
class Pildora:
    """Icono a la izquierda + una o dos líneas de texto.

    Proporciones medidas sobre la composición real (flyer del webinar de Cenntro):
    el bloque de texto de dos líneas mide lo mismo de alto que el icono, la caja alta
    es 0.43 del icono y el aire entre icono y texto 0.30.
    """
    CAP        = 0.43     # caja alta / alto del icono
    GAP        = 0.30     # aire icono → texto
    INTERLINEA = 0.57     # de línea base a línea base

    def __init__(self, icono, lineas, peso=800):
        self.icono = icono
        self.lineas = [l for l in lineas if l]
        self.fuente = {800: XBOLD, 700: BOLD, 400: REGULAR}[peso]

    def medir(self, alto):
        cap = alto * self.CAP
        tam = self.fuente.tam_para_caja_alta(cap)
        anchos = [self.fuente.ancho(l, tam) for l in self.lineas]
        return alto + alto * self.GAP + max(anchos), tam, cap

    def svg(self, x, y, alto, color_icono=None, color_texto=None):
        color_icono = color_icono or ROLE["primario"]
        color_texto = color_texto or ROLE["texto"]
        ancho, tam, cap = self.medir(alto)
        tx = x + alto + alto * self.GAP
        inter = alto * self.INTERLINEA
        partes = [inline(RAIZ / "iconos" / f"{self.icono}.svg", f"p{self.icono}-", x, y, alto, alto)]
        if len(self.lineas) == 1:
            bases = [y + alto / 2 + cap / 2]
        else:
            bases = [y + cap + i * inter for i in range(len(self.lineas))]
        for l, by in zip(self.lineas, bases):
            partes.append(self.fuente.paths(l, tam, tx, by, color_texto))
        g = f'<g>{"".join(partes)}</g>'
        if color_icono != ROLE["primario"]:
            g = g.replace(ROLE["primario"], color_icono)
        return g, ancho


# ─────────────────────────────────────────────────────── banner de expositor
class Banner:
    """Bandera de identificación del ponente. La forma sale tal cual del vector del
    diseñador; el texto se re-tipografía en Archivo y se convierte a trazo."""
    W, H = 1507.07, 635.807
    TAB = ("M 910.054688 94.101562 L 898.300781 169.515625 L 232.113281 169.515625 C 179.734375 169.515625 "
           "134.691406 192.128906 107.5 230.308594 C 107.5 230.308594 136.203125 92.039062 145.761719 45.945312 "
           "C 151.488281 18.328125 174.816406 0.0976562 204.417969 0.0976562 L 825.636719 0.0976562 "
           "C 874.40625 0.0976562 917.296875 47.832031 910.054688 94.101562")
    CUERPO = ("M 1504.703125 251.882812 L 1469.105469 511.230469 C 1451.429688 586.417969 1386.816406 635.515625 "
              "1305.519531 635.515625 L 71.203125 635.515625 C 26.234375 635.515625 -11.019531 587.6875 2.996094 "
              "547.949219 L 89.113281 265.886719 C 93.683594 252.921875 99.902344 241.03125 107.507812 230.339844 "
              "L 107.5 230.308594 C 134.691406 192.128906 179.734375 169.515625 232.113281 169.515625 "
              "L 1434.976562 169.515625 C 1477.441406 169.515625 1513.925781 212.597656 1504.703125 251.882812")
    # caja alta · línea base · x · fuente — medidos en el vector original
    ROL    = (56.75,  120.33, 279.90, BOLD)
    NOMBRE = (110.02, 387.55, 212.60, XBOLD)
    PUESTO = (72.75,  550.61, 212.60, REGULAR)
    # Hasta dónde llega la placa a la altura de cada línea. La forma va inclinada, así que
    # el borde derecho NO es el mismo para las tres: medido sobre TAB y CUERPO con rsvg.
    FIN    = {"rol": 909.04, "nombre": 1493.07, "puesto": 1467.07}
    # El aire que dejó el diseñador a la derecha del texto. Sale de su propia pestaña:
    # «EXPOSITOR» a tamaño nominal acaba en 778.07 y la pestaña en 909.04, o sea 131 unidades.
    # Ese mismo aire se le exige a las tres líneas. (A la izquierda dejó 143.6.)
    AIRE   = 131.0
    # Umbral de AVISO, no de recorte: por debajo de esto el rótulo empieza a costar a tamaño
    # de vídeo y hay que acortar el texto a mano. Pero encoger igual, siempre: derramar tinta
    # oscura sobre el vídeo en directo es peor que un nombre pequeño.
    PISO   = 0.62

    def __init__(self, nombre, puesto, rol="EXPOSITOR", variante="claro"):
        self.nombre, self.puesto, self.rol = nombre, puesto, rol
        self.v = TOK["componentes"]["banner_expositor"]["variantes"][variante]
        self.variante = variante
        self.apretados = []          # las líneas que hubo que encoger, para poder avisar

    def _c(self, ref):
        return PRIM[ref]

    def _ajustar(self, clave, txt, cap, x, fnt, tracking_em):
        """Encoge la línea hasta que quepa en la placa. Devuelve (tam, tracking).

        Sin esto el texto se sale de la placa: en el SVG del componente rsvg lo recorta al
        viewport y el nombre acaba cortado a media palabra; en el rótulo de OBS, que va con
        overflow=visible, se derrama sobre el vídeo en tinta oscura y no se lee. «NOMBRE
        APELLIDO», el propio texto de muestra, se pasaba 392 unidades.
        """
        cabe = self.FIN[clave] - x - self.AIRE
        tam = fnt.tam_para_caja_alta(cap)
        ancho = fnt.ancho(txt, tam, tracking_em * tam / 1000)
        if ancho <= cabe + 1:        # 1 unidad de holgura: el «EXPOSITOR» del diseñador llega justo
            return tam, tracking_em * tam / 1000
        factor = cabe / ancho                 # cabe SIEMPRE; el piso sólo decide si se avisa
        self.apretados.append((clave, txt, ancho / cabe))
        tam *= factor
        return tam, tracking_em * tam / 1000

    def cuerpo(self):
        partes = [f'<path d="{self.TAB}" fill="{self._c(self.v["pestana"])}" fill-rule="nonzero"/>',
                  f'<path d="{self.CUERPO}" fill="{self._c(self.v["cuerpo"])}" fill-rule="nonzero"/>']
        self.apretados = []
        for clave, txt, (cap, base, x, fnt), col in (
                ("rol",     self.rol,    self.ROL,    self._c(self.v["texto_pestana"])),
                ("nombre",  self.nombre, self.NOMBRE, self._c(self.v["texto_cuerpo"])),
                ("puesto",  self.puesto, self.PUESTO, self._c(self.v["texto_cuerpo"]))):
            if not txt:
                continue
            tracking_em = 0.055 * 1000 if fnt is BOLD and txt == self.rol else 0.0
            tam, tracking = self._ajustar(clave, txt, cap, x, fnt, tracking_em)
            partes.append(fnt.paths(txt, tam, x, base, col, tracking=tracking))
        CONSEJO = {"nombre": "Un rótulo de una línea da para unos 13 caracteres: «PIERO GÓMEZ», "
                             "no el nombre completo del registro civil.",
                   "puesto": "Deja el cargo o la empresa, no los dos: «Directora de Innovación» "
                             "o «Banreservas».",
                   "rol":    "Usa una palabra: «EXPOSITOR», «PANELISTA», «ANFITRIÓN»."}
        for clave, txt, veces in self.apretados:
            if veces > 1 / self.PISO:
                print(f"  ⚠  el {clave} «{txt}» se pasa {veces:.1f}× de lo que entra en la placa.\n"
                      f"     Cabe, porque lo encojo al {1/veces:.0%}, pero a ese tamaño cuesta leerlo "
                      f"en vídeo.\n     {CONSEJO[clave]}")
            else:
                print(f"  · el {clave} «{txt}» no cabía: lo encogí a {1/veces:.0%}")
        return "".join(partes)

    def svg(self):
        cab = (f'<!-- GENERADO por flyer.py / build.py — banner de expositor «{self.variante}».\n'
               f'     Texto en Archivo convertido a TRAZO: se ve igual en cualquier máquina.\n'
               f'     Para cambiar el nombre, vuelve a generarlo:\n'
               f'       python3 flyer.py banner "NOMBRE" "Puesto" (variante: {self.variante}) -->\n')
        return envolver(self.cuerpo(), self.W, self.H,
                        f"IAvanza — {self.nombre} ({self.variante})", cab)


# ───────────────────────────────────────────────── ajuste de texto en líneas
def repartir(txt, fuente, tam, ancho_max):
    """Corta el texto en líneas que quepan en `ancho_max`. Respeta los saltos con « | »."""
    salida = []
    for bloque in txt.split("|"):
        palabras = bloque.strip().split()
        if not palabras:
            continue
        linea = palabras[0]
        for w in palabras[1:]:
            if fuente.ancho(f"{linea} {w}", tam) <= ancho_max:
                linea += " " + w
            else:
                salida.append(linea); linea = w
        salida.append(linea)
    return salida


# ────────────────────────────────────── motor de maquetación por columna
def equilibrar(txt, fnt, tam, ancho):
    """Como repartir, pero evitando que la última línea quede con una palabra sola.
    Estrecha la caja poco a poco y se queda con el reparto más parejo que salga
    sin añadir líneas. Se nota sobre todo en los textos centrados."""
    base = repartir(txt, fnt, tam, ancho)
    if len(base) < 2 or "|" in txt:
        return base
    mejor = base
    for k in (0.94, 0.88, 0.82, 0.76):
        pru = repartir(txt, fnt, tam, ancho * k)
        if len(pru) != len(base):
            break
        if len(pru[-1].split()) > len(mejor[-1].split()):
            mejor = pru
    return mejor


def ajustar(txt, fnt, caps, ancho, max_lineas, parejo=False):
    """Busca la caja alta más grande con la que el texto quepa en `max_lineas`."""
    corta = equilibrar if parejo else repartir
    lineas = []
    for cap in caps:
        lineas = corta(txt, fnt, fnt.tam_para_caja_alta(cap), ancho)
        if len(lineas) <= max_lineas:
            return cap, lineas
    return caps[-1], lineas


def pintar(lineas, fnt, cap, x, y, color, interlinea=1.42, centrado=False, tracking=0.0):
    """Pinta las líneas desde la primera línea base `y`. Devuelve (paths, y de la última)."""
    tam, out = fnt.tam_para_caja_alta(cap), []
    tr = tracking * tam
    for i, l in enumerate(lineas):
        px = x - fnt.ancho(l, tam, tr) / 2 if centrado else x
        out.append(fnt.paths(l, tam, px, y + i * cap * interlinea, color, tracking=tr))
    return "".join(out), y + (len(lineas) - 1) * cap * interlinea


def tam_para_ancho(fnt, txt, ancho):
    em = fnt.ancho_em(txt)
    return ancho * fnt.upem / em if em else 100


class Col:
    """Una columna que se va apilando sola. Empieza arriba en y=0, así el bloque entero
    se puede centrar o pegar abajo después, sin recalcular nada."""

    def __init__(self, ancho, x=0.0, centrado=False):
        self.p, self.y, self.ancho, self.x, self.c = [], 0.0, ancho, x, centrado

    def texto(self, txt, fnt, caps, color, max_lineas, inter=1.34, tracking=0.0, parejo=None):
        ancho = self.ancho * (0.92 if tracking else 1.0)
        parejo = self.c if parejo is None else parejo
        cap, lineas = ajustar(txt, fnt, caps, ancho, max_lineas, parejo)
        self.y += cap
        g, self.y = pintar(lineas, fnt, cap, self.x, self.y, color, inter, self.c, tracking)
        self.p.append(g)
        self.y += cap * 0.30                    # sitio para las colas de la g y la j
        return cap

    def gigante(self, txt, fnt, color, cap_max):
        """Un número o una cifra a todo lo ancho."""
        tam = min(tam_para_ancho(fnt, txt, self.ancho), fnt.tam_para_caja_alta(cap_max))
        cap = tam * fnt.capH / fnt.upem
        self.y += cap
        x = self.x - fnt.ancho(txt, tam) / 2 if self.c else self.x
        self.p.append(fnt.paths(txt, tam, x, self.y, color))
        self.y += cap * 0.06
        return cap

    def regla(self, ancho, alto, color):
        x = self.x - ancho / 2 if self.c else self.x
        self.p.append(f'<rect x="{x:.1f}" y="{self.y:.1f}" width="{ancho:.1f}" '
                      f'height="{alto:.1f}" fill="{color}" rx="{alto/2:.1f}"/>')
        self.y += alto

    def chapa(self, txt, cap, bg, fg, lado=None):
        """El número de la lámina en un cuadrado de color. Se lee incluso en miniatura."""
        lado = lado or cap * 2.3
        tam = XBOLD.tam_para_caja_alta(cap)
        x = self.x - lado / 2 if self.c else self.x
        self.p.append(f'<rect x="{x:.1f}" y="{self.y:.1f}" width="{lado:.1f}" height="{lado:.1f}" '
                      f'fill="{bg}" rx="{lado*0.26:.1f}"/>')
        self.p.append(XBOLD.paths(txt, tam, x + (lado - XBOLD.ancho(txt, tam)) / 2,
                                  self.y + (lado + cap) / 2, fg))
        self.y += lado

    def comilla(self, alto_visible, color):
        """La comilla de apertura. El glifo « “ » sólo ocupa la franja 357→687 del em,
        así que hay que colocarlo por su tinta, no por la línea base."""
        tam = alto_visible / 0.330
        self.p.append(XBOLD.paths("“", tam, self.x - 0.058 * tam, self.y + 0.687 * tam, color))
        self.y += alto_visible

    def aire(self, n):
        self.y += n
        return self


# ── la silueta del rayo ───────────────────────────────────────────────────────────────────
# La forma sobre la que va la foto en las piezas del diseñador: el rayo del isotipo, gigante.
# Sale de la página 14 de «plantillas para redes IAvanza.ai», extraída con pdftocairo y medida:
# son DOS copias del mismo rayo —la de detrás desplazada 1498.94 a la derecha— cortadas las dos
# por arriba (y≈0) y por la derecha (x=3359.59). El PIE de la de delante sí es una curva
# cerrada, así que la forma se puede colocar libremente: los únicos cortes que se ven son
# los dos que el diseñador dejó a sangre.
#
# El diseñador pintó la masa grande en #0572DD y el bloque de arriba a la derecha en #0262E5.
# Del 2 al 13-ago-2026 iban al revés: al cerrar el azul de la marca en #0262E5 se le dio el
# campo grande, y el segundo tono se fue detrás. El 13-ago Piero lo devolvió a la asignación
# del diseñador (masa grande #0572DD, bloque de detrás #0262E5) después de medirla en sus
# cuatro artes limpios, donde se repite en los cuatro. El azul de la marca NO cambia: sigue
# siendo #0262E5, y lo que se decidió es en qué capa va cada tono. La geometría es la suya.
SIL_ALTO   = 4546.0                     # alto total de la silueta en sus propias unidades
SIL_DERECHA = 3359.586                  # su borde cortado de la derecha
SIL_IZQ     = 312.031                   # la punta del pie, lo más a la izquierda que llega
SIL_PIE_Y   = 3412.016                  # a qué altura está esa punta
SIL_DELANTE = (
    "M 3359.586 -3.113 L 3359.586 4512.738 C 3359.586 4545.379 2434.301 4543.168 2352.359 4540.246 "
    "C 2001.020 4527.684 1648.766 4483.313 1313.078 4375.410 C 857.344 4228.895 395.434 3919.008 "
    "312.031 3412.016 C 263.945 3119.824 359.617 2830.887 486.762 2571.129 C 610.402 2318.551 "
    "738.758 2072.988 860.184 1818.738 C 1003.230 1519.242 1146.281 1219.707 1289.328 920.168 "
    "L 1289.953 918.914 L 965.328 918.914 C 844.363 918.914 762.883 795.484 810.508 683.910 "
    "L 1103.621 1.020 L 2567.371 1.020 L 2567.371 -3.113 Z")
SIL_DETRAS = (
    "M 2924.262 3133.055 L 1997.973 3133.055 C 1874.547 3133.055 1792.438 3003.992 1846.328 2892.414 "
    "L 2766.562 965.668 C 2766.855 965.082 2767.105 964.496 2767.355 963.914 C 2776.078 942.668 "
    "2760.508 918.914 2737.094 918.914 L 2464.270 918.914 C 2343.301 918.914 2261.824 795.484 "
    "2309.449 683.910 L 2604.312 -3.113 L 3359.586 -3.113 L 3359.586 3133.055 Z")
# La trama del diseñador sobre esta forma, medida en el .ai: paso 106.7 × 94.5, punto Ø 33.54,
# blanco al 25% (medido (65,148,229) sobre (2,99,229)). Va en unidades de la SILUETA, así que
# el punto sale del mismo tamaño en cualquier formato.
SIL_TRAMA = (106.7, 94.5, 33.54, 0.25)


def silueta_rayo(W, H, *, alto, derecha, arriba=0.0, trama=True, pref="sil",
                 color=None, segundo=None, fundido=0.52):
    """La silueta del rayo colocada en un lienzo de W×H. Devuelve (defs, cuerpo).

    Los tres números van en fracciones del lienzo, que es lo que se puede leer de un vistazo:
        alto     — alto total de la forma ÷ H   (0.895 en la tarjeta que aprobó Piero)
        derecha  — dónde cae su borde cortado ÷ W  (1.187 en esa misma: sangra un 19%)
        arriba   — dónde cae su borde de arriba ÷ H  (negativo = empieza fuera del lienzo)

    El identificador del recorte de la forma de delante es «{pref}-recorte»: sirve para
    meter algo DENTRO de la silueta. La foto del ponente normalmente NO se recorta —en las
    piezas del diseñador el cuerpo sale de la forma— pero un mapa o un fondo sí.

    ⚠️ LOS DOS TONOS VAN AL REVÉS DE COMO ESTABAN. Delante `azul-vector` (#0572DD) y detrás
    `azul` (#0262E5). Decidido por Piero el 13-ago-2026 («el B») después de medir los cuatro
    artes limpios de el diseñador: en los cuatro, #0262E5 tiene su centroide arriba a la derecha
    (x≈0,90 del lienzo) y #0572DD al centro (x≈0,55), o sea el principal va DETRÁS y el
    segundo tono es el que forma el rayo. Hasta el 13-ago era al contrario.
    NO cambia `tokens.json`: los dos azules son los mismos y siguen llamándose igual. Lo
    único que cambia es a qué capa va cada uno, y por eso se arregla aquí y en un solo sitio.
    """
    s  = alto * H / SIL_ALTO
    tx = derecha * W - SIL_DERECHA * s
    ty = arriba * H
    T  = f'translate({tx:.2f} {ty:.2f}) scale({s:.6f})'
    az  = color or PRIM["azul-vector"]     # delante: el rayo
    az2 = segundo or ROLE["primario"]      # detrás: la forma que lleva la trama de puntos
    px, py, d = (v * s for v in SIL_TRAMA[:3])
    op = SIL_TRAMA[3]

    defs = [f'<clipPath id="{pref}-recorte"><path d="{SIL_DELANTE}" transform="{T}"/></clipPath>',
            f'<clipPath id="{pref}-detras"><path d="{SIL_DETRAS}" transform="{T}"/></clipPath>']
    if trama:
        defs += [f'<pattern id="{pref}-pts" width="{px:.2f}" height="{py:.2f}" patternUnits="userSpaceOnUse">'
                 f'<circle cx="{px/2:.2f}" cy="{py/2:.2f}" r="{d/2:.2f}" fill="{PRIM["blanco"]}" '
                 f'fill-opacity="{op}"/></pattern>',
                 f'<linearGradient id="{pref}-baja" x1="0" y1="0" x2="0" y2="1">'
                 f'<stop offset="0" stop-color="#fff" stop-opacity="1"/>'
                 f'<stop offset="{fundido}" stop-color="#fff" stop-opacity="0"/></linearGradient>',
                 f'<mask id="{pref}-fundido"><rect width="{W:.0f}" height="{H:.0f}" '
                 f'fill="url(#{pref}-baja)"/></mask>']

    cuerpo = [f'<path d="{SIL_DELANTE}" transform="{T}" fill="{az}"/>',
              f'<path d="{SIL_DETRAS}" transform="{T}" fill="{az2}"/>']
    tram = ""
    if trama:
        # El rect va a sangre en los cuatro bordes para que la rejilla de puntos nazca en el
        # (0,0) del lienzo y no queden medias lunas: lo que recorta el punto es la silueta,
        # que es una diagonal y no un canto recto.
        tram = (f'<rect width="{W:.0f}" height="{H:.0f}" fill="url(#{pref}-pts)" '
                f'mask="url(#{pref}-fundido)" clip-path="url(#{pref}-detras)"/>')
    # La trama se devuelve APARTE del cuerpo: cuando la foto va recortada dentro de la
    # silueta, la trama tiene que pintarse ENCIMA de la foto. Es como está en las tarjetas del
    # IA Lab —los puntos caen sobre la chaqueta, en la franja donde la forma de detrás solapa
    # con la figura—, comprobado a 2× el 13-ago-2026. Quien no recorte, la concatena y queda
    # exactamente como antes.
    return "\n".join(defs), "\n".join(cuerpo), tram


# Por dónde pasa el canto izquierdo de la silueta, medido cada 100 unidades sobre el propio
# dibujo. Está tabulado y no calculado: la forma tiene una bandera, un codo redondeado, un asta
# recta y un pie que vuelve hacia la derecha, y las cuatro rectas que parecen bastar dan 58 px
# de error justo en el pie, que es donde va el texto de la píldora.
SIL_PERFIL = (1104, 1060, 1016, 976, 932, 888, 844, 804, 804, 892, 1252, 1204, 1156, 1108,
              1060, 1012, 964, 916, 868, 820, 772, 720, 672, 620, 572, 520, 472, 428, 388,
              356, 328, 312, 300, 300, 312, 332, 364, 408, 468, 548, 644, 764, 920, 1116,
              1400, 1888)
SIL_PERFIL_PASO = 100


def silueta_borde(W, H, *, alto, derecha, arriba=0.0):
    """Devuelve una función borde(y) → x: por dónde pasa el canto izquierdo de la silueta a
    esa altura, en px del lienzo. Sirve para saber hasta dónde puede llegar el texto sin
    meterse debajo de la forma. Fuera de la forma devuelve el ancho del lienzo."""
    s  = alto * H / SIL_ALTO
    tx = derecha * W - SIL_DERECHA * s
    ty = arriba * H

    def borde(y):
        ys = (y - ty) / s
        if ys < 0 or ys > (len(SIL_PERFIL) - 1) * SIL_PERFIL_PASO:
            return float(W)
        j = min(int(ys / SIL_PERFIL_PASO), len(SIL_PERFIL) - 2)
        # el MENOR de los dos vecinos, no el interpolado: en el codo entre la bandera y el
        # asta el canto salta 350 unidades en menos de 100, y una recta entre esos dos puntos
        # coloca el borde 100 px DENTRO de la forma. Por lo bajo se pierde aire; por lo alto
        # se mete el texto debajo del azul.
        return min(SIL_PERFIL[j], SIL_PERFIL[j + 1]) * s + tx
    return borde


def imagen(ruta):
    """Empotra una imagen como data-URI para que el SVG sea autocontenido.

    Vivía en flyer.py y la importaban los demás generadores desde ahí, que es un sitio raro
    para un ayudante de propósito general.
    """
    ruta = Path(ruta).expanduser()
    tipo = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg", "webp": "webp"}.get(
        ruta.suffix.lstrip(".").lower())
    if not tipo:
        sys.exit(f"No sé leer «{ruta.suffix}». Usa PNG (recomendado, con fondo transparente) o JPG.")
    if not ruta.exists():
        sys.exit(f"No encuentro la imagen: {ruta}")
    datos = base64.b64encode(ruta.read_bytes()).decode()
    # libxml2 (lo que usa rsvg) corta cualquier atributo a 10 MB y el SVG deja de abrir con
    # un «Couldn't find end of Start Tag image» que no dice nada. Mejor avisar aquí.
    if len(datos) > 9_500_000:
        sys.exit(f"«{ruta.name}» pesa {len(datos)/1e6:.0f} MB en base64 y rsvg no podrá abrir el SVG.\n"
                 f"Reduce la imagen: 1200 px de ancho sobran para cualquier formato de 1080-1920.")
    return f"data:image/{tipo};base64," + datos


def cubrir(ruta, x, y, w, h, foco=(0.5, 0.42), uid="cub"):
    """Mete la foto en el rectángulo cubriéndolo entero, como `background-size: cover`.

    `foco` es el punto de la FOTO (en fracciones) que se intenta dejar en el centro del hueco:
    con las caras detectadas ahí, el recorte nunca corta una cabeza por la mitad.
    Devuelve (defs, cuerpo).
    """
    from PIL import Image
    iw, ih = Image.open(Path(ruta).expanduser()).size
    esc = max(w / iw, h / ih)
    fw, fh = iw * esc, ih * esc
    fx = x + w / 2 - fw * foco[0]
    fy = y + h / 2 - fh * foco[1]
    fx = min(x, max(x + w - fw, fx))          # sin huecos: la foto siempre cubre el rectángulo
    fy = min(y, max(y + h - fh, fy))
    defs = f'<clipPath id="{uid}"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}"/></clipPath>'
    cuerpo = (f'<g clip-path="url(#{uid})"><image href="{imagen(ruta)}" x="{fx:.1f}" y="{fy:.1f}" '
              f'width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none"/></g>')
    return defs, cuerpo, (fx, fy, esc)


def destino_svg(salida, por_defecto, raiz):
    """Resuelve `--salida`, que puede venir como FICHERO o como CARPETA.

    ⚠️ POR QUÉ EXISTE. En el sistema hay dos convenciones para `--salida` y no estaban
    conciliadas: `presentacion.py`, `carrusel.py`, `certificado.py`, `postevento.py` y
    `firma.py` la toman como CARPETA, y los dos de flyer la tomaban como FICHERO. Pasarle una
    carpeta a `flyer.py` no daba un mensaje: daba un `IsADirectoryError` en crudo desde dentro
    de `pathlib`, sin decir qué esperaba. Medido el 17-ago-2026 sobre el repo ya publicado, y
    lo pagué yo mismo invocándolo como sus hermanos.

    Las tres formas, y ninguna adivina:
      · termina en `.svg`  → es un FICHERO, exactamente ese.
      · es una carpeta que existe, o termina en `/` → es una CARPETA, y dentro va `por_defecto`.
      · cualquier otra cosa → **error explicado**. Antes de este arreglo, `--salida flyer-nuevo`
        escribía un SVG sin extensión y `--png` sacaba `flyer-nuevo.png` al lado, que es
        justo el tipo de resultado que parece que funcionó.
    """
    p = Path(salida) if salida else Path(por_defecto)
    txt = str(salida)
    if txt.endswith(("/", "\\")) or (p.exists() and p.is_dir()):
        p = p / Path(por_defecto).name
    elif p.suffix.lower() != ".svg":
        raise SystemExit(
            f"--salida «{salida}» no dice si es un fichero o una carpeta.\n"
            f"  · para un FICHERO, acaba en .svg   →  --salida {txt or 'ruta'}.svg\n"
            f"  · para una CARPETA, acaba en /     →  --salida {txt or 'ruta'}/   "
            f"(dentro se llamará {Path(por_defecto).name})")
    return p if p.is_absolute() else raiz / p


def rotulo(p, raiz):
    """El nombre de un fichero para imprimirlo: relativo al sistema si cae dentro, entero si no.

    ⚠️ `Path.relative_to` LANZA `ValueError` cuando la ruta no está debajo. `flyer.py` y
    `flyer_vertical.py` ya lo envolvían cada uno en su copia; `certificado.py` no, y con
    `--salida` fuera del sistema **escribía los certificados y luego reventaba imprimiendo el
    resumen**: trabajo hecho, ficheros en su sitio, y el comando devolviendo error. Medido el
    17-ago-2026 desde un clon del repo público.

    Es la trampa de siempre —una excepción declarada para una regla no la heredan sus
    hermanas—, así que en vez de copiarla una tercera vez, se declara aquí.
    """
    try:
        return Path(p).relative_to(raiz)
    except ValueError:
        return Path(p)
