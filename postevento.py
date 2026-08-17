#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
postevento.py — la pieza de después: gracias y los números del evento.

Se publica al día siguiente y hace tres cosas: dar las gracias, enseñar el tamaño de lo
que pasó, y decir qué viene. Sale en los tres lienzos de una vez, porque un recap se
publica en varios sitios y no tiene sentido maquetarlo tres veces:

    retrato   1080 × 1350   feed de Instagram, Facebook y LinkedIn
    historia  1080 × 1920   historia, y de fondo para un reel
    og        1200 ×  630   vista previa de enlace y post horizontal de LinkedIn

EJEMPLO:

    python3 postevento.py \\
      --evento "Última milla inteligente: emprender con movilidad eléctrica" \\
      --fecha "6 de agosto de 2026" \\
      --dato "412|se registraron" \\
      --dato "287|llegaron" \\
      --dato "34|proyectos en marcha" \\
      --dato "6|acuerdos entre asistentes" \\
      --frase "El crédito no es dinero gratis: es dinero con fecha." \\
      --autor "Billy Romero, CEO Cenntro Electric" \\
      --proximo "Jueves 13: finanzas para emprender" \\
      --foto fotos/webinar-cenntro.jpg --comarca

Los datos van « cifra | rótulo », hasta cuatro. Si pones uno solo, sale enorme.

⚠️ QUÉ CIFRAS PONER (y cuáles no)
Enlata publicó que «medir asistentes es la métrica más fácil y la más inútil», así que un
recap cuyo número grande sea la asistencia se contradice con su propio discurso. Lo
coherente: **registrados Y llegaron** —el doble dato que Enlata le pide por escrito a sus
aliados— y después RESULTADOS (proyectos en marcha, conexiones, acuerdos). Y si un dato no
está medido, se deja fuera: no se rellena. Tampoco entra nada de dinero ni de capital.

⚠️ LA FOTO VA EN FRANJA, NO DE FONDO. Es una regla de Piero, no una preferencia: el texto
nunca tapa un rostro. Así que la foto ocupa su propia banda, se difumina hacia el azul por
el borde, y TODO el texto vive sobre azul macizo. Un fondo a sangre con las cifras encima
taparía caras siempre, por muy bajo que se pusiera el velo.
"""

import argparse, base64, re, subprocess, sys
from pathlib import Path
import auditoria
from entorno import exige
from piezas import (Col, ajustar, envolver, inline, pintar, repartir, tam_para_ancho,
                    zona_segura, XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

AZUL   = ROLE["primario"]
INK    = PRIM["ink"]
BLANCO = PRIM["blanco"]
CIAN   = PRIM["cian"]
VELO   = PRIM["gris-velo"]

# esc = tamaño de letra respecto al retrato, que es el lienzo de referencia.
# La zona segura de historia sale de `tokens.zona_segura`, su única declaración: ya no se
# escribe a mano aquí (el conflicto 269/300 vs 269/400 vs 260/320 se cerró el 2-ago-2026).
_SEG_H = zona_segura(1080, 1920)
FORMATOS = {
    "retrato":  dict(w=1080, h=1350, margen=72, logo=220, barra=28, esc=1.00,
                     logo_pos="abajo-izquierda", franja=0.42),
    "historia": dict(w=1080, h=1920, margen=72, logo=238, barra=32, esc=1.04,
                     logo_pos="arriba-centro", seguro_arriba=_SEG_H[0],
                     seguro_abajo=_SEG_H[1], franja=0.30),
    "og":       dict(w=1200, h=630,  margen=80, logo=196, barra=22, esc=0.66,
                     logo_pos="abajo-izquierda", franja=0.42),
}


def _rayo_d():
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    d = re.search(r'<path d="([^"]+)"', iso).group(1)
    return "M" + d.split("M")[1].strip()


def _vb(ruta):
    return [float(t) for t in re.search(r'viewBox="([\d.\s-]+)"',
                                        Path(ruta).read_text(encoding="utf-8")).group(1).split()]


def _imagen(ruta):
    ruta = Path(ruta).expanduser()
    tipo = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg", "webp": "webp"}.get(ruta.suffix.lstrip(".").lower())
    if not tipo:
        sys.exit(f"No sé leer «{ruta.suffix}». Usa JPG o PNG.")
    if not ruta.exists():
        sys.exit(f"No encuentro la foto: {ruta}")
    datos = ruta.read_bytes()
    if len(datos) > 6_500_000:
        sys.exit(f"La foto pesa {len(datos)//1024//1024} MB. rsvg corta los atributos a 10 MB y el "
                 f"SVG se rompe con un error que no dice nada. Bájala a 1600 px de ancho.")
    return f"data:image/{tipo};base64," + base64.b64encode(datos).decode()


# ───────────────────────────────────────────────────── la rejilla de cifras
def rejilla(datos, x, y, ancho, esc, cols=2, cap_max=112):
    """Las cifras del evento. Devuelve (partes, alto).

    Todas salen al MISMO cuerpo — el mayor que deje caber la cifra más ancha en su celda.
    Si cada una tuviera el suyo, la rejilla parecería descuadrada."""
    if not datos:
        return [], 0.0
    cols = min(cols, len(datos))
    gap_x, gap_y = 44 * esc, 54 * esc
    celda = (ancho - gap_x * (cols - 1)) / cols

    cap_rot = 21 * esc
    tam_rot = BOLD.tam_para_caja_alta(cap_rot)
    tr_rot = 0.08 * tam_rot

    tam = min([cap_max * esc / 0.686] + [tam_para_ancho(XBOLD, c, celda) for c, _ in datos])
    cap = tam * XBOLD.capH / XBOLD.upem

    rots = [repartir(r.upper(), BOLD, tam_rot, celda) if r else [] for _, r in datos]
    lineas_max = max(len(r) for r in rots) or 1
    alto_fila = 6 * esc + 28 * esc + cap + 28 * esc + lineas_max * cap_rot * 1.5

    partes = []
    for i, ((cifra, _), lineas_rot) in enumerate(zip(datos, rots)):
        col, fila = i % cols, i // cols
        cx = x + col * (celda + gap_x)
        cy = y + fila * (alto_fila + gap_y)
        partes.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{56*esc:.1f}" height="{6*esc:.1f}" '
                      f'fill="{CIAN}" rx="{3*esc:.1f}"/>')
        base = cy + 6 * esc + 28 * esc + cap
        partes.append(XBOLD.paths(cifra, tam, cx, base, BLANCO))
        for j, l in enumerate(lineas_rot):
            partes.append(BOLD.paths(l, tam_rot, cx, base + 28 * esc + cap_rot + j * cap_rot * 1.5,
                                     VELO, tracking=tr_rot))
    filas = (len(datos) + cols - 1) // cols
    return partes, filas * alto_fila + (filas - 1) * gap_y


# ─────────────────────────────────────────────────────────── cromo del lienzo
def _lienzo(f, a, uid):
    """Fondo azul, y la foto en su franja con degradado al azul. Devuelve (partes, y_libre).

    y_libre = dónde puede empezar el texto sin pisar la foto."""
    W, H = f["w"], f["h"]
    p = [f'<rect width="{W}" height="{H}" fill="{AZUL}"/>']
    defs = [f'<pattern id="d{uid}" width="42" height="47" patternUnits="userSpaceOnUse">'
            f'<circle cx="21" cy="23.5" r="6.4" fill="{BLANCO}" fill-opacity=".18"/></pattern>',
            f'<clipPath id="c{uid}"><rect width="{W}" height="{H}"/></clipPath>']

    if not a.foto:
        p.append(f'<defs>{"".join(defs)}</defs>')
        p.append(f'<g clip-path="url(#c{uid})">'
                 f'<g transform="translate({W*0.58:.0f} {H*0.14:.0f}) scale({W/52:.2f})" opacity=".075">'
                 f'<path d="{_rayo_d()}" fill="{BLANCO}"/></g></g>')
        p.append(f'<rect x="{W-int(W*0.27)}" y="0" width="{int(W*0.27)}" height="{int(W*0.21)}" '
                 f'fill="url(#d{uid})"/>')
        arriba = f.get("seguro_arriba", 0) + (60 * f["esc"] if f.get("seguro_arriba") else 190 * f["esc"])
        return p, arriba

    img = _imagen(a.foto)
    if uid == "og":                              # la foto a la derecha, el texto a la izquierda
        fw = W * f["franja"]
        defs.append(f'<linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="0">'
                    f'<stop offset="0" stop-color="{AZUL}" stop-opacity="1"/>'
                    f'<stop offset=".55" stop-color="{AZUL}" stop-opacity=".35"/>'
                    f'<stop offset="1" stop-color="{AZUL}" stop-opacity=".18"/></linearGradient>')
        p.append(f'<defs>{"".join(defs)}</defs>')
        p.append(f'<image href="{img}" x="{W-fw:.0f}" y="0" width="{fw:.0f}" height="{H}" '
                 f'preserveAspectRatio="xMidYMid slice"/>')
        p.append(f'<rect x="{W-fw:.0f}" y="0" width="{fw:.0f}" height="{H}" fill="url(#g{uid})"/>')
        return p, 0.0

    # vertical: la foto arriba, difuminándose hacia el azul por abajo
    y0 = f.get("seguro_arriba", 0)
    fh = H * f["franja"]
    defs.append(f'<linearGradient id="g{uid}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{AZUL}" stop-opacity=".18"/>'
                f'<stop offset=".52" stop-color="{AZUL}" stop-opacity=".34"/>'
                f'<stop offset=".86" stop-color="{AZUL}" stop-opacity=".97"/>'
                f'<stop offset="1" stop-color="{AZUL}" stop-opacity="1"/></linearGradient>')
    p.append(f'<defs>{"".join(defs)}</defs>')
    p.append(f'<image href="{img}" x="0" y="{y0:.0f}" width="{W}" height="{fh:.0f}" '
             f'preserveAspectRatio="xMidYMid slice"/>')
    p.append(f'<rect x="0" y="{y0:.0f}" width="{W}" height="{fh:.0f}" fill="url(#g{uid})"/>')
    p.append(f'<rect x="{W-int(W*0.24)}" y="{y0+fh:.0f}" width="{int(W*0.24)}" '
             f'height="{int(W*0.15)}" fill="url(#d{uid})"/>')
    return p, y0 + fh + 46 * f["esc"]


def _remate(f, a, uid):
    """Logo y barra de cierre. Devuelve (partes, (y del logo, alto del logo)).

    ⚠️ Sobre azul la barra va BLANCO → CIAN, no blanco → ink: el ink sobre azul da 2,60:1,
    que es el par que DESIGN.md §1.2 prohíbe, y la mitad oscura se volvía invisible."""
    W, H, M = f["w"], f["h"], f["margen"]
    lock = (RAIZ / "co-marca" / "lockup-enlata-x-iavanza-blanco.svg") if a.comarca else \
           (RAIZ / "logo" / "iavanza-lockup-blanco.svg")
    ancho = f["logo"] * (1.9 if a.comarca else 1.0)
    vb = _vb(lock)
    alto = ancho * vb[3] / vb[2]
    p = []
    if f["logo_pos"] == "arriba-centro":
        # ⚠️ Esto centraba el logo DENTRO de `seguro_arriba`, y ese número es la banda que la
        # interfaz TAPA, no un sitio donde colocar cosas. Resultado: con --comarca y foto, el
        # lockup Enlata × IAvanza caía en y≈100 y Stories se lo comía entero. Lo cazó la regla
        # de zona segura el 7-ago-2026, en cuanto dejó de medir la media de la banda.
        ly = f["seguro_arriba"] + 26 * f["esc"]
        lx = (W - ancho) / 2
    else:
        lx = M
        ly = H - f["barra"] - 44 * f["esc"] - alto
    p.append(inline(lock, f"lk{uid}-", lx, ly, ancho))
    corte = W * 0.49
    p.append(f'<rect x="0" y="{H-f["barra"]}" width="{corte:.0f}" height="{f["barra"]}" fill="{BLANCO}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-f["barra"]}" width="{W-corte:.0f}" '
             f'height="{f["barra"]}" fill="{CIAN}"/>')
    return p, (ly, alto)


def _proximo(txt, x, y_base, ancho, esc, uid):
    """La línea de «qué viene», con la flecha del set de iconos."""
    cap = 25 * esc
    tam = BOLD.tam_para_caja_alta(cap)
    lado = cap * 1.7
    p = [f'<rect x="{x:.1f}" y="{y_base-lado:.1f}" width="{ancho:.1f}" height="{2*esc:.1f}" '
         f'fill="{BLANCO}" opacity=".24"/>']
    yb = y_base + cap * 0.9
    p.append(inline(RAIZ / "iconos" / "flecha-blanco.svg", f"fx{uid}-", x, yb - lado * 0.82, lado, lado))
    for j, l in enumerate(repartir(txt, BOLD, tam, ancho - lado * 1.5)[:2]):
        p.append(BOLD.paths(l, tam, x + lado * 1.5, yb + j * cap * 1.5, BLANCO))
    return p


# ────────────────────────────────────────────────────────────── composiciones
def vertical(nombre, a):
    """Retrato e historia: foto arriba, gracias y cifras en el medio, qué viene abajo."""
    f = FORMATOS[nombre]
    W, H, M, esc = f["w"], f["h"], f["margen"], f["esc"]
    p, arriba = _lienzo(f, a, nombre)
    remate, (logo_y, logo_h) = _remate(f, a, nombre)

    if f["logo_pos"] == "arriba-centro":
        abajo = H - f["seguro_abajo"]
        # El logo ya no vive dentro de la banda tapada, así que el texto empieza debajo de ÉL.
        arriba = max(arriba, logo_y + logo_h + 44 * esc)
    else:
        abajo = logo_y - 52 * esc
    ancho = W - 2 * M
    reserva = 92 * esc if a.proximo else 0

    def fabrica(k):
        c = Col(ancho, M)
        c.texto(a.antetitulo.upper(), BOLD, [x * esc * k for x in (26, 23, 20)], CIAN, 2, 1.55,
                tracking=0.09)
        c.aire(28 * esc * k)
        c.texto(a.evento, XBOLD, [x * esc * k for x in (60, 53, 47, 41, 36)], BLANCO, 4, 1.24)
        if a.fecha:
            c.aire(28 * esc * k)
            c.texto(a.fecha, REGULAR, [x * esc * k for x in (28, 25, 22)], VELO, 2, 1.5)
        if a.datos:
            c.aire(74 * esc * k)
            g, alto = rejilla(a.datos, M, c.y, ancho, esc * k,
                              cols=1 if len(a.datos) == 1 else 2,
                              cap_max=132 if len(a.datos) == 1 else 106)
            c.p.extend(g)
            c.y += alto
        if a.frase:
            c.aire(70 * esc * k)
            c.comilla(50 * esc * k, CIAN)
            c.aire(22 * esc * k)
            c.texto(a.frase, XBOLD, [x * esc * k for x in (40, 36, 32, 28)], BLANCO, 4, 1.32)
            if a.autor:
                c.aire(28 * esc * k)
                c.texto(a.autor, BOLD, [x * esc * k for x in (23, 20)], CIAN, 2, 1.5)
        return c

    for k in (1.0, .94, .88, .82, .76, .70, .64, .58, .52):
        col = fabrica(k)
        if col.y <= abajo - arriba - reserva:
            break
    else:
        print(f"  ⚠  en «{nombre}» el contenido no cabe ni al 52%: quita una cifra o acorta el "
              f"nombre del evento.")
    p.append(f'<g transform="translate(0 {arriba:.1f})">')
    p.extend(col.p)
    p.append("</g>")

    if a.proximo:
        p.extend(_proximo(a.proximo, M, abajo - 34 * esc, ancho, esc, nombre))
    p.extend(remate)
    return _envolver(p, W, H, nombre, a)


def horizontal(a):
    """og 1200×630: a la izquierda las gracias, a la derecha las cifras (o la foto)."""
    nombre = "og"
    f = FORMATOS[nombre]
    W, H, M, esc = f["w"], f["h"], f["margen"], f["esc"]
    p, _ = _lienzo(f, a, nombre)
    remate, (logo_y, logo_h) = _remate(f, a, nombre)

    # con foto, el texto se queda en la mitad izquierda; sin foto, cifras a la derecha
    izq_ancho = (W * 0.52 if a.foto else W * 0.44) - M
    der_x, der_ancho = W * 0.46, W - W * 0.46 - M

    c = Col(izq_ancho, M)
    c.texto(a.antetitulo.upper(), BOLD, [22 * esc, 19 * esc], CIAN, 2, 1.55, tracking=0.09)
    c.aire(22 * esc)
    c.texto(a.evento, XBOLD, [x * esc for x in (58, 51, 45, 39, 34)], BLANCO, 5, 1.24)
    if a.fecha:
        c.aire(22 * esc)
        c.texto(a.fecha, REGULAR, [26 * esc, 23 * esc], VELO, 2, 1.5)
    if a.foto and a.datos:                       # con foto no hay sitio a la derecha: van debajo
        c.aire(42 * esc)
        g, alto = rejilla(a.datos[:2], M, c.y, izq_ancho, esc * 0.86, cols=2, cap_max=62)
        c.p.extend(g)
        c.y += alto
        if len(a.datos) > 2:
            print(f"  ⚠  en «og» con foto sólo caben 2 cifras. Dejo fuera: "
                  f"{', '.join(c for c, _ in a.datos[2:])}")
    tope = logo_y - 34 * esc
    dy = max(120 * esc, 120 * esc + (tope - 120 * esc - c.y) / 2)
    p.append(f'<g transform="translate(0 {dy:.1f})">')
    p.extend(c.p)
    p.append("</g>")

    if a.datos and not a.foto:
        g, alto = rejilla(a.datos, der_x, 0, der_ancho, esc, cols=2 if len(a.datos) > 2 else 1,
                          cap_max=92)
        p.append(f'<g transform="translate(0 {max(120*esc, (H - f["barra"] - alto)/2):.1f})">')
        p.extend(g)
        p.append("</g>")
    p.extend(remate)
    return _envolver(p, W, H, nombre, a)


def _envolver(partes, W, H, nombre, a):
    aviso = ('     ⚠️ CIFRAS DE EJEMPLO: NO SON DATOS REALES. Sustitúyelas antes de publicar.\n'
             if a.plantilla else '')
    cab = (f'<!-- GENERADO por postevento.py — recap de evento, formato «{nombre}» {W}x{H}.\n'
           f'     «{a.evento}»\n{aviso}'
           f'     La foto va en franja: el texto no tapa rostros. Regla de Piero, no preferencia.\n'
           f'     Para cambiar algo, vuelve a correr postevento.py con otros datos. -->\n')
    return envolver("\n".join(partes), W, H, f"IAvanza — recap: {a.evento}", cab)


# ──────────────────────────────────────────────────────────────────── salida
def generar(a, out, base, png=True):
    out.mkdir(parents=True, exist_ok=True)
    hechos = []
    for fmt in a.formatos:
        svg = out / f"{base}--{fmt}.svg"
        svg.write_text(horizontal(a) if fmt == "og" else vertical(fmt, a), encoding="utf-8")
        print(f"  ✓ {svg.name}  ({FORMATOS[fmt]['w']}×{FORMATOS[fmt]['h']})")
        if png:
            subprocess.run(["rsvg-convert", str(svg), "-w", str(FORMATOS[fmt]["w"]),
                            "-o", str(svg.with_suffix(".png"))], check=True)
        hechos.append(svg)
    return hechos


def main():
    ap = argparse.ArgumentParser(description="Pieza de post-evento de IAvanza",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--evento", default="", help="Nombre del evento")
    ap.add_argument("--fecha", default="", help="Cuándo fue. Ej: «6 de agosto de 2026»")
    ap.add_argument("--antetitulo", default="Gracias por acompañarnos",
                    help="El saludo de arriba. Sale en versalitas")
    ap.add_argument("--dato", action="append", default=[],
                    help="« cifra | rótulo », repetible hasta 4. Ej: --dato \"312|personas conectadas\"")
    ap.add_argument("--frase", default="", help="Una frase que salió en el evento")
    ap.add_argument("--autor", default="", help="Quién la dijo")
    ap.add_argument("--proximo", default="", help="Qué viene. Ej: «Jueves 13: finanzas para emprender»")
    ap.add_argument("--foto", default="", help="Foto del evento. Va en FRANJA, nunca de fondo")
    ap.add_argument("--comarca", action="store_true",
                    help="Usa el lockup Enlata × IAvanza en vez de sólo IAvanza")
    ap.add_argument("--formatos", default="retrato,historia,og", help="retrato, historia, og")
    ap.add_argument("--salida", default="", help="Carpeta de salida")
    ap.add_argument("--sin-png", action="store_true", dest="sin_png")
    ap.add_argument("--plantilla", action="store_true",
                    help="Saca la pieza de ejemplo en plantillas/postevento/")
    a = ap.parse_args()
    exige("rsvg-convert")            # antes de escribir nada, no a mitad del lote

    if a.plantilla:
        a.evento = a.evento or "Última milla inteligente: emprender con movilidad eléctrica"
        a.fecha = a.fecha or "6 de agosto de 2026"
        # ⚠️ Cifras de EJEMPLO, no datos reales — y elegidas a propósito así:
        #    (1) van registrados Y llegaron, que es el doble dato que Enlata le pide por
        #        escrito a sus aliados; un solo número de asistencia no cumple ese contrato;
        #    (2) después van RESULTADOS, no vanidad: Enlata publicó que «medir asistentes es
        #        la métrica más fácil y la más inútil». Liderar con asistencia se contradice
        #        con su propio discurso.
        #    No hay ningún dato propio de satisfacción, de países ni de horas de un evento en
        #    RD: si no lo tienes medido, deja la cifra fuera. No la rellenes.
        a.dato = a.dato or ["412|se registraron", "287|llegaron",
                            "34|proyectos en marcha", "6|acuerdos entre asistentes"]
        a.frase = a.frase or "El crédito no es dinero gratis: es dinero con fecha."
        a.autor = a.autor or "Nombre Apellido, Cargo"
        a.proximo = a.proximo or "Jueves 13: finanzas para emprender"
        a.salida = a.salida or "plantillas/postevento"

    if not a.evento:
        ap.error("hace falta --evento \"Nombre del evento\"  (o --plantilla para ver el ejemplo)")

    a.formatos = [s.strip() for s in a.formatos.split(",") if s.strip()]
    for fmt in a.formatos:
        if fmt not in FORMATOS:
            ap.error(f"formato desconocido: «{fmt}». Los que hay: {', '.join(FORMATOS)}")

    a.datos = []
    for d in a.dato[:4]:
        cifra, _, rotulo = d.partition("|")
        a.datos.append((cifra.strip(), rotulo.strip()))
    if len(a.dato) > 4:
        print(f"  ⚠  pasaste {len(a.dato)} cifras y sólo caben 4. Dejo fuera: {', '.join(a.dato[4:])}")

    limpio = (a.evento.lower().split(":")[0]
              .replace("á", "a").replace("é", "e").replace("í", "i")
              .replace("ó", "o").replace("ú", "u").replace("ñ", "n"))
    base = re.sub(r"[^a-z0-9]+", "-", limpio).strip("-")[:40] or "recap"
    out = Path(a.salida) if a.salida else RAIZ / "_salida" / f"postevento-{base}"
    if not out.is_absolute():
        out = RAIZ / out
    print(f"\n▸ recap de «{a.evento}» — {len(a.datos)} cifras, {len(a.formatos)} formatos")
    if a.plantilla:
        print("  ⚠  las cifras del ejemplo NO son datos reales: no publiques esta pieza tal cual.")
    hechos = generar(a, out, "recap" if a.salida else base, png=not a.sin_png)
    auditoria.desde_generador(hechos, f"recap de post-evento de IAvanza: «{a.evento}»")
    ruta = out.relative_to(RAIZ) if out.is_relative_to(RAIZ) else out
    print(f"\nEn {ruta}\n"
          f"  · retrato   → feed de Instagram, Facebook y LinkedIn\n"
          f"  · historia  → historia, y de fondo para un reel\n"
          f"  · og        → vista previa de enlace y post horizontal de LinkedIn\n")


if __name__ == "__main__":
    main()
