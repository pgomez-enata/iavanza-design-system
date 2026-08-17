#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
presentacion.py — la presentación 16:9 de IAvanza, en los dos formatos que hacen falta.

Un deck se edita mil veces, así que aquí hay DOS caminos y cada uno sirve para algo
distinto:

1) LA PLANTILLA EDITABLE (.pptx) — la que usas el 90% de las veces.

       python3 presentacion.py pptx
       → plantillas/presentacion-iavanza.pptx

   Se abre en PowerPoint, Keynote o Google Slides. Trae una lámina de cada tipo ya
   maquetada: duplicas la que necesites y cambias el texto. ⚠️ Para que se vea con la
   tipografía de la marca hay que tener Archivo instalada (fuentes/LEEME.md); si no,
   sale en la de sistema y se descoloca un poco.

2) EL DECK RENDERIZADO (SVG + PDF) — cuando tiene que verse exacto.

       python3 presentacion.py deck --guion mi-charla.txt --nombre charla

   El contenido va en un guion de texto (ver guion.py) y el diseño lo pone la máquina.
   El texto sale convertido a trazo, así que **no hace falta instalar nada** y se ve
   idéntico en cualquier ordenador o proyector. Es lo que conviene mandar por correo o
   subir a LinkedIn.

TIPOS DE LÁMINA
  sin foto:  portada · seccion · texto · dos-columnas · dato · cita · cierre
  con foto:  foto (a sangre, con velo) · foto-texto (media y media) · ponente · galeria

Las láminas con foto cumplen solas la regla de marca de que EL TEXTO NO TAPA CARAS: Vision
localiza todas las caras de la imagen y el generador elige la zona de texto que no pisa
ninguna. Si no encuentra caras lo dice, porque entonces la regla no se está comprobando.
"""

import argparse, re, subprocess, sys
from pathlib import Path
import guion
import auditoria
from entorno import exige
from piezas import (Col, ajustar, cubrir, envolver, imagen, inline, pintar, repartir,
                    silueta_rayo, tam_para_ancho,
                    XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

W, H    = 1920, 1080
MARGEN  = 120
BARRA_H = 36
LOGO_W  = 300
TIPOS   = ("portada", "seccion", "texto", "dos-columnas", "dato", "cita", "cierre",
           "foto", "foto-texto", "ponente", "galeria")

AZUL   = ROLE["primario"]
INK    = PRIM["ink"]
BLANCO = PRIM["blanco"]
CIAN   = PRIM["cian"]
VELO   = PRIM["gris-velo"]
SLATE  = PRIM["slate"]
GRIS   = PRIM["gris-claro"]


def _vb(ruta):
    return [float(t) for t in re.search(r'viewBox="([\d.\s-]+)"',
                                        Path(ruta).read_text(encoding="utf-8")).group(1).split()]


_LK = _vb(RAIZ / "logo" / "iavanza-lockup.svg")
LOGO_H = LOGO_W * _LK[3] / _LK[2]
LOGO_Y = H - BARRA_H - 40 - LOGO_H
LIMITE = LOGO_Y - 44
ARRIBA = 170


def _rejilla(v, paso):
    """Baja v hasta la línea de rejilla anterior, para que la trama no parta los puntos."""
    return int(v - (v % paso))


def _rayo_d():
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    d = re.search(r'<path d="([^"]+)"', iso).group(1)
    return "M" + d.split("M")[1].strip()


# ═══════════════════════════════════════════════════ 1. el deck renderizado (SVG/PDF)
def montar(fabrica, ancla="centro", arriba=ARRIBA, abajo=LIMITE):
    for esc in (1.0, .94, .88, .82, .76, .70, .64, .58, .52):
        col = fabrica(esc)
        if col.y <= abajo - arriba:
            break
    dy = {"abajo": abajo - col.y, "arriba": arriba}.get(ancla, arriba + (abajo - arriba - col.y) / 2)
    return [f'<g transform="translate(0 {dy:.1f})">', *col.p, "</g>"]


def _fondo(tema, uid):
    if tema == "azul":
        bg, acento, op_dots, op_rayo = AZUL, BLANCO, .18, .075
    else:
        bg, acento, op_dots, op_rayo = BLANCO, AZUL, .14, .035
    return [
        f'<rect width="{W}" height="{H}" fill="{bg}"/>',
        f'<defs><pattern id="d{uid}" width="44" height="49" patternUnits="userSpaceOnUse">'
        f'<circle cx="22" cy="24.5" r="6.6" fill="{acento}" fill-opacity="{op_dots}"/></pattern>'
        f'<clipPath id="c{uid}"><rect width="{W}" height="{H}"/></clipPath></defs>',
        f'<g clip-path="url(#c{uid})"><g transform="translate(1320 60) scale(20)" opacity="{op_rayo}">'
        f'<path d="{_rayo_d()}" fill="{acento}"/></g></g>',
        # el borde de dentro va alineado al paso de la rejilla (44×49): la trama arranca en el
        # (0,0) del lienzo, y si el borde cae dentro de un círculo se ve una columna de medias
        # lunas. Lo caza la regla «trama» de auditoria.py; el derecho sangra a propósito.
        f'<rect x="{_rejilla(W-310, 44)}" y="0" width="{W-_rejilla(W-310, 44)}" '
        f'height="{_rejilla(240, 49)}" fill="url(#d{uid})"/>',
    ]


def _remate(tema, i, total, sin_logo=False):
    claro = tema == "azul"
    lock = "iavanza-lockup-blanco.svg" if claro else "iavanza-lockup.svg"
    p = []
    if not sin_logo:
        p.append(inline(RAIZ / "logo" / lock, f"lk{i}-", MARGEN, LOGO_Y, LOGO_W))
    if total > 1:
        txt = f"{i:02d}"
        tam = BOLD.tam_para_caja_alta(22)
        p.append(BOLD.paths(txt, tam, W - MARGEN - BOLD.ancho(txt, tam),
                            LOGO_Y + LOGO_H / 2 + 9, VELO if claro else SLATE))
    # ⚠️ sobre azul el segundo tramo va en CIAN: el ink sobre azul da 2,60:1 (par prohibido
    #    en DESIGN.md §1.2) y la mitad oscura de la barra desaparecía.
    corte = W * 0.49
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{corte:.0f}" height="{BARRA_H}" '
             f'fill="{BLANCO if claro else AZUL}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-BARRA_H}" width="{W-corte:.0f}" height="{BARRA_H}" '
             f'fill="{CIAN if claro else INK}"/>')
    return p


def _envolver(partes, i, tipo, total):
    cab = (f'<!-- GENERADO por presentacion.py — lámina {i} de {total} («{tipo}»), 1920x1080.\n'
           f'     Sale del guion; para cambiar el texto, edita el .txt y vuelve a correrlo. -->\n')
    return envolver("\n".join(partes), W, H, f"IAvanza — lámina {i}/{total}", cab)


def d_portada(L, i, total):
    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 380, MARGEN)
        if L.txt("antetitulo"):
            c.texto(L.txt("antetitulo").upper(), BOLD, [26 * esc, 23 * esc], VELO, 2, 1.6, tracking=0.09)
            c.aire(34 * esc)
        c.texto(L.txt("titulo"), XBOLD, [x * esc for x in (100, 88, 78, 68, 60)], BLANCO, 4, 1.20)
        c.aire(50 * esc)
        c.regla(170 * esc, 9 * esc, CIAN)
        if L.txt("bajada"):
            c.aire(48 * esc)
            c.texto(L.txt("bajada"), REGULAR, [x * esc for x in (34, 30, 27)], VELO, 3, 1.5)
        pie = " · ".join(x for x in (L.txt("autor"), L.txt("fecha")) if x)
        if pie:
            c.aire(46 * esc)
            c.texto(pie, BOLD, [24 * esc, 21 * esc], CIAN, 2, 1.5)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "portada", total)


def d_seccion(L, i, total):
    """El separador. Sirve para respirar entre bloques y para que el que llega tarde
    sepa por dónde va la charla."""
    def fabrica(esc):
        c = Col(W - 2 * MARGEN, MARGEN)
        if L.txt("numero"):
            c.chapa(L.txt("numero"), 40 * esc, BLANCO, AZUL)
            c.aire(50 * esc)
        c.texto(L.txt("titulo").upper(), XBOLD, [x * esc for x in (92, 82, 72, 62)], BLANCO, 3, 1.22)
        if L.txt("cuerpo"):
            c.aire(44 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (32, 29, 26)], VELO, 3, 1.5)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "seccion", total)


def d_texto(L, i, total):
    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 300, MARGEN)
        if L.txt("numero"):
            c.chapa(L.txt("numero"), 30 * esc, AZUL, BLANCO)
        else:
            c.regla(140 * esc, 8 * esc, AZUL)
        c.aire(44 * esc)
        c.texto(L.txt("titulo"), XBOLD, [x * esc for x in (60, 54, 48, 42)], AZUL, 3, 1.28)
        if L.txt("cuerpo"):
            c.aire(40 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (34, 30, 27, 24)], INK, 6, 1.58)
        if L.items:
            c.aire(52 * esc)
            capi = 32 * esc
            tami = REGULAR.tam_para_caja_alta(capi)
            for k, it in enumerate(L.items):
                lineas = repartir(it, REGULAR, tami, c.ancho - capi * 2.2)
                c.p.append(inline(RAIZ / "iconos" / "check.svg", f"ck{i}-{k}-",
                                  MARGEN, c.y, capi * 1.55, capi * 1.55))
                for j, l in enumerate(lineas):
                    c.p.append(REGULAR.paths(l, tami, MARGEN + capi * 2.2,
                                             c.y + capi * 1.15 + j * capi * 1.55, INK))
                c.y += capi * 1.55 + (len(lineas) - 1) * capi * 1.55 + capi * 0.75
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica, ancla="arriba", arriba=200)
                     + _remate("blanco", i, total), i, "texto", total)


def d_dos_columnas(L, i, total):
    p = _fondo("blanco", i)
    ancho_col = (W - 2 * MARGEN - 110) / 2
    y0 = 200
    if L.txt("titulo"):
        cap, lineas = ajustar(L.txt("titulo"), XBOLD, (60, 54, 48, 42), W - 2 * MARGEN, 2)
        p.append(f'<rect x="{MARGEN}" y="{y0}" width="140" height="8" fill="{AZUL}" rx="4"/>')
        g, fin = pintar(lineas, XBOLD, cap, MARGEN, y0 + 44 + cap, AZUL, 1.28)
        p.append(g)
        y0 = fin + cap * 0.3 + 70
    else:
        y0 = 240

    for lado, x in (("izq", MARGEN), ("der", MARGEN + ancho_col + 110)):
        c = Col(ancho_col, x)
        rot, cuerpo = L.txt(f"rotulo_{lado}"), L.txt("izquierda" if lado == "izq" else "derecha")
        if rot:
            c.texto(rot.upper(), BOLD, (28, 25, 22), SLATE, 2, 1.5, tracking=0.07)
            c.aire(26)
            c.regla(64, 6, AZUL)
            c.aire(34)
        if cuerpo:
            c.texto(cuerpo, REGULAR, (32, 29, 26, 23), INK, 10, 1.58)
        p.append(f'<g transform="translate(0 {y0:.1f})">')
        p.extend(c.p)
        p.append("</g>")
    return _envolver(p + _remate("blanco", i, total), i, "dos-columnas", total)


def d_dato(L, i, total):
    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 200, W / 2, centrado=True)
        c.gigante(L.txt("numero") or "00", XBOLD, BLANCO, 260 * esc)
        c.aire(48 * esc)
        c.regla(170 * esc, 9 * esc, CIAN)
        if L.txt("titulo"):
            c.aire(50 * esc)
            c.texto(L.txt("titulo"), BOLD, [x * esc for x in (48, 43, 38, 34)], BLANCO, 3, 1.36)
        if L.txt("cuerpo"):
            c.aire(38 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (30, 27, 24)], VELO, 3, 1.55)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "dato", total)


def d_cita(L, i, total):
    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 300, MARGEN)
        c.comilla(80 * esc, AZUL)
        c.aire(38 * esc)
        c.texto(L.txt("cita"), XBOLD, [x * esc for x in (66, 58, 51, 45, 40)], INK, 5, 1.32)
        if L.txt("autor"):
            c.aire(54 * esc)
            capa = 28 * esc
            tama = BOLD.tam_para_caja_alta(capa)
            c.p.append(f'<rect x="{MARGEN}" y="{c.y + capa*0.36:.1f}" width="{60*esc:.1f}" '
                       f'height="{6*esc:.1f}" fill="{AZUL}" rx="{3*esc:.1f}"/>')
            c.p.append(BOLD.paths(L.txt("autor"), tama, MARGEN + 90 * esc, c.y + capa, AZUL))
            c.y += capa * 1.3
        return c

    return _envolver(_fondo("blanco", i) + montar(fabrica) + _remate("blanco", i, total),
                     i, "cita", total)


def d_cierre(L, i, total):
    def fabrica(esc):
        c = Col(W - 2 * MARGEN - 200, W / 2, centrado=True)
        c.texto(L.txt("titulo") or "¡GRACIAS!", XBOLD,
                [x * esc for x in (96, 84, 74, 64)], BLANCO, 2, 1.22)
        if L.txt("cuerpo"):
            c.aire(42 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [x * esc for x in (34, 30, 27)], VELO, 3, 1.55)
        if L.txt("qr"):
            from certificado import _qr
            c.aire(50 * esc)
            lado = 210 * esc
            c.p.append(f'<rect x="{W/2-lado/2-18:.1f}" y="{c.y:.1f}" width="{lado+36:.1f}" '
                       f'height="{lado+36:.1f}" fill="{BLANCO}" rx="18"/>')
            c.p.append(f'<g transform="translate({W/2-lado/2:.1f} {c.y+18:.1f})">'
                       f'{_qr(L.txt("qr"), lado)}</g>')
            c.y += lado + 36
        if L.txt("cta"):
            c.aire(46 * esc)
            c.gigante(L.txt("cta"), XBOLD, CIAN, 44 * esc)
        return c

    return _envolver(_fondo("azul", i) + montar(fabrica) + _remate("azul", i, total),
                     i, "cierre", total)


# ─────────────────────────────────────────────────────── láminas CON FOTO
# La regla de marca dice que el texto no tapa caras. Para poder cumplirla hay que saber dónde
# están: Vision devuelve todas las cajas de cara (encuadre.caras) y el generador elige la zona
# de texto que no pisa ninguna. Si no encuentra caras lo dice, porque entonces la regla no se
# está comprobando, sólo se está confiando.
ZONAS = {                       # (x, y, ancho, alto) de la zona que ocuparía el texto
    "izquierda": (0, 0, 0.50 * W, H),
    "derecha":   (0.50 * W, 0, 0.50 * W, H),
    "abajo":     (0, 0.50 * H, W, 0.50 * H),
    "arriba":    (0, 0, W, 0.44 * H),
}


def _avisa_caras(ruta, etiqueta, cs):
    """El mensaje honesto cuando la lista de caras sale vacía.

    Vacía significa dos cosas distintas: «en esta foto no hay caras» o «no se pudo mirar»
    (falta swiftc, o cara.swift no compila). Antes se leían igual y la pieza salía diciendo
    que no encontró caras, que suena a limpio. La regla de marca es que el texto no tapa
    caras: si no se comprobó, hay que decir que NO se comprobó.
    """
    if cs:
        return
    from encuadre import vision_motivo
    motivo = vision_motivo()
    if motivo:
        print(f"  ⚠  {etiqueta}: NO se comprobó que el texto no tape caras — {motivo}.\n"
              f"       La pieza sale igual, pero esa regla no está garantizada aquí.")
    else:
        print(f"  · {etiqueta}: Vision no encontró ninguna cara en «{Path(ruta).name}». "
              f"Si en la foto hay gente, míralo tú.")


def _caras_en_lienzo(ruta, fx, fy, esc):
    from encuadre import caras
    return [(fx + c["x"] * esc, fy + c["y"] * esc,
             c["ancho"] * esc, c["alto"] * esc) for c in caras(ruta)]


def _choca(a, b, aire=24):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return (ax - aire < bx + bw and bx - aire < ax + aw
            and ay - aire < by + bh and by - aire < ay + ah)


def _zona_libre(cajas, orden=("izquierda", "derecha", "abajo", "arriba")):
    """La primera zona de texto que no pisa ninguna cara, y si no hay, la de abajo."""
    for nombre in orden:
        if not any(_choca(ZONAS[nombre], c) for c in cajas):
            return nombre, True
    return "abajo", False


def _velo(zona, uid):
    """El velo azul del token de fotografía: degradado que nace en el lado del texto.

    Va de 88 % en el borde del texto a 0 % en el opuesto, que es lo que dice
    `fotografia.velo` para el caso de texto abajo. Aquí vale para los cuatro lados.
    """
    ejes = {"izquierda": ("0", "0", "1", "0"), "derecha": ("1", "0", "0", "0"),
            "abajo": ("0", "1", "0", "0"), "arriba": ("0", "0", "0", "1")}[zona]
    x1, y1, x2, y2 = ejes
    # Con un degradado que baja recto desde el borde, el velo llega al 25 % justo donde está la
    # primera línea del titular y el texto blanco se pierde sobre una foto clara. Va con MESETA:
    # opaco de verdad en toda la franja del texto y sólo después se funde.
    meseta = 0.42 if zona in ("izquierda", "derecha") else 0.38
    return (f'<linearGradient id="v{uid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{AZUL}" stop-opacity="0.90"/>'
            f'<stop offset="{meseta}" stop-color="{AZUL}" stop-opacity="0.84"/>'
            f'<stop offset="{meseta + 0.34:.2f}" stop-color="{AZUL}" stop-opacity="0.20"/>'
            f'<stop offset="1" stop-color="{AZUL}" stop-opacity="0"/></linearGradient>',
            f'<rect width="{W}" height="{H}" fill="url(#v{uid})"/>')


def d_foto(L, i, total):
    """Foto a sangre con el titular encima. La zona de texto la elige el generador."""
    ruta = L.txt("foto")
    if not ruta:
        return d_seccion(L, i, total)
    from PIL import Image
    from encuadre import caras
    iw, ih = Image.open(Path(ruta).expanduser()).size
    cs = caras(ruta)
    _avisa_caras(ruta, f"lámina {i}", cs)
    if cs:
        x0 = min(c["x"] for c in cs) / iw; x1 = max(c["x"] + c["ancho"] for c in cs) / iw
        y0 = min(c["y"] for c in cs) / ih; y1 = max(c["y"] + c["alto"] for c in cs) / ih
        foco = ((x0 + x1) / 2, (y0 + y1) / 2)
    else:
        foco = (0.5, 0.42)
    dfs, cuerpo, (fx, fy, esc) = cubrir(ruta, 0, 0, W, H, foco=foco, uid=f"f{i}")
    cajas = _caras_en_lienzo(ruta, fx, fy, esc)
    zona = L.txt("zona") or None
    if zona and zona not in ZONAS:
        print(f"  · lámina {i}: «zona: {zona}» no existe. Zonas: {', '.join(ZONAS)}. La elijo yo.")
        zona = None
    if zona:
        libre = not any(_choca(ZONAS[zona], c) for c in cajas)
    else:
        zona, libre = _zona_libre(cajas)
    if cajas and not libre:
        print(f"  ⚠  lámina {i}: el texto tapa una cara en cualquiera de las cuatro zonas. "
              f"Va abajo, que es la menos mala.\n"
              f"     Usa una foto con las caras a un lado, o recórtala antes.")
    grad, capa = _velo(zona, i)
    p = [f'<defs>{dfs}{grad}</defs>', cuerpo, capa]

    ancho = 0.40 * W if zona in ("izquierda", "derecha") else W - 2 * MARGEN - 340
    x = MARGEN if zona != "derecha" else W * 0.54

    def fabrica(esc_):
        c = Col(ancho, x)
        if L.txt("antetitulo"):
            c.texto(L.txt("antetitulo").upper(), BOLD, [26 * esc_, 23 * esc_], CIAN, 2, 1.6,
                    tracking=0.09)
            c.aire(30 * esc_)
        c.texto(L.txt("titulo"), XBOLD, [x_ * esc_ for x_ in (86, 76, 66, 58, 50)], BLANCO, 4, 1.22)
        if L.txt("bajada"):
            c.aire(40 * esc_)
            c.texto(L.txt("bajada"), REGULAR, [x_ * esc_ for x_ in (32, 29, 26)], VELO, 3, 1.5)
        return c

    ancla = {"abajo": "abajo", "arriba": "arriba"}.get(zona, "centro")
    arriba = 200 if zona == "arriba" else ARRIBA
    return _envolver(p + montar(fabrica, ancla=ancla, arriba=arriba)
                     + _remate("azul", i, total), i, "foto", total)


def d_foto_texto(L, i, total):
    """Media lámina de foto, media de texto. Sin velo: el texto no va encima de la foto."""
    ruta = L.txt("foto")
    if not ruta:
        return d_texto(L, i, total)
    lado = (L.txt("lado") or "derecha").lower()
    if lado not in ("derecha", "izquierda"):
        print(f"  · lámina {i}: «lado: {lado}» no existe; uso «derecha».")
        lado = "derecha"
    ancho_foto = 0.46 * W
    fx0 = W - ancho_foto if lado == "derecha" else 0
    from PIL import Image
    from encuadre import caras
    iw, ih = Image.open(Path(ruta).expanduser()).size
    cs = caras(ruta)
    _avisa_caras(ruta, f"lámina {i}", cs)
    foco = ((min(c["x"] for c in cs) + max(c["x"] + c["ancho"] for c in cs)) / 2 / iw,
            (min(c["y"] for c in cs) + max(c["y"] + c["alto"] for c in cs)) / 2 / ih) if cs \
        else (0.5, 0.42)
    dfs, cuerpo, _ = cubrir(ruta, fx0, 0, ancho_foto, H - BARRA_H, foco=foco, uid=f"f{i}")
    p = _fondo("blanco", i) + [f'<defs>{dfs}</defs>', cuerpo]
    x = MARGEN if lado == "derecha" else W - ancho_foto + MARGEN * 0.4
    ancho = W - ancho_foto - MARGEN - 100

    def fabrica(esc):
        c = Col(ancho, x)
        if L.txt("numero"):
            c.chapa(L.txt("numero"), 30 * esc, AZUL, BLANCO)
        else:
            c.regla(140 * esc, 8 * esc, AZUL)
        c.aire(40 * esc)
        c.texto(L.txt("titulo"), XBOLD, [v * esc for v in (56, 50, 44, 39)], AZUL, 3, 1.28)
        if L.txt("cuerpo"):
            c.aire(36 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [v * esc for v in (32, 29, 26, 23)], INK, 7, 1.58)
        for k, it in enumerate(L.items):
            c.aire(28 * esc)
            capi = 28 * esc
            tami = REGULAR.tam_para_caja_alta(capi)
            c.p.append(inline(RAIZ / "iconos" / "check.svg", f"ck{i}-{k}-", x, c.y,
                              capi * 1.5, capi * 1.5))
            for j, l in enumerate(repartir(it, REGULAR, tami, ancho - capi * 2.2)):
                c.p.append(REGULAR.paths(l, tami, x + capi * 2.2,
                                         c.y + capi * 1.1 + j * capi * 1.5, INK))
            c.y += capi * 1.5
        return c

    return _envolver(p + montar(fabrica, ancla="centro") + _remate("blanco", i, total),
                     i, "foto-texto", total)


def d_ponente(L, i, total):
    """Quién habla. Es la composición del flyer dentro del deck: la silueta del rayo a la
    derecha con la foto encima, y el nombre a la izquierda."""
    ruta = L.txt("foto")
    dfs, silueta, tram_sil = silueta_rayo(W, H, alto=1.320, derecha=1.031,
                                          arriba=-0.0926, pref=f"s{i}")
    silueta = silueta + "\n" + tram_sil   # aquí la trama va debajo de la foto
    p = [f'<rect width="{W}" height="{H}" fill="{BLANCO}"/>', f'<defs>{dfs}</defs>', silueta]
    if ruta:
        from PIL import Image
        im = Image.open(Path(ruta).expanduser())
        recorte = im.mode in ("RGBA", "LA") and im.split()[-1].getextrema()[0] < 250
        if recorte:
            # Recorte con alfa: va suelto encima de la silueta, como en el flyer.
            # `centro` es el del flyer 16:9 (0.253 = la cara en el 63 % del ancho): esta lámina
            # es su composición dentro del deck. El 0.58 de antes compensaba a mano el eje mal
            # medido de `encuadrar()`, y con el eje bueno (3-ago-2026) sacaba la figura 88 px
            # por el canto derecho del lienzo.
            from encuadre import encuadrar
            fx, fy, fw, fh, fm = encuadrar(ruta, (970, 0, W, H), cabeza=0.34, centro=0.253)
            p.append(f'<image href="{imagen(ruta)}" x="{fx:.0f}" y="{fy:.0f}" '
                     f'width="{fw:.0f}" height="{fh:.0f}"/>')
        else:
            # Foto normal: se recorta CON la silueta, o quedaría un rectángulo sobre la forma.
            from encuadre import caras
            iw, ih = im.size
            cs = caras(ruta)
            _avisa_caras(ruta, f"lámina {i}", cs)
            foco = ((min(c["x"] for c in cs) + max(c["x"] + c["ancho"] for c in cs)) / 2 / iw,
                    (min(c["y"] for c in cs) + max(c["y"] + c["alto"] for c in cs)) / 2 / ih) \
                if cs else (0.5, 0.38)
            d2, cuerpo, _ = cubrir(ruta, 900, 0, W - 900, H, foco=foco, uid=f"pf{i}")
            p.append(f'<defs>{d2}</defs>')
            p.append(f'<g clip-path="url(#s{i}-recorte)">{cuerpo}</g>')

    def fabrica(esc):
        c = Col(0.44 * W, MARGEN)
        if L.txt("antetitulo"):
            c.texto(L.txt("antetitulo").upper(), BOLD, [24 * esc, 21 * esc], SLATE, 2, 1.6,
                    tracking=0.09)
            c.aire(30 * esc)
        c.texto(L.txt("nombre") or L.txt("titulo"), XBOLD,
                [v * esc for v in (74, 66, 58, 50)], AZUL, 3, 1.20)
        if L.txt("puesto"):
            c.aire(30 * esc)
            c.texto(L.txt("puesto"), BOLD, [v * esc for v in (34, 30, 27)], INK, 3, 1.45)
        c.aire(38 * esc)
        c.regla(150 * esc, 8 * esc, AZUL)
        if L.txt("cuerpo"):
            c.aire(40 * esc)
            c.texto(L.txt("cuerpo"), REGULAR, [v * esc for v in (28, 25, 22)], SLATE, 6, 1.6)
        return c

    return _envolver(p + montar(fabrica) + _remate("blanco", i, total), i, "ponente", total)


def d_galeria(L, i, total):
    """Dos a cuatro fotos en rejilla. Para los recaps: lo que pasó, no lo que se dijo."""
    fotos = [f.strip() for f in (L.txt("fotos") or "").split(",") if f.strip()] or \
            [f.strip() for f in L.items if f.strip()]
    fotos = fotos[:4]
    if not fotos:
        return d_texto(L, i, total)
    p = _fondo("blanco", i)
    y0 = 190
    if L.txt("titulo"):
        cap, lineas = ajustar(L.txt("titulo"), XBOLD, (56, 50, 44), W - 2 * MARGEN, 2)
        p.append(f'<rect x="{MARGEN}" y="{y0}" width="140" height="8" fill="{AZUL}" rx="4"/>')
        g, fin = pintar(lineas, XBOLD, cap, MARGEN, y0 + 40 + cap, AZUL, 1.26)
        p.append(g)
        y0 = fin + 46
    else:
        y0 = 200
    pie_alto = 54 if L.txt("pie") else 0
    alto = LOGO_Y - 40 - y0 - pie_alto
    hueco = 22
    cols = 2 if len(fotos) == 4 else len(fotos)
    filas = 2 if len(fotos) == 4 else 1
    cw = (W - 2 * MARGEN - hueco * (cols - 1)) / cols
    ch = (alto - hueco * (filas - 1)) / filas
    from encuadre import caras
    from PIL import Image
    for k, f in enumerate(fotos):
        iw, ih = Image.open(Path(f).expanduser()).size
        cs = caras(f)
        _avisa_caras(f, f"lámina {i}, foto {k + 1}", cs)
        foco = ((min(c["x"] for c in cs) + max(c["x"] + c["ancho"] for c in cs)) / 2 / iw,
                (min(c["y"] for c in cs) + max(c["y"] + c["alto"] for c in cs)) / 2 / ih) \
            if cs else (0.5, 0.42)
        x = MARGEN + (k % cols) * (cw + hueco)
        y = y0 + (k // cols) * (ch + hueco)
        dfs, cuerpo, _ = cubrir(f, x, y, cw, ch, foco=foco, uid=f"g{i}-{k}")
        p.append(f'<defs>{dfs}</defs>')
        p.append(cuerpo)
    if L.txt("pie"):
        cap, lineas = ajustar(L.txt("pie"), REGULAR, (26, 23), W - 2 * MARGEN, 2)
        g, _ = pintar(lineas, REGULAR, cap, MARGEN, y0 + alto + 40, SLATE, 1.5)
        p.append(g)
    return _envolver(p + _remate("blanco", i, total), i, "galeria", total)


DECK = {"portada": d_portada, "seccion": d_seccion, "texto": d_texto,
        "dos-columnas": d_dos_columnas, "dato": d_dato, "cita": d_cita, "cierre": d_cierre,
        "foto": d_foto, "foto-texto": d_foto_texto, "ponente": d_ponente, "galeria": d_galeria}


def render_deck(laminas, out, nombre, png=False):
    out.mkdir(parents=True, exist_ok=True)
    for k, L in enumerate(laminas, 1):
        if L.tipo not in DECK:
            print(f"  ⚠  la lámina {k} es de tipo «{L.tipo}», que la presentación no conoce. "
                  f"Tipos válidos: {', '.join(TIPOS)}. La salto.")
    laminas = [L for L in laminas if L.tipo in DECK]
    total = len(laminas)
    svgs = []
    for i, L in enumerate(laminas, 1):
        svg = out / f"{i:02d}-{L.tipo}.svg"
        svg.write_text(DECK[L.tipo](L, i, total), encoding="utf-8")
        svgs.append(svg)
        if png:
            subprocess.run(["rsvg-convert", str(svg), "-w", str(W),
                            "-o", str(svg.with_suffix(".png"))], check=True)
        print(f"  ✓ {svg.stem}")

    # el PDF a 960 pt de ancho = 13,33 × 7,5 pulgadas, la medida estándar de una lámina 16:9
    trozos = []
    for s in svgs:
        t = s.with_suffix(".pdf.tmp")
        subprocess.run(["rsvg-convert", "-f", "pdf", "-w", "960", str(s), "-o", str(t)], check=True)
        trozos.append(t)
    final = out / f"{nombre}.pdf"
    if trozos:
        subprocess.run(["pdfunite", *[str(t) for t in trozos], str(final)], check=True)
        for t in trozos:
            t.unlink(missing_ok=True)
        print(f"  ✓ {final.name}  ({total} láminas, 13,33 × 7,5 pulgadas)")
    return svgs


# ═══════════════════════════════════════════════════ 2. la plantilla editable (.pptx)
def E(px):
    """Píxeles de nuestro lienzo → pulgadas de PowerPoint. 1920 px = 13,333 in."""
    from pptx.util import Inches
    return Inches(px / 144.0)


def PT(cap):
    """Caja alta en píxeles → cuerpo en puntos."""
    from pptx.util import Pt
    return Pt(round(cap / 1.372, 1))


def _apoyo(nombre, cuerpo, w, h, ancho_px):
    """Rasteriza un trozo de SVG a PNG con transparencia, para meterlo en el .pptx."""
    d = RAIZ / "_derivados" / "pptx"
    d.mkdir(parents=True, exist_ok=True)
    png = d / f"{nombre}.png"
    tmp = d / f"{nombre}.svg"
    tmp.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
                   f'width="{w}" height="{h}">{cuerpo}</svg>', encoding="utf-8")
    subprocess.run(["rsvg-convert", str(tmp), "-w", str(ancho_px), "-o", str(png)], check=True)
    tmp.unlink(missing_ok=True)
    return png


def _assets():
    """Los cuatro adornos de marca, ya rasterizados: se colocan como imagen."""
    a, d = {}, RAIZ / "_derivados" / "pptx"
    d.mkdir(parents=True, exist_ok=True)
    for k, f, anc in (("lockup", "logo/iavanza-lockup.svg", 1400),
                      ("lockup_blanco", "logo/iavanza-lockup-blanco.svg", 1400),
                      ("check", "iconos/check.svg", 200)):
        a[k] = d / f"{k}.png"
        subprocess.run(["rsvg-convert", str(RAIZ / f), "-w", str(anc), "-o", str(a[k])], check=True)
    for k, col, op in (("rayo_blanco", BLANCO, .075), ("rayo_azul", AZUL, .035)):
        a[k] = _apoyo(k, f'<g transform="translate(-380 60) scale(20)" opacity="{op}">'
                         f'<path d="{_rayo_d()}" fill="{col}"/></g>', 900, 1080, 900)
    for k, col, op in (("puntos_blanco", BLANCO, .18), ("puntos_azul", AZUL, .14)):
        a[k] = _apoyo(k, f'<defs><pattern id="p" width="44" height="49" patternUnits="userSpaceOnUse">'
                         f'<circle cx="22" cy="24.5" r="6.6" fill="{col}" fill-opacity="{op}"/>'
                         f'</pattern></defs><rect width="310" height="240" fill="url(#p)"/>',
                      310, 240, 620)
    return a


def hacer_pptx(destino):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN

    A = _assets()
    prs = Presentation()
    prs.slide_width, prs.slide_height = E(W), E(H)
    RGB = lambda h: RGBColor.from_string(h[1:])

    def rect(sl, x, y, w, h, color, rx=False):
        sh = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rx else MSO_SHAPE.RECTANGLE,
                                 E(x), E(y), E(w), E(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGB(color)
        sh.line.fill.background()
        sh.shadow.inherit = False
        return sh

    def caja(sl, x, y, w, txt, cap, color, peso="xbold", align=PP_ALIGN.LEFT, inter=1.14):
        tb = sl.shapes.add_textbox(E(x), E(y), E(w), E(cap * 2.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for k, linea in enumerate(str(txt).split("\n")):
            par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            par.alignment = align
            par.line_spacing = inter
            r = par.add_run()
            r.text = linea
            r.font.size = PT(cap)
            r.font.bold = peso in ("xbold", "bold")
            r.font.name = "Archivo"
            r.font.color.rgb = RGB(color)
        return tb

    def base(tema, con_logo=True):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        claro = tema == "azul"
        rect(sl, 0, 0, W, H, AZUL if claro else BLANCO)
        sl.shapes.add_picture(str(A["rayo_blanco" if claro else "rayo_azul"]),
                              E(W - 900), E(0), height=E(H))
        sl.shapes.add_picture(str(A["puntos_blanco" if claro else "puntos_azul"]),
                              E(W - 310), E(0), width=E(310))
        rect(sl, 0, H - BARRA_H, W * 0.49, BARRA_H, BLANCO if claro else AZUL)
        # sobre azul el segundo tramo va en CIAN, igual que en el deck: el ink sobre azul da
        # 2,60:1 y la mitad oscura de la barra desaparecía. El .pptx tenía ink en los dos temas.
        rect(sl, W * 0.49, H - BARRA_H, W * 0.51, BARRA_H, CIAN if claro else INK)
        if con_logo:
            sl.shapes.add_picture(str(A["lockup_blanco" if claro else "lockup"]),
                                  E(MARGEN), E(LOGO_Y), width=E(LOGO_W))
        return sl

    # ── 1. portada ───────────────────────────────────────────────────────────
    sl = base("azul")
    caja(sl, MARGEN, 300, W - 2 * MARGEN - 380, "ANTETÍTULO DE LA CHARLA", 26, VELO, "bold")
    caja(sl, MARGEN, 370, W - 2 * MARGEN - 380,
         "El título de la\npresentación va aquí", 96, BLANCO, inter=1.16)
    rect(sl, MARGEN, 640, 170, 9, CIAN, rx=True)
    caja(sl, MARGEN, 700, W - 2 * MARGEN - 380, "Una bajada corta que diga de qué va", 34, VELO, "regular")
    caja(sl, MARGEN, 790, 900, "Nombre Apellido · 6 de agosto de 2026", 24, CIAN, "bold")

    # ── 2. separador de sección ──────────────────────────────────────────────
    sl = base("azul")
    rect(sl, MARGEN, 330, 92, 92, BLANCO, rx=True)
    caja(sl, MARGEN + 26, 358, 200, "01", 40, AZUL)
    caja(sl, MARGEN, 470, W - 2 * MARGEN, "EL NOMBRE DE LA SECCIÓN", 88, BLANCO, inter=1.18)
    caja(sl, MARGEN, 640, W - 2 * MARGEN - 400, "Y en una línea, por qué toca hablar de esto", 32, VELO, "regular")

    # ── 3. contenido con lista ───────────────────────────────────────────────
    sl = base("blanco")
    rect(sl, MARGEN, 200, 140, 8, AZUL, rx=True)
    caja(sl, MARGEN, 252, W - 2 * MARGEN - 300, "El título de la lámina", 60, AZUL)
    caja(sl, MARGEN, 366, W - 2 * MARGEN - 300,
         "Un párrafo de contexto, si hace falta. Máximo tres líneas: lo demás se dice hablando.",
         34, INK, "regular", inter=1.5)
    for k, txt in enumerate(("El primer punto de la lista",
                             "El segundo punto, igual de corto",
                             "Y el tercero")):
        y = 530 + k * 92
        sl.shapes.add_picture(str(A["check"]), E(MARGEN), E(y), width=E(48))
        caja(sl, MARGEN + 84, y + 4, W - 2 * MARGEN - 300, txt, 32, INK, "regular")

    # ── 4. dos columnas ──────────────────────────────────────────────────────
    sl = base("blanco")
    ancho_col = (W - 2 * MARGEN - 110) / 2
    rect(sl, MARGEN, 200, 140, 8, AZUL, rx=True)
    caja(sl, MARGEN, 252, W - 2 * MARGEN, "Antes y después", 60, AZUL)
    for k, (rot, cuerpo) in enumerate((("COMO ESTÁ HOY", "Lo que pasa ahora, contado sin adornos."),
                                       ("COMO DEBERÍA ESTAR", "Lo que queremos que pase, y para cuándo."))):
        x = MARGEN + k * (ancho_col + 110)
        caja(sl, x, 400, ancho_col, rot, 28, SLATE, "bold")
        rect(sl, x, 452, 64, 6, AZUL, rx=True)
        caja(sl, x, 500, ancho_col, cuerpo, 32, INK, "regular", inter=1.5)

    # ── 5. la cifra ──────────────────────────────────────────────────────────
    sl = base("azul")
    caja(sl, MARGEN, 240, W - 2 * MARGEN, "82%", 250, BLANCO, align=PP_ALIGN.CENTER)
    rect(sl, W / 2 - 85, 560, 170, 9, CIAN, rx=True)
    caja(sl, MARGEN + 200, 620, W - 2 * MARGEN - 400,
         "La frase que explica la cifra, en una línea", 48, BLANCO, "bold", PP_ALIGN.CENTER)
    caja(sl, MARGEN + 200, 730, W - 2 * MARGEN - 400,
         "Y de dónde sale el dato.", 30, VELO, "regular", PP_ALIGN.CENTER)

    # ── 6. la cita ───────────────────────────────────────────────────────────
    sl = base("blanco")
    caja(sl, MARGEN, 240, 200, "“", 200, AZUL)
    caja(sl, MARGEN, 400, W - 2 * MARGEN - 300,
         "La frase que quieres que se lleven a casa.", 66, INK, inter=1.3)
    rect(sl, MARGEN, 660, 60, 6, AZUL, rx=True)
    caja(sl, MARGEN + 90, 640, 900, "Nombre Apellido, Cargo", 28, AZUL, "bold")

    # ── 7. cierre ────────────────────────────────────────────────────────────
    sl = base("azul")
    caja(sl, MARGEN, 340, W - 2 * MARGEN, "¡GRACIAS!", 96, BLANCO, align=PP_ALIGN.CENTER)
    caja(sl, MARGEN, 500, W - 2 * MARGEN, "Sigue la conversación en la comunidad", 34, VELO,
         "regular", PP_ALIGN.CENTER)
    caja(sl, MARGEN, 590, W - 2 * MARGEN, "nas.com/iavanza-do", 44, CIAN, align=PP_ALIGN.CENTER)

    # ── 8. foto a sangre ─────────────────────────────────────────────────────
    # En el .pptx la foto la pone quien edita, así que aquí va el hueco y el velo ya montado.
    # ⚠️ El velo de PowerPoint es un relleno plano; en el deck renderizado es un degradado con
    # meseta. Se parecen, no son idénticos: si tiene que verse exacto, usa el deck.
    sl = base("azul", con_logo=False)
    hueco = rect(sl, 0, 0, W, H - BARRA_H, GRIS)
    caja(sl, MARGEN, 420, 700, "AQUÍ VA LA FOTO\n(clic derecho → Cambiar imagen)", 34, SLATE, "bold")
    velo = rect(sl, W * 0.50, 0, W * 0.50, H - BARRA_H, AZUL)
    velo.fill.transparency = 0.12
    sl.shapes.add_picture(str(A["lockup_blanco"]), E(MARGEN), E(LOGO_Y), width=E(LOGO_W))
    caja(sl, W * 0.54, 380, 0.40 * W, "EL ANTETÍTULO", 26, CIAN, "bold")
    caja(sl, W * 0.54, 440, 0.40 * W, "El titular va\nsobre el velo", 86, BLANCO, inter=1.2)
    caja(sl, W * 0.54, 700, 0.40 * W, "Y la bajada debajo, si hace falta.", 32, VELO, "regular")
    caja(sl, MARGEN, 130, 900, "LAS CARAS NO SE TAPAN CON TEXTO: pon la foto con la gente al "
                               "lado contrario del titular.", 22, CIAN, "bold")

    # ── 9. media foto, medio texto ───────────────────────────────────────────
    sl = base("blanco", con_logo=True)
    rect(sl, W * 0.54, 0, W * 0.46, H - BARRA_H, GRIS)
    caja(sl, W * 0.58, 480, 600, "AQUÍ VA LA FOTO", 34, SLATE, "bold")
    rect(sl, MARGEN, 300, 140, 8, AZUL, rx=True)
    caja(sl, MARGEN, 352, W * 0.54 - MARGEN - 100, "El título de la lámina", 56, AZUL)
    caja(sl, MARGEN, 470, W * 0.54 - MARGEN - 100,
         "El texto va a la izquierda y la foto a la derecha. Sin velo: aquí el texto no está "
         "encima de la foto.", 32, INK, "regular", inter=1.5)

    # ── 10. instrucciones (bórrala antes de presentar) ───────────────────────
    sl = base("blanco", con_logo=False)
    rect(sl, MARGEN, 170, 140, 8, AZUL, rx=True)
    caja(sl, MARGEN, 222, W - 2 * MARGEN, "Cómo se usa esta plantilla", 60, AZUL)
    pasos = ("1.  Duplica la lámina que se parezca a lo que necesitas y cambia el texto.",
             "2.  No muevas el logo ni la barra de abajo: son el remate de la marca.",
             "3.  Los colores están en la paleta del archivo. El azul es el protagonista;",
             "     el cian sólo para reglas y remates.",
             "4.  Si el texto se ve en otra tipografía, instala Archivo (fuentes/LEEME.md).",
             "5.  Borra esta lámina antes de presentar.")
    for k, t in enumerate(pasos):
        caja(sl, MARGEN, 380 + k * 62, W - 2 * MARGEN, t, 30, INK, "regular")
    caja(sl, MARGEN, 790, W - 2 * MARGEN - 200,
         "Si la presentación tiene que verse exacta en cualquier ordenador, no uses este "
         "archivo: escribe el contenido en un guion y saca el PDF con "
         "«python3 presentacion.py deck».", 26, SLATE, "regular", inter=1.45)

    destino.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(destino))
    return destino


# ═══════════════════════════════════════════════════════════════════════ guion
EJEMPLO = """\
# Guion de ejemplo de una presentación de IAvanza.
# Sin foto: portada · seccion · texto · dos-columnas · dato · cita · cierre
# Con foto: foto · foto-texto · ponente · galeria   (ver guion.py; la ruta va en «foto:»)

:: portada
antetitulo: WEBINAR IAVANZA
titulo: Finanzas para emprender
bajada: Cómo leer tus números antes de pedir prestado
autor: Nombre Apellido
fecha: 6 de agosto de 2026

:: seccion
numero: 01
titulo: De dónde partimos
cuerpo: Tres datos para entender por qué esto importa.

:: dato
numero: 82%
titulo: de los negocios que cierran no lo hacen por falta de ventas
cuerpo: Lo hacen por flujo de caja.

:: texto
titulo: Lo que sí puedes controlar
cuerpo: No controlas cuándo te pagan, pero sí cuándo te comprometes a pagar.
- Pon fecha de cobro a cada factura
- Separa la caja del negocio de la tuya
- Mira el saldo una vez por semana, no una vez al mes

:: dos-columnas
titulo: Antes y después
rotulo_izq: SIN CONTROL DE CAJA
izquierda: Vendes, cobras cuando se puede y descubres el problema el día de la nómina.
rotulo_der: CON CONTROL DE CAJA
derecha: Sabes con dos semanas de antelación si te va a faltar, y te da tiempo a moverte.

:: cita
cita: El crédito no es dinero gratis: es dinero con fecha.
autor: Nombre Apellido, Cargo

:: cierre
titulo: ¡GRACIAS!
cuerpo: Sigue la conversación en la comunidad
cta: nas.com/iavanza-do
"""


def main():
    ap = argparse.ArgumentParser(description="Presentación 16:9 de IAvanza",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("que", nargs="?", default="deck", choices=["pptx", "deck"],
                    help="pptx = plantilla editable · deck = SVG + PDF exacto desde un guion")
    ap.add_argument("--guion", help="Archivo de texto con el contenido")
    ap.add_argument("--nombre", default="", help="Nombre del PDF y de la carpeta")
    ap.add_argument("--salida", default="")
    ap.add_argument("--png", action="store_true", help="Saca además un PNG por lámina")
    ap.add_argument("--plantilla-guion", action="store_true", dest="plantilla_guion",
                    help="Escribe por pantalla un guion de ejemplo")
    ap.add_argument("--plantilla", action="store_true",
                    help="Renderiza el guion de ejemplo en plantillas/presentacion/")
    a = ap.parse_args()
    exige("rsvg-convert")            # antes de escribir nada, no a mitad del lote

    if a.plantilla_guion:
        print(EJEMPLO)
        return

    if a.que == "pptx":
        d = hacer_pptx(Path(a.salida) if a.salida else RAIZ / "plantillas" / "presentacion-iavanza.pptx")
        print(f"  ✓ {d.relative_to(RAIZ)}  ({d.stat().st_size//1024} KB, 8 láminas)")
        print("\nÁbrela con doble clic. Duplica la lámina que necesites y cambia el texto.\n"
              "⚠  Para que se vea con la tipografía de la marca, instala Archivo: fuentes/LEEME.md\n")
        return

    if a.plantilla:
        (RAIZ / "plantillas").mkdir(exist_ok=True)
        (RAIZ / "plantillas" / "presentacion-guion-ejemplo.txt").write_text(EJEMPLO, encoding="utf-8")
        svgs = render_deck(guion.parsear(EJEMPLO), RAIZ / "plantillas" / "presentacion",
                           "presentacion-ejemplo", png=True)
        auditoria.desde_generador(svgs, "presentación de ejemplo de IAvanza")
        print("  ✓ plantillas/presentacion-guion-ejemplo.txt  ← cópialo y cambia los textos")
        return

    if not a.guion:
        ap.error("hace falta --guion mi-charla.txt  (o --plantilla-guion para ver el ejemplo)")

    laminas = guion.leer(a.guion)
    nombre = a.nombre or Path(a.guion).stem
    out = Path(a.salida) if a.salida else RAIZ / "_salida" / f"deck-{nombre}"
    if not out.is_absolute():
        out = RAIZ / out
    print(f"\n▸ presentación «{nombre}» — {len(laminas)} láminas")
    svgs = render_deck(laminas, out, nombre, png=a.png)
    auditoria.desde_generador(svgs, f"presentación 16:9 de IAvanza: {len(svgs)} láminas")
    print(f"\nEn {out.relative_to(RAIZ) if out.is_relative_to(RAIZ) else out}\n"
          f"  · El PDF es lo que se manda y lo que se proyecta: se ve igual en cualquier máquina.\n"
          f"  · Si necesitas editarlo, usa la plantilla: python3 presentacion.py pptx\n")


if __name__ == "__main__":
    main()
