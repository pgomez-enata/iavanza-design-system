#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
carrusel.py — carrusel de IAvanza en 1080×1350, una lámina por imagen.

El contenido se escribe en un guion de texto (ver guion.py) y el diseño lo pone la
máquina: así el que escribe no pelea con la maqueta.

    python3 carrusel.py --plantilla-guion > mi-carrusel.txt     # saca el ejemplo
    python3 carrusel.py --guion mi-carrusel.txt --nombre finanzas --pdf

    → _salida/carrusel-finanzas/01-portada.png … 07-cierre.png   (para Instagram)
      _salida/carrusel-finanzas/carrusel-finanzas.pdf            (para LinkedIn)
      _salida/carrusel-finanzas/_contacto.png                    (para revisarlo de un vistazo)

DÓNDE SE SUBE CADA COSA
  · Instagram y Facebook: las imágenes PNG, en orden. Súbelas de una vez, no de a una.
  · LinkedIn: el PDF, como «documento». Sale con las flechas de pasar página.
  · WhatsApp: manda el PDF; las imágenes sueltas se pierden en el hilo.

TIPOS DE LÁMINA:  portada · texto · dato · cita · rejilla · directorio · cierre
El texto va en Archivo convertido a trazo: se ve igual en cualquier máquina.
"""

import argparse, re, subprocess, sys
from pathlib import Path
import guion
import auditoria
from entorno import exige
from piezas import (Col, ajustar, envolver, inline, pintar, repartir, tam_para_ancho,
                    XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

W, H    = 1080, 1350
MARGEN  = 72
BARRA_H = 28
LOGO_W  = 220
TIPOS   = ("portada", "texto", "dato", "cita", "rejilla", "directorio", "cierre")


# ────────────────────────────────────────────────────────────────── utilería
def _rayo_d():
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    d = re.search(r'<path d="([^"]+)"', iso).group(1)
    return "M" + d.split("M")[1].strip()


def _lockup_alto(ancho):
    lk = (RAIZ / "logo" / "iavanza-lockup.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([\d.\s-]+)"', lk).group(1).split()
    return ancho * float(vb[3]) / float(vb[2])


_ISO = None


def _iso():
    """(path, ancho, alto) del isotipo. Es el mismo vector del que salen los lockups
    de comunidad, así que la «iA» de la rejilla y la del logo son la misma pieza."""
    global _ISO
    if _ISO is None:
        s = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
        vb = re.search(r'viewBox="([\d.\s-]+)"', s).group(1).split()
        _ISO = (re.search(r'<path d="([^"]+)"', s).group(1), float(vb[2]), float(vb[3]))
    return _ISO


# Una línea de tres palabras por comunidad. Es lo que hace útil la lámina «rejilla»: con
# sólo el nombre, «IA Maker» o «IA Social» no le dicen nada a quien llega de fuera. Es
# contenido editorial, no dato de marca, y por eso vive aquí y no en tokens.json; una
# comunidad puede pisar el suyo poniendo `descriptor` en su token.
DESCRIPTOR = {
    "design":     "Diseño",
    "social":     "Emprendimiento social",
    "automate":   "Automatización y agentes",
    "desarrolla": "Desarrollo",
    "datos":      "Datos y análisis",
    "maker":      "Hardware y robótica",
    "finance":    "Finanzas",
    "jci":        "El puente con JCI",
    "safety":     "Usar IA sin exponerse",
    "legal":      "Legal y datos",
    "human":      "Vacantes y reclutamiento",
    "teachers":   "Enseñar con IA",
    "puyadores":  "El grupo madre",
}


def comunidades():
    """Las comunidades de tokens.json, en el orden en que están declaradas.

    `hereda_de: primario` se resuelve aquí: Puyadores no tiene color propio, es el azul de
    la marca, y si el primario cambia, la lámina cambia con él. Cualquier comunidad que se
    dé de alta en los tokens entra sola: lo único que hay que escribirle es el descriptor.
    """
    out = []
    for k, v in TOK["color"]["comunidades"].items():
        if k.startswith("_") or not isinstance(v, dict) or "hex" not in v:
            continue
        out.append({
            "clave": k,
            "nombre": v["nombre"],
            "hex": ROLE["primario"] if v.get("hereda_de") == "primario" else v["hex"],
            "descriptor": v.get("descriptor") or DESCRIPTOR.get(k, ""),
        })
    return out


LOGO_H = _lockup_alto(LOGO_W)
LOGO_Y = H - BARRA_H - 46 - LOGO_H
LIMITE = LOGO_Y - 56              # por debajo de esto no baja el contenido


def montar(fabrica, ancla="centro", arriba=None, abajo=LIMITE):
    """Arma el bloque, lo encoge si no cabe y lo coloca: centrado en el hueco o pegado abajo."""
    arriba = 210 if arriba is None else arriba
    for esc in (1.0, .94, .88, .82, .76, .70, .64, .58, .52):
        col = fabrica(esc)
        if col.y <= abajo - arriba:
            break
    dy = {"abajo": abajo - col.y, "arriba": arriba}.get(ancla, arriba + (abajo - arriba - col.y) / 2)
    return [f'<g transform="translate(0 {dy:.1f})">', *col.p, "</g>"]


# ──────────────────────────────────────────────────────────── cromo compartido
def _fondo(tema, uid):
    """Fondo, trama de puntos y rayo. `tema` = azul | blanco."""
    AZUL, BLANCO, INK = ROLE["primario"], PRIM["blanco"], PRIM["ink"]
    if tema == "azul":
        bg, acento, op_dots, op_rayo = AZUL, BLANCO, .20, .075
    else:
        bg, acento, op_dots, op_rayo = BLANCO, AZUL, .15, .038
    return [
        f'<rect width="{W}" height="{H}" fill="{bg}"/>',
        f'<defs><pattern id="d{uid}" width="42" height="47" patternUnits="userSpaceOnUse">'
        f'<circle cx="21" cy="23.5" r="6.4" fill="{acento}" fill-opacity="{op_dots}"/></pattern>'
        f'<clipPath id="c{uid}"><rect width="{W}" height="{H}"/></clipPath></defs>',
        # el rayo del isotipo, enorme y tenue, saliéndose por la esquina de abajo a la derecha
        f'<g clip-path="url(#c{uid})"><g transform="translate(660 210) scale(21)" opacity="{op_rayo}">'
        f'<path d="{_rayo_d()}" fill="{acento}"/></g></g>',
        f'<rect x="{W-290}" y="0" width="290" height="230" fill="url(#d{uid})"/>',
        f'<rect x="0" y="{H-BARRA_H-200}" width="210" height="200" fill="url(#d{uid})"/>',
    ]


def _remate(tema, i, total, desliza=False):
    """Logo abajo a la izquierda, contador abajo a la derecha, barra de cierre."""
    AZUL, BLANCO, INK, VELO = ROLE["primario"], PRIM["blanco"], PRIM["ink"], PRIM["gris-velo"]
    claro = tema == "azul"
    lock = "iavanza-lockup-blanco.svg" if claro else "iavanza-lockup.svg"
    tinta = BLANCO if claro else INK
    p = [inline(RAIZ / "logo" / lock, f"lk{i}-", MARGEN, LOGO_Y, LOGO_W)]

    base = LOGO_Y + LOGO_H / 2 + 9
    if desliza:
        txt, cap = "DESLIZA", 22
        tam = BOLD.tam_para_caja_alta(cap)
        tr = 0.10 * tam
        anc = BOLD.ancho(txt, tam, tr)
        ico = "flecha-blanco.svg" if claro else "flecha.svg"
        p.append(BOLD.paths(txt, tam, W - MARGEN - anc - 52, base, tinta, tracking=tr))
        p.append(inline(RAIZ / "iconos" / ico, f"fl{i}-", W - MARGEN - 40, base - 27, 40, 40))
    elif total > 1:
        txt = f"{i:02d}/{total:02d}"
        tam = BOLD.tam_para_caja_alta(22)
        p.append(BOLD.paths(txt, tam, W - MARGEN - BOLD.ancho(txt, tam), base,
                            VELO if claro else PRIM["slate"]))

    # ⚠️ sobre azul el segundo tramo va en CIAN, no en ink: el ink sobre azul da 2,60:1,
    #    el par que DESIGN.md §1.2 prohíbe, y esa mitad de la barra se volvía invisible.
    corte = W * 0.49
    izq = BLANCO if claro else AZUL
    der = PRIM["cian"] if claro else PRIM["ink"]
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{corte:.0f}" height="{BARRA_H}" fill="{izq}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-BARRA_H}" width="{W-corte:.0f}" height="{BARRA_H}" fill="{der}"/>')
    return p


def _envolver(partes, i, tipo, total):
    cab = (f'<!-- GENERADO por carrusel.py — lámina {i} de {total} («{tipo}»), 1080x1350.\n'
           f'     El contenido sale del guion; para cambiarlo, edita el .txt y vuelve a correrlo. -->\n')
    return envolver("\n".join(partes), W, H, f"IAvanza — carrusel {i}/{total}", cab)


# ─────────────────────────────────────────────────────────────────── láminas
def portada(L, i, total):
    """La primera: sólo el titular. Se pega abajo, con el logo debajo — así el título
    cae donde el ojo entra en el feed y no queda flotando en el medio."""
    BLANCO, CIAN, VELO = PRIM["blanco"], PRIM["cian"], PRIM["gris-velo"]

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, MARGEN)
        if L.txt("antetitulo"):
            c.texto(L.txt("antetitulo").upper(), BOLD, [24 * esc, 21 * esc], VELO, 2, 1.6, tracking=0.09)
            c.aire(30 * esc)
        c.texto(L.txt("titulo").upper(), XBOLD,
                [x * esc for x in (80, 72, 64, 57, 50, 44)], BLANCO, 6, 1.26)
        c.aire(48 * esc)
        c.regla(150 * esc, 8 * esc, CIAN)
        if L.txt("bajada"):
            c.aire(46 * esc)
            c.texto(L.txt("bajada"), REGULAR, [x * esc for x in (32, 28, 25)], VELO, 3, 1.5)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica, ancla="abajo", arriba=300, abajo=LIMITE - 26)
                     + _remate("azul", i, total, desliza=True), i, "portada", total)


def texto(L, i, total):
    """La de contenido. Si el guion trae `numero`, va en una chapa azul arriba:
    en un carrusel de «cinco errores» el lector quiere saber por dónde va."""
    AZUL, INK, SLATE, BLANCO = ROLE["primario"], PRIM["ink"], PRIM["slate"], PRIM["blanco"]

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, MARGEN)
        if L.txt("numero"):
            c.chapa(L.txt("numero"), 34 * esc, AZUL, BLANCO)
        else:
            c.regla(120 * esc, 7 * esc, AZUL)
        c.aire(44 * esc)
        # ⚠ interlínea 1.40, MEDIDA, no elegida: en Archivo-SemiExpanded-ExtraBold la cola de
        #   la g/j/y baja a −0,293 cajas altas y la f sube a 1,0714, así que dos líneas base
        #   necesitan 1,3644 para no tocarse. Con el 1,30 que había, el titular «Ocho reglas,
        #   y se leen en un minuto» salía con el rabo de la «g» soldado al punto de la «i» de
        #   abajo — medido: cero filas de fondo limpio entre las dos líneas.
        #   (El titular de PORTADA va en caja alta y necesita 1,548; ése sigue en 1,26.)
        c.texto(L.txt("titulo"), XBOLD, [x * esc for x in (58, 52, 46, 41, 36)], AZUL, 4, 1.40)
        if L.txt("cuerpo"):
            c.aire(38 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (32, 29, 26, 24)], INK, 8, 1.62)
        if L.items:
            c.aire(46 * esc)
            capi = 28 * esc
            tami = REGULAR.tam_para_caja_alta(capi)
            for k, it in enumerate(L.items):
                lineas = repartir(it, REGULAR, tami, c.ancho - capi * 2.2)
                c.p.append(inline(RAIZ / "iconos" / "check.svg", f"ck{i}-{k}-",
                                  MARGEN, c.y + capi * 0.02, capi * 1.5, capi * 1.5))
                for j, l in enumerate(lineas):
                    c.p.append(REGULAR.paths(l, tami, MARGEN + capi * 2.2,
                                             c.y + capi * 1.12 + j * capi * 1.55, SLATE))
                c.y += capi * 1.5 + (len(lineas) - 1) * capi * 1.55 + capi * 0.6
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica, ancla="arriba", arriba=300)
                     + _remate("blanco", i, total), i, "texto", total)


def dato(L, i, total):
    """Una sola cifra, a todo lo ancho. Es la lámina que se comparte en captura."""
    BLANCO, CIAN, VELO = PRIM["blanco"], PRIM["cian"], PRIM["gris-velo"]

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, x=W / 2, centrado=True)
        c.gigante(L.txt("numero") or "00", XBOLD, BLANCO, 250 * esc)
        c.aire(52 * esc)
        c.regla(150 * esc, 8 * esc, CIAN)
        if L.txt("titulo"):
            c.aire(52 * esc)
            c.texto(L.txt("titulo"), BOLD, [x * esc for x in (46, 41, 36, 32)], BLANCO, 4, 1.36)
        if L.txt("cuerpo"):
            c.aire(40 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (28, 25, 23)], VELO, 4, 1.58)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "dato", total)


def cita(L, i, total):
    AZUL, INK, CIAN = ROLE["primario"], PRIM["ink"], PRIM["cian"]

    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 16, MARGEN)
        c.comilla(72 * esc, AZUL)      # la comilla, del tamaño de un titular
        c.aire(34 * esc)
        c.texto(L.txt("cita"), XBOLD, [x * esc for x in (60, 54, 48, 42, 37)], INK, 6, 1.34)
        if L.txt("autor"):
            c.aire(52 * esc)
            capa = 26 * esc
            tama = BOLD.tam_para_caja_alta(capa)
            c.p.append(f'<rect x="{MARGEN}" y="{c.y + capa*0.35:.1f}" width="{54*esc:.1f}" '
                       f'height="{6*esc:.1f}" fill="{AZUL}" rx="{3*esc:.1f}"/>')
            for j, l in enumerate(repartir(L.txt("autor"), BOLD, tama, c.ancho - 80 * esc)):
                c.p.append(BOLD.paths(l, tama, MARGEN + 80 * esc, c.y + capa + j * capa * 1.5, AZUL))
                if j:
                    c.y += capa * 1.5
            c.y += capa * 1.3
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica) + _remate("blanco", i, total),
                     i, "cita", total)


def _ficha(c, x, y, lado, tam_n, tam_d):
    """Una comunidad: pastilla de su color con la «iA» en blanco + nombre + descriptor."""
    d_iso, iso_w, iso_h = _iso()
    e = lado / iso_w * 0.60
    iw, ih = iso_w * e, iso_h * e
    tx = x + lado + lado * 0.30
    return [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{lado:.1f}" height="{lado:.1f}" '
        f'rx="{lado*0.28:.1f}" fill="{c["hex"]}"/>',
        f'<g transform="translate({x+(lado-iw)/2:.2f} {y+(lado-ih)/2:.2f}) scale({e:.5f})">'
        f'<path d="{d_iso}" fill="{PRIM["blanco"]}" fill-rule="evenodd"/></g>',
        BOLD.paths(c["nombre"], tam_n, tx, y + lado * 0.44, PRIM["ink"]),
        REGULAR.paths(c["descriptor"], tam_d, tx, y + lado * 0.83, PRIM["slate"]),
    ]


def rejilla(L, i, total):
    """Todas las comunidades a la vez, en dos columnas, cada una con su color y su
    descriptor. Es la lámina que contesta «¿y qué hay dentro?» de un vistazo.

    Se dibuja SIEMPRE desde `color.comunidades` de tokens.json: no lleva lista propia, así
    que dar de alta una comunidad en los tokens la mete aquí sin tocar esta función.
    Sin enlaces: en una imagen no se tocan.
    """
    AZUL, INK = ROLE["primario"], PRIM["ink"]
    cs = comunidades()
    cols = 2
    filas = -(-len(cs) // cols)
    hueco = 44
    col_w = (W - 2 * MARGEN - hueco) / cols

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, MARGEN)
        c.regla(120 * esc, 7 * esc, AZUL)
        c.aire(38 * esc)
        c.texto(L.txt("titulo") or f"LAS {len(cs)} COMUNIDADES", XBOLD,
                [x * esc for x in (58, 52, 46, 41)], AZUL, 2, 1.24)
        if L.txt("cuerpo"):
            c.aire(26 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (28, 25, 23)], INK, 3, 1.55)
        c.aire(50 * esc)

        lado = 78 * esc
        ancho_txt = col_w - lado * 1.30
        # ⚠ un solo cuerpo para todas: el que deje caber el nombre más ancho. Con
        #   `tam_para_ancho` por ficha, «IA Desarrolla» salía más pequeña que «IA Maker»
        #   y la columna se leía descuadrada.
        tam_n = min(BOLD.tam_para_caja_alta(lado * 0.30),
                    min(tam_para_ancho(BOLD, x["nombre"], ancho_txt) for x in cs))
        tam_d = min(REGULAR.tam_para_caja_alta(lado * 0.20),
                    min(tam_para_ancho(REGULAR, x["descriptor"], ancho_txt) for x in cs))
        paso = lado * 1.36
        for k, com in enumerate(cs):
            fx, fy = k // filas, k % filas
            c.p += _ficha(com, MARGEN + fx * (col_w + hueco), c.y + fy * paso,
                          lado, tam_n, tam_d)
        c.y += paso * filas - (paso - lado)
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica, ancla="arriba", arriba=230)
                     + _remate("blanco", i, total), i, "rejilla", total)


def directorio(L, i, total):
    """Unas pocas entradas con su código QR, para repartir enlaces en una imagen.

    Cada renglón del guion es una entrada, y aquí la barra SEPARA CAMPOS (no fuerza salto
    de línea como en las demás láminas):

        - Etiqueta | una línea de qué es | https://…  | clave-de-color

    El cuarto campo es opcional: si la etiqueta coincide con el nombre o la clave de una
    comunidad de tokens.json, el color se toma de ahí solo. Sin URL, la entrada sale con
    «abre pronto» en vez del QR — así una comunidad anunciada pero sin grupo todavía no
    obliga a rehacer la lámina.

    ⚠ El QR existe porque un enlace escrito en una imagen NO se toca. Y en un documento de
      LinkedIn los hipervínculos del PDF tampoco son fiables: en el móvil no funcionan y en
      escritorio va a rachas. El enlace de verdad va SIEMPRE en el pie del post o en el
      primer comentario; esta lámina es para quien tiene el teléfono en la mano.
      Van dos entradas por lámina o cuatro: con más, el QR baja de 170 px y deja de leerse
      cómodo desde una pantalla.
    """
    from certificado import _qr
    AZUL, INK, SLATE, BLANCO = ROLE["primario"], PRIM["ink"], PRIM["slate"], PRIM["blanco"]
    porclave = {c["clave"]: c for c in comunidades()}
    pornombre = {c["nombre"].lower(): c for c in comunidades()}

    entradas = []
    for it in L.items:
        campos = [x.strip() for x in it.split("|")]
        etq = campos[0]
        linea = campos[1] if len(campos) > 1 else ""
        url = campos[2] if len(campos) > 2 and campos[2] else ""
        com = porclave.get(campos[3]) if len(campos) > 3 else None
        com = com or pornombre.get(etq.lower())
        entradas.append((etq, linea, url, com["hex"] if com else AZUL))

    cols = 2 if len(entradas) > 1 else 1
    filas = -(-len(entradas) // cols)
    hueco = 44
    col_w = (W - 2 * MARGEN - hueco * (cols - 1)) / cols

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, MARGEN)
        c.regla(120 * esc, 7 * esc, AZUL)
        c.aire(34 * esc)
        c.texto(L.txt("titulo") or "ENTRA POR AQUÍ", XBOLD,
                [x * esc for x in (54, 48, 43, 38)], AZUL, 2, 1.24)
        if L.txt("cuerpo"):
            c.aire(24 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (26, 24, 22)], INK, 3, 1.5)
        c.aire(46 * esc)

        # Con dos entradas el QR se hace grande a propósito: son las que importan (la puerta
        # y el grupo madre) y con el tamaño de cuatro la lámina quedaba medio vacía.
        marco = (334 if len(entradas) <= 2 else 214) * esc
        qr = marco * 0.78
        aire = (marco - qr) / 2
        tam_n = min(BOLD.tam_para_caja_alta(30 * esc),
                    min(tam_para_ancho(BOLD, e[0], col_w) for e in entradas))
        tam_l = REGULAR.tam_para_caja_alta(19 * esc)
        alto_txt = 30 * esc + 16 * esc + 2 * 19 * esc * 1.5
        paso = marco + 22 * esc + alto_txt + 34 * esc

        for k, (etq, linea, url, color) in enumerate(entradas):
            fx, fy = k % cols, k // cols
            x = MARGEN + fx * (col_w + hueco)
            y = c.y + fy * paso
            c.p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{marco:.1f}" '
                       f'height="{marco:.1f}" rx="{marco*0.14:.1f}" fill="{color}"/>')
            if url:
                c.p.append(f'<rect x="{x+aire*0.45:.1f}" y="{y+aire*0.45:.1f}" '
                           f'width="{marco-aire*0.9:.1f}" height="{marco-aire*0.9:.1f}" '
                           f'rx="{marco*0.08:.1f}" fill="{BLANCO}"/>')
                c.p.append(f'<g transform="translate({x+aire:.1f} {y+aire:.1f})">'
                           f'{_qr(url, qr)}</g>')
                # La zona tocable, para cuando el PDF se comparte suelto (por WhatsApp o
                # por correo, donde los enlaces del PDF SÍ funcionan). La lee redes.py.
                c.p.append(f'<!-- ZONA {x:.1f} {y:.1f} {marco:.1f} {marco:.1f} {url} -->')
            else:
                cap = 20 * esc
                t = BOLD.tam_para_caja_alta(cap)
                c.p.append(BOLD.paths("ABRE", t, x + (marco - BOLD.ancho("ABRE", t)) / 2,
                                      y + marco / 2 - cap * 0.25, BLANCO))
                c.p.append(BOLD.paths("PRONTO", t, x + (marco - BOLD.ancho("PRONTO", t)) / 2,
                                      y + marco / 2 + cap * 1.25, BLANCO))
            ty = y + marco + 22 * esc + 30 * esc
            c.p.append(BOLD.paths(etq, tam_n, x, ty, INK))
            for j, l in enumerate(repartir(linea, REGULAR, tam_l, col_w)[:2]):
                c.p.append(REGULAR.paths(l, tam_l, x, ty + 16 * esc + (j + 1) * 19 * esc * 1.5,
                                         SLATE))
        c.y += paso * filas - 34 * esc
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica, ancla="arriba", arriba=210)
                     + _remate("blanco", i, total), i, "directorio", total)


def cierre(L, i, total):
    """La última: qué quieres que haga el que llegó hasta aquí."""
    BLANCO, CIAN, VELO = PRIM["blanco"], PRIM["cian"], PRIM["gris-velo"]

    def fabrica(esc):
        c = Col(W - 2 * MARGEN, x=W / 2, centrado=True)
        c.texto(L.txt("titulo") or "¿TE SIRVIÓ?", XBOLD,
                [x * esc for x in (70, 62, 55, 48)], BLANCO, 3, 1.24)
        if L.txt("cuerpo"):
            c.aire(38 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (30, 27, 24)], VELO, 3, 1.55)
        if L.txt("qr"):
            from certificado import _qr
            c.aire(56 * esc)
            lado = 230 * esc
            c.p.append(f'<rect x="{W/2-lado/2-20:.1f}" y="{c.y:.1f}" width="{lado+40:.1f}" '
                       f'height="{lado+40:.1f}" fill="{BLANCO}" rx="20"/>')
            c.p.append(f'<g transform="translate({W/2-lado/2:.1f} {c.y+20:.1f})">'
                       f'{_qr(L.txt("qr"), lado)}</g>')
            c.y += lado + 40
        if L.txt("cta"):
            c.aire(56 * esc)
            c.gigante(L.txt("cta"), XBOLD, CIAN, 40 * esc)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "cierre", total)


LAMINAS = {"portada": portada, "texto": texto, "dato": dato, "cita": cita,
           "rejilla": rejilla, "directorio": directorio, "cierre": cierre}


# ──────────────────────────────────────────────────────────────────── salida
def _contacto(pngs, destino, cols=4):
    """Hoja de contacto: todas las láminas en una rejilla, para revisar el orden de un vistazo."""
    from PIL import Image
    lado = 300
    alto = int(lado * H / W)
    filas = (len(pngs) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * lado + (cols + 1) * 16, filas * alto + (filas + 1) * 16), "#F3F4F4")
    for k, ruta in enumerate(pngs):
        im = Image.open(ruta).convert("RGB").resize((lado, alto), Image.LANCZOS)
        c, f = k % cols, k // cols
        hoja.paste(im, (16 + c * (lado + 16), 16 + f * (alto + 16)))
    hoja.save(destino)
    return destino


def generar(laminas, out, nombre, pdf=False, png=True):
    out.mkdir(parents=True, exist_ok=True)
    for k, L in enumerate(laminas, 1):
        if L.tipo not in LAMINAS:
            print(f"  ⚠  la lámina {k} es de tipo «{L.tipo}», que el carrusel no conoce. "
                  f"Tipos válidos: {', '.join(TIPOS)}. La salto.")
    laminas = [L for L in laminas if L.tipo in LAMINAS]
    total = len(laminas)
    svgs, pngs = [], []
    for i, L in enumerate(laminas, 1):
        svg = out / f"{i:02d}-{L.tipo}.svg"
        svg.write_text(LAMINAS[L.tipo](L, i, total), encoding="utf-8")
        svgs.append(svg)
        if png:
            p = svg.with_suffix(".png")
            subprocess.run(["rsvg-convert", str(svg), "-w", str(W), "-o", str(p)], check=True)
            pngs.append(p)
        print(f"  ✓ {svg.stem}")

    if pngs:
        _contacto(pngs, out / "_contacto.png")
        print(f"  ✓ _contacto.png  (las {len(pngs)} láminas en una hoja)")
    if pdf and svgs:
        trozos = []
        for s in svgs:
            t = s.with_suffix(".pdf.tmp")
            subprocess.run(["rsvg-convert", "-f", "pdf", str(s), "-o", str(t)], check=True)
            trozos.append(t)
        final = out / f"carrusel-{nombre}.pdf"
        subprocess.run(["pdfunite", *[str(t) for t in trozos], str(final)], check=True)
        for t in trozos:
            t.unlink(missing_ok=True)
        print(f"  ✓ {final.name}  ← esto es lo que se sube a LinkedIn como «documento»")
    return svgs


def main():
    ap = argparse.ArgumentParser(description="Carrusel de IAvanza 1080×1350",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--guion", help="Archivo de texto con el contenido (ver guion.py)")
    ap.add_argument("--nombre", default="", help="Nombre corto de la carpeta de salida")
    ap.add_argument("--salida", default="", help="Carpeta de salida (por defecto _salida/carrusel-<nombre>)")
    ap.add_argument("--pdf", action="store_true", help="Saca además el PDF (el de LinkedIn)")
    ap.add_argument("--sin-png", action="store_true", dest="sin_png", help="Sólo los SVG")
    ap.add_argument("--plantilla-guion", action="store_true", dest="plantilla_guion",
                    help="Escribe por pantalla un guion de ejemplo")
    ap.add_argument("--plantilla", action="store_true",
                    help="Renderiza el guion de ejemplo en plantillas/carrusel/")
    a = ap.parse_args()
    exige("rsvg-convert")            # antes de escribir nada, no a mitad del lote

    if a.plantilla_guion:
        print(guion.EJEMPLO)
        return

    if a.plantilla:
        laminas = guion.parsear(guion.EJEMPLO)
        (RAIZ / "plantillas").mkdir(exist_ok=True)
        (RAIZ / "plantillas" / "carrusel-guion-ejemplo.txt").write_text(guion.EJEMPLO, encoding="utf-8")
        svgs = generar(laminas, RAIZ / "plantillas" / "carrusel", "ejemplo", pdf=True,
                       png=not a.sin_png)
        auditoria.desde_generador(svgs, "carrusel de ejemplo de IAvanza")
        print("  ✓ plantillas/carrusel-guion-ejemplo.txt  ← cópialo y cambia los textos")
        return

    if not a.guion:
        ap.error("hace falta --guion mi-carrusel.txt  (o --plantilla-guion para ver el ejemplo)")

    laminas = guion.leer(a.guion)
    nombre = a.nombre or Path(a.guion).stem
    out = Path(a.salida) if a.salida else RAIZ / "_salida" / f"carrusel-{nombre}"
    if not out.is_absolute():
        out = RAIZ / out
    print(f"\n▸ carrusel «{nombre}» — {len(laminas)} láminas")
    svgs = generar(laminas, out, nombre, pdf=a.pdf, png=not a.sin_png)
    if len(laminas) > 10:
        print(f"\n  ⚠  son {len(laminas)} láminas. Instagram acepta hasta 20, pero de la 10 en "
              f"adelante casi nadie llega: si puedes, córtalo.")
    auditoria.desde_generador(svgs, f"carrusel de IAvanza: {len(svgs)} láminas 1080x1350")
    print(f"\nEn {out.relative_to(RAIZ) if out.is_relative_to(RAIZ) else out}\n"
          f"  · Instagram y Facebook: sube los PNG en orden, todos de una vez.\n"
          f"  · LinkedIn: sube el PDF como «documento».\n"
          f"  · Mira _contacto.png antes de publicar, para comprobar el orden.\n")


if __name__ == "__main__":
    main()
