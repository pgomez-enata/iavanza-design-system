#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
auditoria.py — revisa el buen uso de la marca en cada pieza que se genera.

Corre SOLA: cada generador la llama al terminar. También a mano:

    python3 auditoria.py _salida/carrusel-finanzas/*.svg
    python3 auditoria.py --todo                 # todas las piezas del sistema
    python3 auditoria.py --sin-modelo <pieza>   # sólo las reglas duras

DOS CAPAS, y la diferencia importa:

1. REGLAS DURAS (Python, siempre, exactas, gratis)
   Lo que se puede medir sin opinar: colores fuera de paleta, contrastes por debajo del
   mínimo, texto sin convertir a trazo, tipografías ajenas, el arte retirado de Enlata,
   falta de logo, contenido metido en la zona segura de una historia, y los errores
   propios del HTML de correo. Estas reglas no se equivocan y no cuestan nada.

2. REVISIÓN VISUAL (un modelo pequeño y rápido — Haiku)
   Lo que sólo se ve mirando: si el logo salió cortado o deformado, si el texto tapa una
   cara, si dos elementos se pisan, si algo no se lee. Es AVISO, nunca bloquea, y se
   guarda en caché por hash: la misma pieza sin cambios no se vuelve a mandar.

CÓMO SE APAGA
    export IAVANZA_SIN_AUDITORIA=1      # ni una capa ni la otra
    export IAVANZA_SIN_MODELO=1         # sólo las reglas duras (útil en lotes grandes:
                                        # 60 certificados no necesitan 60 revisiones)

CÓMO SE ENCIENDE LA CAPA DEL MODELO
Hace falta una de estas dos, y el script la busca por su cuenta:
  · el CLI de Claude Code en el PATH  →  `npm i -g @anthropic-ai/claude-code`
  · o la variable `ANTHROPIC_API_KEY`
Si no encuentra ninguna, avisa una vez y sigue con las reglas duras. No falla nunca.
"""

import argparse, base64, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
TOK = json.loads((RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))
PRIM = {k: v["hex"].upper() for k, v in TOK["color"]["primitivos"].items()}
PALETA = set(PRIM.values())
for grupo in ("comunidades", "divisiones", "co-marca-enlata"):
    for k, v in TOK["color"].get(grupo, {}).items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        if "hex" in v:
            PALETA.add(v["hex"].upper())
        for extra in ("sobre_oscuro", "contraste_sobre_ink"):
            if isinstance(v.get(extra), str) and v[extra].startswith("#"):
                PALETA.add(v[extra].upper())
TOLERADOS = {k.upper(): v for k, v in TOK["color"].get("tolerados", {}).items()
             if not k.startswith("_")}
# Los colores de las comunidades son marca AJENA (JCI, Puyadores…). Se distinguen para no
# exigirles nuestros mínimos de contraste: la WCAG exime los logotipos y esos colores no los
# elegimos nosotros.
COLORES_COMUNIDAD = {v["hex"].upper(): k for k, v in TOK["color"].get("comunidades", {}).items()
                     if not k.startswith("_") and isinstance(v, dict) and "hex" in v}
# Colores que SÍ están en la paleta pero marcados como retirados: si reaparecen, es un
# error, no una desviación. Así se pilló el #0262E5 vivo en el fondo de portada.
# El estado se mira por el PRINCIPIO, no por «contiene»: el texto de un color en uso puede
# nombrar la palabra («no es un color retirado») y quedaba marcado como retirado él mismo.
def _retirado(estado):
    e = (estado or "").strip().upper()
    return e.startswith("RETIRADO") or e.startswith("OBSOLETO")

RETIRADOS_COLOR = {v["hex"].upper(): k for k, v in TOK["color"]["primitivos"].items()
                   if _retirado(v.get("estado"))}
MODELO = "claude-haiku-4-5-20251001"
CACHE = RAIZ / "_derivados" / ".auditoria-cache.json"

# ── notaciones de color que hay que reconocer ────────────────────────────────
# El regex viejo sólo veía #RRGGBB y rgb() en porcentajes. Un HTML escribe #fff,
# rgb(5,114,221), rgba() o «white», y se colaba entero.
RE_COMENTARIO = re.compile(r"<!--.*?-->", re.S)
RE_HEX6 = re.compile(r"#([0-9A-Fa-f]{6})\b")
RE_HEX3 = re.compile(r"#([0-9A-Fa-f]{3})\b")
# ── el «#» que NO es un color ────────────────────────────────────────────────
# `#[0-9A-Fa-f]{3}` casa con cualquier cosa que empiece por almohadilla, y en un SVG hay
# dos sitios llenos de ellas: los ids de gradiente y de recorte —`url(#c10)`,
# `<clipPath id="c10">`— se leían como hex de tres dígitos y se expandían a #CC1100, y las
# entidades HTML del preheader de un correo (`&#847;`) a #884477.
# Medido el 10-ago-2026: un deck de 19 láminas sacaba 20 errores de color FALSOS, todos a
# partir de la lámina 10 —`c1`…`c9` son de dos caracteres y no casaban, así que el fallo
# parecía «cosa de las láminas del final»—, y 56 HTML de correo llevaban dentro el fantasma
# #884477 esperando a que alguna regla de color mirara un HTML.
#
# Se arregla QUITANDO los sitios donde una almohadilla es un identificador, y NO exigiendo
# que el color venga detrás de `fill=`/`stroke=`. Medido sobre los 886 ficheros del sistema:
# la versión que sólo acepta el hex como valor de una propiedad conocida deja de ver 406
# colores en 88 ficheros —entre ellos #E8EFEF en `border:1px solid #E8EFEF`, que es un
# valor de verdad y se escapa porque el hex no va pegado a los dos puntos— y eso es
# silenciar la regla, no arreglarla. Ésta deja de ver 40, y los 40 son fantasmas.
RE_NO_ES_COLOR = re.compile(
    r'url\(\s*#[^)"\'<>\s]*\s*\)'           # fill="url(#d10)", clip-path="url(#c10)"
    r'|\b(?:xlink:)?href\s*=\s*"#[^"]*"'    # <use href="#c10">, <a href="#arriba">
    r'|\bid\s*=\s*"[^"]*"'                  # <clipPath id="c10">, <linearGradient id="v10">
    r'|&#x?[0-9A-Fa-f]+;'                   # entidad HTML: el &#847; del preheader del correo
    r'|#[0-9A-Za-z_-]+\s*(?=\{)',           # selector CSS: #c10 { … }
    re.I)
RE_RGB_ENT = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})")
RE_RGB_PCT = re.compile(r"rgba?\(\s*([\d.]+)%\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%")
NOMBRES_CSS = {"white": "#FFFFFF", "black": "#000000", "red": "#FF0000", "blue": "#0000FF",
               "green": "#008000", "gray": "#808080", "grey": "#808080", "silver": "#C0C0C0",
               "navy": "#000080", "teal": "#008080", "fuchsia": "#FF00FF", "magenta": "#FF00FF",
               "cyan": "#00FFFF", "aqua": "#00FFFF", "yellow": "#FFFF00", "orange": "#FFA500"}

# ── piezas donde una regla se rompe A PROPÓSITO ──────────────────────────────
EXCEPCIONES = {
    "texto_no_trazo": [
        # las plantillas genéricas llevan <text> para que se puedan editar a mano
        re.compile(r"plantillas/[a-z-]+--(claro|azul|guias)\.svg$"),
        re.compile(r"plantillas/flyer-evento--plantilla\.svg$"),
    ],
    "logo": [
        re.compile(r"--guias\.svg$"),          # las guías enseñan la caja del logo, no el logo
        # el rótulo del ponente va de capa ENCIMA del vídeo en OBS, sobre una imagen que ya
        # lleva el logo: meterle otro sería duplicarlo
        # `[a-z0-9-]` dejaba fuera las tildes y la ñ, así que el overlay de cualquier ponente
        # con nombre acentuado —«overlay-josé-martínez.png», «overlay-begoña-núñez.png»— no
        # casaba la exención y sacaba un aviso falso. En RD eso es la mayoría de los nombres.
        # ⚠️ Los dos nombres de arriba son FICTICIOS a propósito. Antes había aquí el nombre
        # real de una champion, en forma de fichero, y salió publicado en el repo público del
        # 9-ago-2026: el saneo buscaba «Nombre Apellido» con espacio y esto lleva guion. Un
        # ejemplo con un dato real es una fuga con coartada, igual que un fixture con uno.
        # Medido el 8-ago-2026: mismo PNG, avisa con tilde y calla sin ella.
        re.compile(r"overlay-[^/]+\.png$"),
    ],
    "colores_ajenos": [
        re.compile(r"plantillas/firma/"),      # la firma es de Enlata, no de IAvanza
        re.compile(r"firma-"),
        re.compile(r"--guias\.svg$"),          # las guías llevan magenta delator a propósito
    ],
}
CARPETAS_FUERA = ("_fuente", "_derivados", "fuentes")


def _exento(ruta, regla):
    s = str(ruta).replace("\\", "/")
    return any(p.search(s) for p in EXCEPCIONES.get(regla, []))


# ── color ────────────────────────────────────────────────────────────────────
def _lum(hexa):
    def canal(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def colores_de(texto):
    """Todos los colores del archivo, en cualquier notación, normalizados a #RRGGBB.

    Los identificadores se borran ANTES de buscar (ver RE_NO_ES_COLOR): un `url(#c10)` no es
    un color y contarlo como tal inventa errores en piezas que están bien.
    """
    texto = RE_NO_ES_COLOR.sub(" ", texto)
    fuera = set()
    for m in RE_HEX6.finditer(texto):
        fuera.add("#" + m.group(1).upper())
    for m in RE_HEX3.finditer(texto):
        c = m.group(1)
        fuera.add("#" + "".join(x * 2 for x in c).upper())
    for m in RE_RGB_ENT.finditer(texto):
        fuera.add("#" + "".join(f"{min(255, int(v)):02X}" for v in m.groups()))
    for m in RE_RGB_PCT.finditer(texto):
        fuera.add("#" + "".join(f"{round(float(v) * 255 / 100):02X}" for v in m.groups()))
    for nombre, hexa in NOMBRES_CSS.items():
        if re.search(rf'(?:fill|stroke|color|background(?:-color)?)\s*[:=]\s*"?{nombre}\b',
                     texto, re.I):
            fuera.add(hexa)
    return fuera


# ── el arte retirado, reconocido por lo que ES, no por cómo se llama ─────────
def _es_pastilla(datos_png):
    """La pastilla retirada de Enlata: más de un tercio del logo es la placa índigo.
    Se reconoce así y no por el nombre del archivo, para pillarla también cuando viene
    empotrada como data-URI dentro de un SVG."""
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(datos_png)).convert("RGBA")
        im.thumbnail((120, 120))
        op = [q for q in im.getdata() if q[3] > 40]
        if not op:
            return False
        ind = sum(1 for q in op if all(abs(a - b) <= 26 for a, b in zip(q[:3], (0x3F, 0x1F, 0xDB))))
        return ind / len(op) > 0.35
    except Exception:
        return False


# ── firma del isotipo, para saber si la pieza lleva logo ─────────────────────
def _viewbox_logos():
    """viewBox → (ancho, alto) de cada archivo de logo. Sirve para encontrar la CAJA del
    logo dentro de una pieza y comprobar que no se sale ni se pega al borde."""
    d = {}
    for carpeta in ("logo", "co-marca"):
        for svg in (RAIZ / carpeta).rglob("*.svg"):
            m = re.search(r'viewBox="([\d.\s-]+)"', svg.read_text(encoding="utf-8", errors="ignore"))
            if m:
                p = [float(x) for x in m.group(1).split()]
                if len(p) == 4 and p[2] and p[3]:
                    d[m.group(1)] = (p[2], p[3])
    return d


VB_LOGOS = _viewbox_logos()


def _firmas_logo():
    """Cómo reconocer que una pieza lleva logo, después de que el logo se haya incrustado
    y ya no quede rastro del nombre del archivo. Dos rastros que sí sobreviven:
    el arranque del path del isotipo, y el viewBox propio de cada archivo de logo."""
    iso = re.search(r'<path d="([^"]+)"',
                    (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")).group(1)
    firmas = {iso.split("M")[1].strip()[:44]}
    for carpeta in ("logo", "co-marca"):
        for svg in (RAIZ / carpeta).rglob("*.svg"):
            m = re.search(r'viewBox="([\d.\s-]+)"', svg.read_text(encoding="utf-8", errors="ignore"))
            if m:
                firmas.add(f'viewBox="{m.group(1)}"')
    return tuple(firmas)


FIRMAS_LOGO = _firmas_logo()


# ══════════════════════════════════════════════ capa 1 · reglas duras
def reglas_svg(ruta, crudo=None):
    """Devuelve una lista de (gravedad, regla, mensaje).

    `crudo` permite auditar una pieza cuyo SVG no está en disco. El kit de webinar sale en PNG
    porque Zoom no acepta SVG, y su fuente se borra al convertir: sin esto, esas 17 piezas no
    pasaban ni una sola regla dura.
    """
    if crudo is None:
        crudo = ruta.read_text(encoding="utf-8", errors="ignore")
    txt = RE_COMENTARIO.sub(" ", crudo)          # lo que está en un comentario no se pinta
    partes = set(ruta.parts)
    out = []
    W = H = None
    m = re.search(r'viewBox="[\d.-]+\s+[\d.-]+\s+([\d.]+)\s+([\d.]+)"', txt)
    if m:
        W, H = float(m.group(1)), float(m.group(2))

    # --- colores fuera de paleta ---
    usados = colores_de(txt)
    for c in sorted(usados):
        if c in RETIRADOS_COLOR:
            out.append(("error", "color-retirado",
                        f"{c} está RETIRADO de la paleta ({RETIRADOS_COLOR[c]}) y sigue "
                        f"pintándose"))
    if not _exento(ruta, "colores_ajenos"):
        for c in sorted(usados):
            if c in PALETA or c in TOLERADOS:
                continue
            out.append(("error", "color", f"{c} no está en la paleta"))

    # --- contraste contra el fondo de la pieza ---
    fondo = None
    mf = re.search(r'<rect[^>]*(?:width="100%"|width="' + (f"{W:.0f}" if W else "0") +
                   r'(?:\.\d+)?")[^>]*fill="(#[0-9A-Fa-f]{6})"', txt)
    if mf:
        fondo = mf.group(1).upper()
    # Sólo se comparan las FRANJAS a todo lo ancho: de un color suelto no se sabe sobre
    # qué superficie se pinta, y compararlo con el fondo del lienzo daría falsos positivos.
    # Con esta restricción se pilló el ink sobre azul del remate y el azul retirado del
    # fondo de portada, que son justamente franjas.
    franjas = set()
    if fondo and W:
        for m in re.finditer(r'<rect[^>]*width="([\d.]+)"[^>]*fill="(#[0-9A-Fa-f]{6})"', txt):
            if float(m.group(1)) >= W * 0.40 and m.group(2).upper() != fondo:
                franjas.add(m.group(2).upper())
    if fondo:
        for c in sorted(franjas):
            if c not in PALETA:
                continue
            r = contraste(c, fondo)
            if c in COLORES_COMUNIDAD and r < 2.9:
                # El color de una comunidad es su propia marca (JCI, Puyadores…), y la WCAG
                # exime los logotipos. Se dice, pero no es un defecto nuestro que arreglar:
                # un rayo amarillo sobre blanco es tenue y no hay variante más oscura.
                out.append(("info", "contraste",
                            f"{c} es el color de la comunidad «{COLORES_COMUNIDAD[c]}» y sobre "
                            f"{fondo} da {r:.2f}:1. Como marca ajena vale; pero si ese color "
                            f"llega a cargar información, hace falta tratarlo más oscuro"))
            elif r < 2.9:
                out.append(("aviso", "contraste",
                            f"{c} sobre el fondo {fondo} da {r:.2f}:1 — el mínimo para "
                            f"gráficos es 3:1"))
            elif r < 3.05:
                out.append(("info", "contraste",
                            f"{c} sobre {fondo} da {r:.2f}:1, justo en el límite de 3:1. "
                            f"Vale para reglas y remates; no para texto pequeño"))

    # --- el texto va a trazo ---
    if "<text" in txt and not _exento(ruta, "texto_no_trazo"):
        n = txt.count("<text")
        out.append(("error", "trazo",
                    f"{n} elemento(s) <text>: el texto va convertido a trazo, o la pieza se "
                    f"verá en Helvetica en cualquier máquina sin Archivo instalada"))
    for fam in set(re.findall(r'font-family="([^"]+)"', txt)):
        if not re.search(r"Archivo|Poppins|Anton", fam):
            out.append(("aviso", "tipografia", f"font-family ajena: «{fam}»"))

    # --- arte retirado empotrado ---
    for m in re.finditer(r'href="data:image/(png|jpeg);base64,([A-Za-z0-9+/=]{200,})"', txt):
        if _es_pastilla(base64.b64decode(m.group(2) + "===")):
            out.append(("error", "arte-retirado",
                        "lleva empotrada la PASTILLA índigo de Enlata, retirada el 2-ago-2026"))
            break

    # --- ¿hay logo? ---
    es_pieza = not partes & {"iconos", "componentes", "patrones", "logo", "co-marca", "overlays"}
    if (es_pieza and W and W >= 600 and not _exento(ruta, "logo")
            and not any(x in txt for x in FIRMAS_LOGO)):
        out.append(("aviso", "logo", "no encuentro el isotipo de IAvanza en la pieza"))

    # --- el logo, dentro del lienzo y con aire ---
    # El control del 2-ago demostró que el modelo pequeño NO caza un logo cortado por el
    # borde (sí caza el texto sobre una cara). La geometría es medible, así que va aquí.
    if W and H and not (partes & {"logo", "co-marca"}):
        out.extend(_caja_logo(crudo, W, H))

    # --- la trama, sin círculos partidos ---
    out.extend(_trama_recortada(txt, W, H))

    # --- zona segura de la historia ---
    if W and H and abs(W - 1080) < 2 and abs(H - 1920) < 2:
        out.extend(_zona_segura(ruta))
    return out


def _trama_recortada(txt, W=None, H=None):
    """¿Corta algún borde del rectángulo los círculos de la trama por la mitad?

    La trama de puntos se pinta con un `<pattern patternUnits="userSpaceOnUse">`, cuya rejilla
    arranca en el (0,0) del lienzo, no en la esquina del rectángulo que la usa. Si el borde del
    rectángulo cae dentro de un círculo, se ven medias lunas y parece un error de recorte.
    Es aritmética pura, así que va en las reglas duras y no en el modelo.

    Dos cosas NO son defecto, y se midieron una por una antes de dejarlas fuera:
      · un borde que ES el borde del lienzo. Ahí la trama sangra a propósito, y cortar es lo
        correcto: así están 10 de los 22 cortes del sistema.
      · un corte que deja el círculo prácticamente entero (>88%) o casi nada (<12%). No se ve
        ninguno de los dos: el del certificado dejaba un 2% de un punto de 5 unidades.
    """
    out = []
    VISIBLE = (0.12, 0.88)      # fracción del diámetro que sobrevive al corte
    MINIMO  = 8.0               # un punto más pequeño que esto no alcanza a enseñar la media luna
    tramas = {}
    for m in re.finditer(r'<pattern\b([^>]*)>(.*?)</pattern>', txt, re.S):
        atr, cuerpo = m.group(1), m.group(2)
        pid = re.search(r'id="([^"]+)"', atr)
        tw = re.search(r'width="([\d.]+)"', atr)
        th = re.search(r'height="([\d.]+)"', atr)
        cir = re.search(r'<circle[^>]*\bcx="([\d.]+)"[^>]*\bcy="([\d.]+)"[^>]*\br="([\d.]+)"', cuerpo)
        if pid and tw and th and cir and "userSpaceOnUse" in atr and "patternTransform" not in atr:
            tramas[pid.group(1)] = (float(tw.group(1)), float(th.group(1)),
                                    float(cir.group(1)), float(cir.group(2)), float(cir.group(3)))
    if not tramas:
        return out
    for m in re.finditer(r'<rect\b([^>]*?)fill="url\(#([^)]+)\)"([^>]*)>', txt):
        atr = m.group(1) + m.group(3)
        pid = m.group(2)
        if pid not in tramas:
            continue
        tw, th, cx, cy, r = tramas[pid]
        try:
            x = float(re.search(r'\bx="([\d.-]+)"', atr).group(1)) if re.search(r'\bx="', atr) else 0.0
            y = float(re.search(r'\by="([\d.-]+)"', atr).group(1)) if re.search(r'\by="', atr) else 0.0
            an = float(re.search(r'\bwidth="([\d.]+)"', atr).group(1))
            al = float(re.search(r'\bheight="([\d.]+)"', atr).group(1))
        except (AttributeError, ValueError):
            continue
        if 2 * r < MINIMO:
            continue
        for paso, c, bordes, lim in ((tw, cx, (("izquierdo", x, +1), ("derecho", x + an, -1)), W),
                                     (th, cy, (("superior", y, +1), ("inferior", y + al, -1)), H)):
            for nombre, v, signo in bordes:
                off = v % paso
                if not (c - r < off < c + r):
                    continue
                if lim is not None and (abs(v) < 1 or abs(v - lim) < 1):
                    continue                              # sangra por el borde del lienzo
                superv = ((c + r) - off if signo > 0 else off - (c - r)) / (2 * r)
                if not (VISIBLE[0] < superv < VISIBLE[1]):
                    continue
                mover = min(off - (c - r), (c + r) - off)
                out.append(("aviso", "trama",
                            f"el borde {nombre} de la trama «{pid}» parte los puntos por la mitad: "
                            f"de cada círculo de {2*r:.0f} px queda un {superv:.0%}. Mueve el borde "
                            f"{mover:.0f} px, o alinéalo al paso de la rejilla ({paso:g})"))
    return out


def _caja_logo(crudo, W, H):
    """¿Está el logo entero dentro del lienzo, y con su aire?

    ⚠️ Sólo se miran los `<svg>` que son hijos DIRECTOS de la raíz. Un `<svg>` anidado
    dentro de otro tiene su propio sistema de coordenadas: el lockup co-marca lleva dentro
    el wordmark de Enlata en x=0 y el de IAvanza en x=722 — medidos en las 2026 unidades del
    lockup, no en el lienzo. Compararlos con el lienzo daba «se sale 1184 px», que era falso.
    """
    import xml.etree.ElementTree as ET
    try:
        raiz = ET.fromstring(crudo)
    except ET.ParseError:
        return []
    NS = "{http://www.w3.org/2000/svg}"
    out = []
    for hijo in list(raiz):
        if hijo.tag != NS + "svg":
            continue
        vb = hijo.get("viewBox")
        if vb not in VB_LOGOS:
            continue
        try:
            x, y = float(hijo.get("x", 0)), float(hijo.get("y", 0))
            an, al = float(hijo.get("width")), float(hijo.get("height"))
        except (TypeError, ValueError):
            continue
        aire = al / 3                            # el clearspace mínimo del sistema
        for borde, sobra in (("izquierdo", x), ("arriba", y),
                             ("derecho", W - (x + an)), ("abajo", H - (y + al))):
            if sobra < -0.5:
                out.append(("error", "logo-recorte",
                            f"el logo se sale del lienzo por el borde {borde} "
                            f"({abs(sobra):.0f} px fuera)"))
            elif sobra < aire:
                out.append(("aviso", "logo-aire",
                            f"al logo le quedan {sobra:.0f} px hasta el borde {borde} y el "
                            f"mínimo del sistema es {aire:.0f} (un tercio de su alto)"))
    return out


def _zona_segura(ruta):
    """En 1080×1920 el contenido sólo puede vivir dentro de la banda de `tokens.zona_segura`
    (peor caso entre Stories y los estados de WhatsApp). Se mide sobre el PNG: cuánta tinta
    hay en las bandas prohibidas comparada con la del centro.

    Los números NO se escriben aquí: salen del token, que es su única declaración. Antes
    estaban cableados y el generador de verticales usaba otros más flojos."""
    png = ruta.with_suffix(".png")
    if not png.exists():
        return []
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return []
    from PIL import ImageChops, ImageFilter
    im = Image.open(png).convert("RGB")
    esc = im.height / 1920

    def densidad(y0, y1, k=18):
        """Píxeles de DETALLE por fila: el detalle es la diferencia contra su versión borrosa.

        Dos decisiones, y las dos vienen de un fallo medido:

        · Se mide DETALLE, no varianza. Con la desviación típica a secas, una forma plana que
          cruza la banda —la silueta del rayo sangrando por arriba— puntúa igual que un titular,
          y el aviso saltaba en todos los verticales.
        · Se CUENTAN píxeles y se divide por el alto de la banda, en vez de promediar la
          desviación de la banda entera. Promediar diluye: un logo de 260×260 ocupa el 19 % de
          una banda de 1080×335, así que su detalle se reparte entre cinco veces su área y el
          número apenas se mueve. Medido el 7-ago-2026 en el flyer de historia: la banda limpia
          daba 5,96 y con un logo dentro 9,84, con el umbral en 13,25 — la regla no disparaba
          NUNCA. Contando píxeles por fila, el mismo caso pasa de 24,8 a 69,6.
        """
        banda = im.crop((0, int(y0 * esc), im.width, int(y1 * esc))).convert("L")
        resto = ImageChops.difference(banda, banda.filter(ImageFilter.GaussianBlur(4)))
        return sum(resto.histogram()[k:]) / max(1, banda.height)

    centro = densidad(700, 1200)
    out = []
    # Una pieza cuyo centro no tiene contenido no es una pieza de contenido: la marca de agua
    # de vídeo, el endcard o un patrón de fondo. No hay con qué comparar, y no aplica.
    if centro <= 5:
        return out
    z = TOK["zona_segura"]["vertical_1080x1920"]
    # 1855 y no 1920: la barra de remate SÍ puede sangrar bajo la interfaz —es color, no
    # contenido— y su canto azul→ink puntuaría como detalle.
    for nombre, y0, y1 in (("arriba", 0, z["arriba"]), ("abajo", 1920 - z["abajo"], 1855)):
        d = densidad(y0, y1)
        # 0.30 del centro: las piezas limpias del sistema se quedan en 0.08–0.26 y los dos
        # controles con un logo pegado dentro dan 0.40 y 0.49. El margen es estrecho porque la
        # trama de puntos también es detalle fino, y de la trama no se puede avisar: es color.
        if d > centro * 0.30:
            out.append(("aviso", "zona-segura",
                        f"parece haber contenido en la banda de {nombre} "
                        f"({d:.0f} px de detalle por fila contra {centro:.0f} del centro, "
                        f"{d / centro:.0%}): la interfaz de Stories o de WhatsApp lo taparía"))
    return out


def _tiene_texto_plano(ruta):
    """El .txt hermano que exige MailApp, admitiendo que una VARIANTE se apoye en el de su
    pieza base: `plantillas/firma/` tiene un solo `firma.txt` para firma.html,
    firma-incrustada.html y firma-sin-imagenes.html, igual que correo-gew tiene un
    `correo-A-acuse.txt` para su variante `--sin-imagenes`."""
    if ruta.with_suffix(".txt").exists():
        return True
    return any(ruta.stem.startswith(t.stem) and ruta.stem[len(t.stem):].startswith("-")
               for t in ruta.parent.glob("*.txt"))


def reglas_html(ruta):
    """La firma de correo juega con otras reglas: las del cliente de correo."""
    txt = RE_COMENTARIO.sub(" ", ruta.read_text(encoding="utf-8", errors="ignore"))
    out = []
    if 'src="data:image' in txt and "incrustada" not in ruta.name:
        out.append(("error", "correo",
                    "imagen en base64: Gmail no la muestra. Sólo vale en firma-incrustada.html"))
    if "<svg" in txt:
        out.append(("error", "correo", "SVG dentro del correo: Gmail y Outlook lo descartan"))
    if re.search(r"display\s*:\s*(flex|grid)", txt):
        out.append(("error", "correo",
                    "flex o grid: Outlook de Windows dibuja con el motor de Word y no los entiende"))
    # El aviso del <style> NO debe saltar si todo lo que hay dentro son media queries: eso
    # es una mejora progresiva legítima —Gmail la ignora y no pasa nada—, no CSS crítico
    # colocado donde no debe. RE_COMENTARIO ya borró el <style> del condicional MSO.
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", txt, re.S):
        dentro = m.group(1).strip()
        if dentro and not re.fullmatch(r"(?:\s*@media[^{]*\{(?:[^{}]|\{[^{}]*\})*\}\s*)+", dentro):
            out.append(("aviso", "correo",
                        "etiqueta <style> con CSS crítico: Gmail la descarta. Todo en línea"))
            break
    if not re.search(r"<table", txt):
        out.append(("aviso", "correo", "sin tablas: la maquetación puede romperse en Outlook"))
    for m in re.finditer(r'font-size:\s*(\d+)px[^"]*?color:\s*(#[0-9A-Fa-f]{6})', txt):
        if int(m.group(1)) < 18 and m.group(2).upper() == "#E500DA":
            out.append(("error", "color",
                        "magenta #E500DA en texto pequeño: no pasa contraste. Usa #B800AF"))
    if 'bgcolor="#FFFFFF"' not in txt and "#000000" in txt:
        out.append(("aviso", "modo-oscuro",
                    "texto en negro sin fondo blanco propio: en modo oscuro queda ilegible"))
    pesa = len(txt.encode()) // 1024
    if pesa > 90:
        out.append(("aviso", "correo", f"pesa {pesa} KB y Gmail recorta el mensaje a los ~102 KB"))

    # ── reglas propias del correo, añadidas el 3-ago-2026 con la pieza de la convocatoria ──
    # Cada una responde a un fallo real y documentado, no a una preferencia.
    for m in re.finditer(r"<img\b[^>]*>", txt):
        if "alt=" not in m.group(0):
            out.append(("error", "correo",
                        "imagen sin alt: casi la mitad de los correos reales fallan aquí y "
                        "Outlook bloquea imágenes por defecto"))
            break
    # El «incrustada» va exento por lo mismo que arriba: esta pieza EXISTE para llevar la
    # imagen en base64. Sin esta condición, la regla nueva del 3-ago contradecía a la del
    # propio archivo («Sólo vale en firma-incrustada.html») y la marcaba igual.
    for m in re.finditer(r'<img\b[^>]*src="([^"]+)"', txt):
        if not m.group(1).startswith("https://") and "incrustada" not in ruta.name:
            out.append(("error", "correo",
                        f"imagen servida desde «{m.group(1)[:40]}»: en un correo tiene que "
                        f"ser una URL https absoluta"))
            break
    if re.search(r"background-image\s*:|background\s*:[^;\"]*url\(", txt):
        out.append(("error", "correo",
                    "imagen de fondo: Gmail borra el CSS del elemento entero"))
    for prop in ("position", "float", "box-shadow", "linear-gradient"):
        if re.search(rf"\b{prop}\s*[:(]", txt):
            out.append(("error", "correo",
                        f"«{prop}» no lo pinta el motor de Word de Outlook"))
    if re.search(r"\bcolor\s*:\s*#71DFE2", txt, re.I):
        out.append(("error", "color",
                    "cian #71DFE2 como texto: 1.57:1 sobre blanco. Sólo vale como superficie"))
    # ⚠️ Calibrada el 7-ago-2026. #0572DD (segundo tono) y #DBDBDB (gris legacy) son de
    # IAvanza y en un correo no entran nunca. #3F1FDB y #E500DA NO son colores sueltos:
    # son `co-marca-enlata/indigo` y `co-marca-enlata/magenta` de tokens.json, y la firma
    # ES de Enlata — la regla hermana `colores_ajenos` ya la eximía y ésta no, así que las
    # tres firma*.html salían en rojo por llevar colores que sí están en el sistema.
    prohibidos = ["#0572DD", "#DBDBDB"]
    if not _exento(ruta, "colores_ajenos"):
        prohibidos += ["#3F1FDB", "#E500DA"]
    for mal in prohibidos:
        if mal.lower() in txt.lower():
            out.append(("error", "color",
                        f"{mal} no pertenece a la paleta de este correo: sólo entra el azul "
                        f"#0262E5 (el segundo tono al lado del primario parece un error)"))
    # ⚠️ Antes esto eximía literalmente el sufijo «--sin-imagenes» de DOS guiones, que es la
    # convención de correo-gew; `firma-sin-imagenes.html` lleva uno solo y se marcaba sola
    # teniendo `firma.txt` al lado. Ahora la variante busca el .txt de su pieza base.
    if not _tiene_texto_plano(ruta):
        out.append(("aviso", "correo",
                    "no hay .txt hermano: MailApp exige `body` y no lo deduce del HTML"))
    # ⚠️ Calibrada tras un falso positivo propio: en HTML de correo, `font-size:1px` junto a
    # `line-height:1px` NO es texto — es el truco obligatorio para que Outlook no infle una
    # celda espaciadora, y va también en el preheader oculto. Sólo se mira el texto que de
    # verdad se lee: el que no es espaciador ni está dentro de un bloque oculto.
    for m in re.finditer(r'style="([^"]*font-size\s*:\s*(\d+)px[^"]*)"', txt):
        decl, px = m.group(1), int(m.group(2))
        espaciador = re.search(r"line-height\s*:\s*1px", decl)
        oculto = "display:none" in decl.replace(" ", "")
        if px < 13 and not espaciador and not oculto:
            out.append(("aviso", "correo",
                        f"texto de {px}px: por debajo de 13px no se lee en el móvil"))
            break
    dinero = re.search(r"\b(presupuesto|precio|costo|monto|cuota|capital semilla|RD\$|US\$)\b",
                       txt, re.I)
    if dinero:
        out.append(("error", "tono",
                    f"mención de dinero («{dinero.group(1)}»): la marca no habla de cifras"))
    return out


FUENTES_PNG = RAIZ / "_derivados" / "fuentes-png"


def reglas(ruta, fuente=None):
    ruta = Path(ruta)
    if any(p in ruta.parts for p in CARPETAS_FUERA):
        return []
    if fuente is None and ruta.suffix.lower() == ".png":
        # Un generador que entrega en PNG deja aquí su SVG (zoom.py lo hace), para que
        # `--todo` pueda aplicarle las reglas duras y no sólo la capa visual.
        guardado = FUENTES_PNG / f"{ruta.stem}.svg"
        if guardado.exists():
            fuente = guardado.read_text(encoding="utf-8", errors="ignore")
    if fuente is not None:              # PNG del que sí tenemos el SVG de origen (ver reglas_svg)
        return reglas_svg(ruta, fuente)
    if ruta.suffix.lower() == ".svg":
        return reglas_svg(ruta)
    if ruta.suffix.lower() in (".html", ".htm"):
        # las reglas de cliente de correo sólo aplican a la firma; index.html es una
        # página web normal y ahí flex, grid y <style> son correctos
        s = str(ruta).replace("\\", "/")
        # Antes esto sólo decía «firma», y por eso plantillas/correo-gew/*.html pasaba en
        # verde sin que se le aplicara una sola regla: reglas() devolvía [] sin llegar a
        # llamar a reglas_html(). Verificado el 3-ago-2026.
        if ("/firma" in s or ruta.name.startswith("firma")
                or "/correo" in s or ruta.name.startswith("correo")):
            return reglas_html(ruta)
        return []
    return []


# ══════════════════════════════════════════════ capa 2 · revisión visual
PROMPT = """Eres el auditor de marca de IAvanza. Mira la imagen y responde SÓLO con JSON.

Reglas de esta marca, en orden de gravedad:
1. El logo va COMPLETO: ni cortado, ni tapado, ni deformado, ni estirado.
2. El texto NUNCA tapa un rostro. Ni el logo tampoco.
3. Nada se sale del lienzo ni se pisa con otro elemento.
4. Todo el texto se lee: contraste suficiente y sin quedar encima de una zona con detalle.
5. El logo tiene aire alrededor: al menos un tercio de la altura del isotipo, libre.
6. La jerarquía se entiende: se ve qué es el titular y qué es lo secundario.

Contexto de la pieza: {contexto}

Devuelve exactamente esta forma, sin texto alrededor:
{{"ok": true/false, "hallazgos": [{{"gravedad": "error"|"aviso", "regla": "<una de las 6>",
"que": "<qué está mal, concreto>", "donde": "<en qué parte de la imagen>"}}]}}

Si está todo bien: {{"ok": true, "hallazgos": []}}
No inventes problemas. Si dudas, no lo reportes."""


_SIN_SESION = False        # se pone a True en cuanto el CLI dice que no hay sesión


def _runner():
    """Con qué se puede llamar al modelo pequeño. Devuelve («cli»|«api»|None, detalle)."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "api", "ANTHROPIC_API_KEY"       # la API va directa: no depende de una sesión
    cli = shutil.which("claude")
    if cli and not _SIN_SESION:
        return "cli", cli
    return None, None


def _cache():
    if CACHE.exists():
        try:
            return json.loads(CACHE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _guardar(c):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def revision_visual(png, contexto, modo, detalle):
    """Manda el PNG al modelo pequeño. Devuelve lista de (gravedad, regla, mensaje)."""
    prompt = PROMPT.format(contexto=contexto)
    try:
        if modo == "cli":
            # Se limpian las variables de la sesión padre: si el CLI se lanza desde dentro
            # de otra sesión de Claude Code hereda su contexto y se comporta raro.
            entorno = {k: v for k, v in os.environ.items()
                       if not k.startswith(("CLAUDE_CODE_", "CLAUDE_AGENT_"))}
            r = subprocess.run([detalle, "-p", f"{prompt}\n\nLa imagen está en: {png}",
                                "--model", MODELO, "--allowedTools", "Read",
                                "--output-format", "text"],
                               capture_output=True, text=True, timeout=180, env=entorno)
            salida = r.stdout + r.stderr
            if re.search(r"not logged in|/login|please run", salida, re.I):
                return [("info", "modelo",
                         "el CLI de Claude está instalado pero SIN SESIÓN. Abre una terminal, "
                         "escribe `claude`, haz `/login` una vez, y la revisión visual se "
                         "enciende sola a partir de ahí")]
        else:
            import urllib.request
            cuerpo = json.dumps({
                "model": MODELO, "max_tokens": 900,
                "messages": [{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                 "data": base64.b64encode(
                                                     Path(png).read_bytes()).decode()}},
                    {"type": "text", "text": prompt}]}]}).encode()
            req = urllib.request.Request(
                os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")
                + "/v1/messages", data=cuerpo,
                headers={"content-type": "application/json",
                         "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                         "anthropic-version": "2023-06-01"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                salida = "".join(b.get("text", "") for b in json.loads(resp.read())["content"])
    except Exception as e:
        return [("info", "modelo", f"la revisión visual no pudo correr: {type(e).__name__}")]

    m = re.search(r"\{.*\}", salida, re.S)
    if not m:
        return [("info", "modelo", "el modelo no devolvió JSON")]
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return [("info", "modelo", "el JSON del modelo no se pudo leer")]
    return [(h.get("gravedad", "aviso"), f"visual/{h.get('regla', '?')}",
             f"{h.get('que', '')} ({h.get('donde', '')})")
            for h in d.get("hallazgos", [])]


# ══════════════════════════════════════════════ orquestación
def revisar(rutas, contexto="", con_modelo=True, silencioso=False, fuentes=None):
    """La que llaman los generadores. Devuelve el número de errores duros.

    `fuentes` es {ruta: texto_svg} para las piezas que se entregan en PNG y cuyo SVG no queda
    en disco (el kit de webinar). Con eso las reglas duras también corren sobre ellas.
    """
    if os.environ.get("IAVANZA_SIN_AUDITORIA"):
        return 0
    if os.environ.get("IAVANZA_SIN_MODELO"):
        con_modelo = False

    rutas = [Path(r) for r in rutas]
    fuentes = {Path(k): v for k, v in (fuentes or {}).items()}
    modo, detalle = _runner() if con_modelo else (None, None)
    cache = _cache() if modo else {}
    hallazgos, errores = [], 0

    for r in rutas:
        if not r.exists():
            continue
        propios = reglas(r, fuentes.get(r))
        if modo:
            png = r if r.suffix.lower() == ".png" else r.with_suffix(".png")
            if png.exists():
                h = hashlib.sha256(png.read_bytes()).hexdigest()[:16]
                if h in cache:
                    propios += [tuple(x) for x in cache[h]]
                else:
                    v = revision_visual(png, contexto or r.name, modo, detalle)
                    if any("SIN SESIÓN" in x[2] for x in v):
                        global _SIN_SESION           # una vez es suficiente: no se cachea
                        _SIN_SESION = True
                        modo = None
                        propios += v
                    else:
                        cache[h] = [list(x) for x in v]
                        propios += v
        for g, regla, msg in propios:
            hallazgos.append((g, r.name, regla, msg))
            if g == "error":
                errores += 1
    if modo:
        _guardar(cache)

    if not silencioso:
        _imprimir(hallazgos, len(rutas), modo, con_modelo)
    return errores


def _imprimir(hallazgos, n, modo, con_modelo):
    icono = {"error": "✗", "aviso": "⚠", "info": "·"}
    if not hallazgos:
        print(f"  ✓ auditoría de marca: {n} pieza(s), nada que corregir")
    else:
        print(f"  auditoría de marca — {n} pieza(s):")
        agrupado = {}
        for g, archivo, regla, msg in hallazgos:
            agrupado.setdefault((g, regla, msg), []).append(archivo)
        orden = {"error": 0, "aviso": 1, "info": 2}
        for (g, regla, msg), archivos in sorted(agrupado.items(),
                                                key=lambda x: (orden.get(x[0][0], 3), x[0][1])):
            donde = archivos[0] if len(archivos) == 1 else f"{len(archivos)} piezas"
            print(f"    {icono.get(g, '·')} [{regla}] {donde}: {msg}")
            if len(archivos) > 1:
                print(f"        {', '.join(sorted(archivos)[:6])}"
                      f"{'…' if len(archivos) > 6 else ''}")
    if con_modelo and not modo:
        if shutil.which("claude"):
            print("    · sólo reglas duras: el CLI de Claude está instalado pero sin sesión. "
                  "Corre `claude` en una terminal y haz `/login` una vez.")
        else:
            print(f"    · sólo reglas duras: falta el CLI de Claude o ANTHROPIC_API_KEY para la "
                  f"revisión visual con {MODELO.split('-2')[0]}")


def desde_generador(rutas, contexto="", fuentes=None):
    """La llaman los generadores al terminar. Envuelta en try/except a propósito: una
    auditoría que rompa la generación de la pieza es peor que no tenerla."""
    try:
        return revisar(rutas, contexto, fuentes=fuentes)
    except Exception as e:                      # noqa: BLE001
        print(f"  · la auditoría no pudo correr ({type(e).__name__}). La pieza está bien "
              f"generada; revísala a mano o corre: python3 auditoria.py --todo")
        return 0


def todas():
    fuera = CARPETAS_FUERA + ("_salida",)
    out = []
    for pat in ("*.svg", "*.html"):
        for r in RAIZ.rglob(pat):
            if not any(p in r.parts for p in fuera) and not r.name.startswith("_"):
                out.append(r)
    # Los PNG que NO tienen SVG hermano son piezas de verdad, no derivados: el kit de webinar
    # se entrega en PNG porque Zoom no acepta SVG. Sin esto, `--todo` no los miraba siquiera.
    # Cualquier carpeta que empiece por «_» queda fuera — ahí viven los PNG derivados de un
    # SVG que sí se audita (logo/comunidades/_png/, por ejemplo).
    for r in RAIZ.rglob("*.png"):
        rel = r.relative_to(RAIZ)
        if (any(p in r.parts for p in fuera) or any(p.startswith("_") for p in rel.parts)
                or r.with_suffix(".svg").exists()):
            continue
        out.append(r)
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description="Auditoría de buen uso de marca",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("piezas", nargs="*", help="Archivos SVG o HTML a revisar")
    ap.add_argument("--todo", action="store_true", help="Todas las piezas del sistema")
    ap.add_argument("--sin-modelo", action="store_true", dest="sin_modelo",
                    help="Sólo las reglas duras, sin llamar al modelo")
    ap.add_argument("--contexto", default="", help="Qué es la pieza, para el modelo")
    a = ap.parse_args()

    rutas = todas() if a.todo else [Path(p) for p in a.piezas]
    if not rutas:
        ap.error("dime qué revisar, o usa --todo")
    print(f"\n▸ auditoría de marca — {len(rutas)} pieza(s)")
    errores = revisar(rutas, a.contexto, con_modelo=not a.sin_modelo)
    print()
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
