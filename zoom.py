#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
zoom.py — kit para los webinars: fondos virtuales, láminas de pantalla y el rótulo del
ponente para OBS.

Todo sale en PNG 1920×1080, que es lo que aceptan Zoom, Meet y Teams (el SVG no les sirve).

    python3 zoom.py fondos
        → zoom/fondo-claro.png · fondo-azul.png · fondo-<comunidad>.png (uno por comunidad
          declarada en tokens.json). El centro queda LIMPIO a propósito: ahí va la persona.

    python3 zoom.py laminas --titulo "Última milla inteligente" \\
        --fecha "6 de agosto" --hora "7:00 P. M." --qr "https://chat.whatsapp.com/..."
        → _salida/zoom/comenzamos.png · preguntas.png · gracias.png

    python3 zoom.py overlay --expositor "BILLY ROMERO" --puesto "CEO Cenntro Electric"
        → _salida/zoom/overlay-expositor.png  (PNG con transparencia, para OBS)

CÓMO SE PONE EL FONDO EN ZOOM
  1. Abre Zoom → rueda de ajustes (arriba a la derecha).
  2. «Fondo y efectos» → «Fondos virtuales».
  3. Pulsa el «+» → «Agregar imagen» → elige el PNG de la carpeta `zoom/`.
  4. Marca «Tengo una pantalla verde» sólo si de verdad tienes una detrás.
"""

import argparse, subprocess, sys
from pathlib import Path
import auditoria
from entorno import exige
from piezas import (Pildora, Banner, envolver, inline, repartir, alto_para_isotipo,
                    tam_para_ancho, XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

W, H     = 1920, 1080
MARGEN   = 96
BARRA_H  = 44
LOGO_W   = 380           # el ancho del lockup de la marca madre; los de comunidad salen del ISOTIPO
ISOTIPO  = 70            # alto del isotipo, IGUAL en las 13 piezas. Es lo que da hoy el lockup
                         # madre a 380 px de ancho, así que la pieza base no cambia.
TRAMA    = (42, 47)      # el paso de la rejilla de puntos, el mismo de todo el sistema


def _alinear(borde, paso):
    """Sube el borde de la trama hasta la línea de rejilla anterior.

    La rejilla del `<pattern>` arranca en el (0,0) del lienzo, no en la esquina del rectángulo
    que la usa. El borde de arriba caía a 27 de un paso de 47, justo dentro del círculo (17,1 a
    29,9), y dejaba una fila de medias lunas visible en las 16 piezas del kit. Lo caza la regla
    «trama» de auditoria.py.
    """
    return borde - (borde % paso)
COMU     = {k: v for k, v in TOK["color"]["comunidades"].items() if not k.startswith("_")}


def _rayo_d():
    import re
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    d = re.search(r'<path d="([^"]+)"', iso).group(1)
    return "M" + d.split("M")[1].strip()


FUENTES = {}     # {ruta del PNG: su SVG} — para que la auditoría pueda aplicar reglas duras


def _png(svg_txt, destino, alpha=False):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".svg")
    tmp.write_text(svg_txt, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(tmp), "-w", str(W), "-o", str(destino)], check=True)
    if not alpha:                    # Zoom se lleva mejor con PNG sin canal alfa
        from PIL import Image
        im = Image.open(destino)
        if im.mode in ("RGBA", "LA"):
            fondo = Image.new("RGB", im.size, "#FFFFFF")
            fondo.paste(im, mask=im.split()[-1])
            fondo.save(destino)
    tmp.unlink(missing_ok=True)
    # El SVG se borra de la carpeta de entrega —Zoom sólo acepta PNG y no hay que ensuciarle
    # la lista— pero la auditoría lo necesita para las reglas duras: sin esto, el kit entero no
    # pasaba ni una. Se le pasa en memoria, y además se archiva para que `auditoria.py --todo`
    # pueda revisarlo después sin volver a generar nada.
    FUENTES[destino] = svg_txt
    archivo = auditoria.FUENTES_PNG / f"{destino.stem}.svg"
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(svg_txt, encoding="utf-8")
    return destino


# ────────────────────────────────────────────────────────── fondos virtuales
def fondo(tema="claro", comunidad=None):
    """El centro se deja limpio: ahí va la cara. Todo lo de marca vive en los bordes."""
    if comunidad:
        acento = COMU[comunidad]["hex"]
        bg, tinta, lock, op_dots, op_rayo = PRIM["blanco"], PRIM["ink"], \
            RAIZ / "logo" / "comunidades" / f"lockup-{comunidad}.svg", .17, .05
    elif tema == "azul":
        acento = PRIM["blanco"]
        bg, tinta, lock, op_dots, op_rayo = ROLE["primario"], PRIM["blanco"], \
            RAIZ / "logo" / "iavanza-lockup-blanco.svg", .20, .09
    else:
        acento = ROLE["primario"]
        bg, tinta, lock, op_dots, op_rayo = PRIM["blanco"], PRIM["ink"], \
            RAIZ / "logo" / "iavanza-lockup.svg", .16, .05

    nombre = comunidad or tema
    p = [f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    p.append('<defs>'
             f'<pattern id="d-{nombre}" width="42" height="47" patternUnits="userSpaceOnUse">'
             f'<circle cx="21" cy="23.5" r="6.4" fill="{acento}" fill-opacity="{op_dots}"/></pattern></defs>')
    # el rayo, grande y muy tenue, pegado al borde derecho
    p.append(f'<g transform="translate(1430 -170) scale(26)" opacity="{op_rayo}">'
             f'<path d="{_rayo_d()}" fill="{acento}"/></g>')
    p.append(f'<rect x="{W-330}" y="0" width="330" height="250" fill="url(#d-{nombre})"/>')
    # la trama de abajo va a ras de la barra; el borde de arriba, alineado a la rejilla
    arriba = _alinear(H - BARRA_H - 210, TRAMA[1])
    p.append(f'<rect x="0" y="{arriba}" width="250" height="{H-BARRA_H-arriba}" '
             f'fill="url(#d-{nombre})"/>')
    # barra inferior, el mismo remate de todas las piezas
    corte = W * 0.49
    sobre_azul = tema == "azul" and not comunidad
    izq = PRIM["blanco"] if sobre_azul else (acento if comunidad else ROLE["primario"])
    # sobre azul el ink no se ve (2,60:1, el par que prohíbe DESIGN.md §1.2): va cian
    der = PRIM["cian"] if sobre_azul else PRIM["ink"]
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{corte:.0f}" height="{BARRA_H}" fill="{izq}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-BARRA_H}" width="{W-corte:.0f}" height="{BARRA_H}" fill="{der}"/>')
    # ⚠️ el lockup se escala por el ISOTIPO, no por el ancho. Los nombres de comunidad miden
    #    cosas muy distintas (JCI son tres letras, DESARROLLA diez): a un ancho fijo de 380 px
    #    el isotipo salía entre 40 px y 109 px, 2,7× de diferencia en el elemento que nunca
    #    debe cambiar. Ahora todos los fondos lo llevan idéntico y lo que varía es el ancho.
    p.append(inline(lock, f"z{nombre}-", MARGEN, 72, alto=alto_para_isotipo(lock, ISOTIPO)))
    cab = (f'<!-- GENERADO por zoom.py — fondo virtual «{nombre}» 1920x1080.\n'
           f'     El centro va limpio a propósito: ahí se pone la persona.\n'
           f'     Zoom: ajustes → Fondo y efectos → Fondos virtuales → «+» → Agregar imagen. -->\n')
    return envolver("\n".join(p), W, H, f"IAvanza — fondo de Zoom ({nombre})", cab)


# ──────────────────────────────────────────────────────── láminas de pantalla
def lamina(clase, a):
    AZUL, BLANCO, VELO = ROLE["primario"], PRIM["blanco"], PRIM["gris-velo"]
    p = [f'<rect width="{W}" height="{H}" fill="{AZUL}"/>']
    p.append('<defs>'
             f'<pattern id="dl" width="42" height="47" patternUnits="userSpaceOnUse">'
             f'<circle cx="21" cy="23.5" r="6.4" fill="{BLANCO}" fill-opacity=".20"/></pattern></defs>')
    p.append(f'<g transform="translate(1430 -170) scale(26)" opacity=".09">'
             f'<path d="{_rayo_d()}" fill="{BLANCO}"/></g>')
    p.append(f'<rect x="{W-330}" y="0" width="330" height="250" fill="url(#dl)"/>')
    arriba = _alinear(H - 260, TRAMA[1])
    p.append(f'<rect x="0" y="{arriba}" width="250" height="{H-arriba}" fill="url(#dl)"/>')
    p.append(inline(RAIZ / "logo" / "iavanza-lockup-blanco.svg", f"l{clase}-", MARGEN, 72, LOGO_W))

    cx, ancho = W / 2, W - 2 * MARGEN - 200

    def centrado(txt, fnt, cap, y, color, tracking=0.0):
        tam = fnt.tam_para_caja_alta(cap)
        return fnt.paths(txt, tam, cx - fnt.ancho(txt, tam, tracking) / 2, y, color, tracking=tracking)

    TEXTOS = {
        "comenzamos": ("COMENZAMOS EN BREVE", "Ya puedes silenciar tu micrófono"),
        "preguntas":  ("¿TIENES UNA PREGUNTA?", "Escríbela en el chat y la leemos en voz alta"),
        "gracias":    ("¡GRACIAS POR ACOMPAÑARNOS!", "Sigue la conversación en la comunidad"),
    }
    titular, apoyo = TEXTOS[clase]

    # Titular: se calcula el tamaño que CABE, no se prueba una escalera. La escalera
    # (86, 78, 70, 62) se agotaba y usaba el último valor sin comprobarlo: «¡GRACIAS POR
    # ACOMPAÑARNOS!» se pasaba 32 px del ancho que la propia lámina le reserva.
    # tam_para_caja_alta es lineal, así que la caja alta que cabe sale de una regla de tres.
    cap = min(86.0, 86.0 * tam_para_ancho(XBOLD, titular, ancho) / XBOLD.tam_para_caja_alta(86))
    p.append(centrado(titular, XBOLD, cap, 430, BLANCO))
    p.append(f'<rect x="{cx-70:.0f}" y="470" width="140" height="7" fill="{BLANCO}" opacity=".55" rx="3.5"/>')
    p.append(centrado(apoyo, REGULAR, 30, 540, VELO))

    if clase == "comenzamos":
        if a.titulo:
            tam = BOLD.tam_para_caja_alta(38)
            lineas = repartir(a.titulo, BOLD, tam, ancho)
            y = 692
            for l in lineas[:2]:
                p.append(BOLD.paths(l, tam, cx - BOLD.ancho(l, tam) / 2, y, BLANCO)); y += 54
        datos = []
        if a.fecha: datos.append(("fecha", [a.fecha.upper()]))
        if a.hora:  datos.append(("hora", [a.hora.upper()]))
        objetos = [Pildora(ic, ln) for ic, ln in datos]
        if objetos:
            alto, gap = 52, 70
            total = sum(o.medir(alto)[0] for o in objetos) + gap * (len(objetos) - 1)
            x = cx - total / 2
            for o in objetos:
                g, w = o.svg(x, 810, alto, BLANCO, BLANCO)
                p.append(g); x += w + gap

    if clase == "gracias" and a.qr:
        from certificado import _qr
        lado = 190
        qx = cx - lado / 2
        p.append(f'<rect x="{qx-18:.0f}" y="{642}" width="{lado+36}" height="{lado+36}" fill="{BLANCO}" rx="18"/>')
        p.append(f'<g transform="translate({qx:.0f} 660)">{_qr(a.qr, lado)}</g>')
        tamq = BOLD.tam_para_caja_alta(24)
        p.append(centrado("Escanea y únete al grupo", BOLD, 24, 900, BLANCO))
    elif clase == "gracias":
        p.append(centrado("nas.com/iavanza-do", XBOLD, 44, 720, BLANCO))

    if clase == "preguntas":
        p.append(inline(RAIZ / "iconos" / "chat-blanco.svg", "icp-", cx - 66, 636, 132, 132))

    corte = W * 0.49
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{corte:.0f}" height="{BARRA_H}" fill="{BLANCO}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-BARRA_H}" width="{W-corte:.0f}" height="{BARRA_H}" fill="{PRIM["cian"]}"/>')
    cab = f'<!-- GENERADO por zoom.py — lámina «{clase}» 1920x1080, para compartir pantalla. -->\n'
    return envolver("\n".join(p), W, H, f"IAvanza — {clase}", cab)


# ─────────────────────────────────────────── rótulo del ponente para OBS/Zoom
def overlay(a):
    """PNG 1920×1080 con transparencia: sólo el banner, abajo a la izquierda.
    Se pone como capa encima del vídeo en OBS, Ecamm o StreamYard."""
    b = Banner(a.expositor or "NOMBRE APELLIDO", a.puesto or "", a.rol, a.variante)
    ancho = 620
    alto = ancho * b.H / b.W
    p = [f'<svg x="{MARGEN}" y="{H - BARRA_H - 40 - alto:.0f}" width="{ancho}" height="{alto:.1f}" '
         f'viewBox="0 0 {b.W} {b.H}" overflow="visible">{b.cuerpo()}</svg>']
    cab = ('<!-- GENERADO por zoom.py — rótulo del ponente, PNG con TRANSPARENCIA.\n'
           '     Se pone como capa encima del vídeo en OBS / Ecamm / StreamYard. -->\n')
    return envolver("\n".join(p), W, H, f"IAvanza — rótulo {a.expositor}", cab)


def main():
    ap = argparse.ArgumentParser(description="Kit de webinar de IAvanza",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("que", choices=["fondos", "laminas", "overlay", "todo"])
    ap.add_argument("--titulo", default="", help="Título del evento (para la lámina «comenzamos»)")
    ap.add_argument("--fecha", default="")
    ap.add_argument("--hora", default="")
    ap.add_argument("--qr", default="", help="URL del grupo, para el QR de la lámina «gracias»")
    ap.add_argument("--expositor", default="")
    ap.add_argument("--puesto", default="")
    ap.add_argument("--rol", default="EXPOSITOR")
    ap.add_argument("--variante", default="claro", choices=["claro", "azul"])
    a = ap.parse_args()
    exige("rsvg-convert")            # antes de escribir nada, no a mitad del lote
    hechas = []

    if a.que in ("fondos", "todo"):
        out = RAIZ / "zoom"
        for tema in ("claro", "azul"):
            hechas.append(_png(fondo(tema), out / f"fondo-{tema}.png"))
            print(f"  ✓ zoom/fondo-{tema}.png")
        # ⚠️ una comunidad recién dada de alta en tokens.json puede no tener todavía su
        #    lockup en logo/comunidades/. Si se deja reventar, el bucle se corta a la mitad
        #    y las comunidades que venían DESPUÉS se quedan con el fondo viejo sin avisar
        #    (pasó el 7-ago-2026 al entrar IA Human). Se salta la que falte y se dice cuál.
        n = 0
        for k in COMU:
            lock = RAIZ / "logo" / "comunidades" / f"lockup-{k}.svg"
            if not lock.exists():
                print(f"  ⚠  me salto «{k}»: no existe {lock.relative_to(RAIZ)}. Genera sus "
                      f"lockups con 03 Comunidades/_generador/lockup.py y vuelve a correr esto.")
                continue
            hechas.append(_png(fondo("claro", k), out / f"fondo-{k}.png"))
            n += 1
        print(f"  ✓ zoom/fondo-<comunidad>.png  ({n} de {len(COMU)} comunidades)")

    if a.que in ("laminas", "todo"):
        out = RAIZ / ("_salida/zoom" if (a.titulo or a.qr) else "zoom")
        for clase in ("comenzamos", "preguntas", "gracias"):
            d = _png(lamina(clase, a), out / f"lamina-{clase}.png")
            hechas.append(d)
            print(f"  ✓ {d.relative_to(RAIZ)}")

    if a.que in ("overlay", "todo"):
        out = RAIZ / ("_salida/zoom" if a.expositor else "zoom")
        nom = (a.expositor or "plantilla").lower().replace(" ", "-")
        d = _png(overlay(a), out / f"overlay-{nom}.png", alpha=True)
        hechas.append(d)
        print(f"  ✓ {d.relative_to(RAIZ)}  (con transparencia)")

    if hechas:
        auditoria.desde_generador(hechas, "kit de webinar de IAvanza (fondo virtual o lámina "
                                          "de pantalla, 1920x1080)", fuentes=FUENTES)
    print("\nEn Zoom: ajustes → «Fondo y efectos» → «Fondos virtuales» → «+» → Agregar imagen.")


if __name__ == "__main__":
    main()
