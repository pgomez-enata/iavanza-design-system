#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
certificado.py — certificados de participación de IAvanza, en A4 horizontal.

Saca SVG y PDF. Funciona de uno en uno o **por lote desde un CSV**, que es lo que hace
falta después de un webinar con 60 asistentes: un PDF por persona más un PDF unido para
imprimir o archivar.

El texto va en Archivo convertido a trazo, así que el PDF se abre igual en cualquier
máquina sin instalar nada.

UNO SOLO:

    python3 certificado.py \\
      --nombre "el diseñador Pérez Rodríguez" \\
      --evento "Última milla inteligente: emprender con movilidad eléctrica" \\
      --fecha "6 de agosto de 2026" --horas 2 --modalidad online \\
      --firma "Piero Gómez|Director Ejecutivo, Fundación Enlata" \\
      --firma "Billy Romero|CEO, Cenntro Electric" \\
      --pdf

POR LOTE — el CSV necesita una columna «nombre» (si hay «puesto» o «empresa», se usan):

    python3 certificado.py --lote asistentes.csv \\
      --evento "Última milla inteligente" --fecha "6 de agosto de 2026" \\
      --horas 2 --modalidad online --pdf --unido

CÓDIGO DE VERIFICACIÓN: cada certificado lleva un folio corto y estable (mismo nombre +
mismo evento = mismo folio). No es criptográfico, sirve para buscar en la lista de
asistencia y para que dos certificados no se confundan.
"""

import argparse, csv, hashlib, re, subprocess, sys, unicodedata
from pathlib import Path
import auditoria
from entorno import exige
from piezas import (Pildora, envolver, inline, repartir, rotulo,
                    XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

# A4 horizontal en puntos (lo que espera una imprenta)
W, H     = 841.89, 595.28
MARGEN   = 54
BARRA_H  = 22
LOGO_W   = 190


def folio(nombre, evento):
    base = f"{nombre.strip().lower()}|{evento.strip().lower()}"
    h = hashlib.sha256(base.encode("utf-8")).hexdigest().upper()
    return f"IA-{h[:4]}-{h[4:8]}"


def _rayo_d():
    import re
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    d = re.search(r'<path d="([^"]+)"', iso).group(1)
    return "M" + d.split("M")[1].strip()


def construir(nombre, a):
    AZUL, INK, BLANCO, SLATE = ROLE["primario"], PRIM["ink"], PRIM["blanco"], PRIM["slate"]
    p = [f'<rect width="{W}" height="{H}" fill="{BLANCO}"/>']

    # marca de fondo: el rayo del isotipo, casi invisible
    p.append(f'<g transform="translate(585 -55) scale(9.6)" opacity=".038">'
             f'<path d="{_rayo_d()}" fill="{AZUL}"/></g>')
    p.append('<defs>'
             f'<pattern id="dots" width="17" height="19" patternUnits="userSpaceOnUse">'
             f'<circle cx="8.5" cy="9.5" r="2.6" fill="{AZUL}" fill-opacity=".16"/></pattern></defs>')
    p.append(f'<rect x="{W-136}" y="0" width="136" height="102" fill="url(#dots)"/>')

    # barra inferior, el mismo remate que el flyer
    corte = W * 0.49
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{corte:.0f}" height="{BARRA_H}" fill="{AZUL}"/>')
    p.append(f'<rect x="{corte:.0f}" y="{H-BARRA_H}" width="{W-corte:.0f}" height="{BARRA_H}" fill="{INK}"/>')

    # logo arriba a la izquierda
    p.append(inline(RAIZ / "logo" / "iavanza-lockup.svg", "lk-", MARGEN, 46, LOGO_W))

    # folio arriba a la derecha
    f = folio(nombre, a.evento)
    tamf = REGULAR.tam_para_caja_alta(7.5)
    p.append(REGULAR.paths(f"FOLIO {f}", tamf, W - MARGEN - REGULAR.ancho(f"FOLIO {f}", tamf), 60, SLATE))

    ancho = W - 2 * MARGEN
    cx = W / 2

    def centrado(txt, fnt, cap, y, color, tracking=0.0):
        tam = fnt.tam_para_caja_alta(cap)
        w = fnt.ancho(txt, tam, tracking)
        return fnt.paths(txt, tam, cx - w / 2, y, color, tracking=tracking), tam

    # antetítulo
    g, _ = centrado("CERTIFICADO DE PARTICIPACIÓN", BOLD, 11, 150, AZUL, tracking=4.2)
    p.append(g)
    p.append(f'<rect x="{cx-26:.0f}" y="164" width="52" height="3" fill="{AZUL}" rx="1.5"/>')

    # «se otorga a»
    g, _ = centrado("Se otorga a", REGULAR, 12, 205, SLATE); p.append(g)

    # el nombre — el protagonista. Se encoge si es largo.
    for cap in (40, 36, 32, 28, 25, 22):
        tam = XBOLD.tam_para_caja_alta(cap)
        if XBOLD.ancho(nombre, tam) <= ancho - 40:
            break
    g, _ = centrado(nombre, XBOLD, cap, 258, INK); p.append(g)
    p.append(f'<rect x="{MARGEN+70}" y="278" width="{ancho-140:.0f}" height="1.6" fill="{PRIM["gris-claro"]}"/>')

    # el evento
    g, _ = centrado("por su participación en", REGULAR, 12, 312, SLATE); p.append(g)
    tam_ev = XBOLD.tam_para_caja_alta(17)
    lineas = repartir(a.evento, XBOLD, tam_ev, ancho - 80)
    y = 344
    for l in lineas[:3]:
        w = XBOLD.ancho(l, tam_ev)
        p.append(XBOLD.paths(l, tam_ev, cx - w / 2, y, AZUL)); y += 25

    # datos: fecha · duración · modalidad
    datos = []
    if a.fecha:     datos.append(("fecha", [a.fecha]))
    if a.horas:     datos.append(("duracion", [f"{a.horas} HORAS" if str(a.horas) != "1" else "1 HORA"]))
    if a.modalidad:
        ic = "modalidad" if a.modalidad.lower().startswith("onl") else "presencial"
        datos.append((ic, [a.modalidad.upper()]))
    objetos = [Pildora(ic, ln, peso=700) for ic, ln in datos]
    if objetos:
        alto, gap = 26, 34
        total = sum(o.medir(alto)[0] for o in objetos) + gap * (len(objetos) - 1)
        x = cx - total / 2
        for o in objetos:
            g, w = o.svg(x, y + 12, alto, AZUL, SLATE)
            p.append(g); x += w + gap

    # firmas
    firmas = [f for f in (a.firma or []) if f.strip()]
    if firmas:
        ancho_f = 210
        hueco = ancho_f * len(firmas) + 60 * (len(firmas) - 1)
        x = cx - hueco / 2 - (58 if a.qr else 0)
        yf = H - BARRA_H - 92
        for fr in firmas:
            partes = [t.strip() for t in fr.split("|")]
            quien = partes[0]
            cargo = partes[1] if len(partes) > 1 else ""
            p.append(f'<rect x="{x:.0f}" y="{yf}" width="{ancho_f}" height="1.4" fill="{PRIM["ink"]}" opacity=".45"/>')
            tam = BOLD.tam_para_caja_alta(10)
            p.append(BOLD.paths(quien, tam, x + (ancho_f - BOLD.ancho(quien, tam)) / 2, yf + 21, INK))
            if cargo:
                tamc = REGULAR.tam_para_caja_alta(7.8)
                for i, l in enumerate(repartir(cargo, REGULAR, tamc, ancho_f)):
                    p.append(REGULAR.paths(l, tamc, x + (ancho_f - REGULAR.ancho(l, tamc)) / 2,
                                           yf + 37 + i * 12, SLATE))
            x += ancho_f + 60

    # co-marca abajo a la izquierda
    p.append(inline(RAIZ / "co-marca" / "lockup-enlata-x-iavanza-color.svg", "cm-",
                    MARGEN, H - BARRA_H - 52, alto=26))

    # QR opcional
    if a.qr:
        lado = 54
        qx, qy = W - MARGEN - lado, H - BARRA_H - 58 - lado
        p.append(f'<g transform="translate({qx:.0f} {qy:.0f})">{_qr(a.qr, lado)}</g>')
        tamq = BOLD.tam_para_caja_alta(6)
        for i, l in enumerate(("ÚNETE A LA", "COMUNIDAD")):
            w = BOLD.ancho(l, tamq, 0.6)
            p.append(BOLD.paths(l, tamq, qx + (lado - w) / 2, qy + lado + 14 + i * 11, SLATE, tracking=0.6))

    cab = (f'<!-- GENERADO por certificado.py — certificado de participación de IAvanza.\n'
           f'     A4 horizontal (841.89 x 595.28 pt). Texto en Archivo convertido a trazo.\n'
           f'     Folio {f} — sale del nombre y del evento, así que es estable. -->\n')
    return envolver("\n".join(p), W, H, f"Certificado — {nombre}", cab)


def _qr(texto, lado=58):
    """QR en vector con qrencode, recoloreado a la marca."""
    import re, tempfile
    with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as t:
        tmp = Path(t.name)
    subprocess.run(["qrencode", "-t", "SVG", "-m", "0", "-s", "6", "-o", str(tmp), texto], check=True)
    s = tmp.read_text(encoding="utf-8"); tmp.unlink(missing_ok=True)
    vb = re.search(r'viewBox="([\d.\s-]+)"', s).group(1)
    cuerpo = s[s.index(">", s.index("<svg")) + 1: s.rindex("</svg>")]
    cuerpo = cuerpo.replace('fill="#ffffff"', 'fill="none"').replace('fill="#000000"', f'fill="{ROLE["primario"]}"')
    cuerpo = re.sub(r'id="(QRcode|Pattern)"', '', cuerpo)
    return f'<svg width="{lado}" height="{lado}" viewBox="{vb}">{cuerpo}</svg>'


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", s)
    return "-".join(s.lower().split())[:60].strip("-")


def main():
    ap = argparse.ArgumentParser(description="Certificados de participación de IAvanza",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--nombre", default="", help="Nombre de quien recibe el certificado")
    ap.add_argument("--lote", default="", help="CSV con una columna «nombre»")
    ap.add_argument("--evento", required=True)
    ap.add_argument("--fecha", default="", help="Ej: «6 de agosto de 2026»")
    ap.add_argument("--horas", default="", help="Duración en horas")
    ap.add_argument("--modalidad", default="", help="online | presencial")
    ap.add_argument("--firma", action="append", default=[], help='«Nombre|Cargo». Repetible (máx. 3)')
    ap.add_argument("--qr", default="", help="URL para el QR (p. ej. el grupo de la comunidad)")
    ap.add_argument("--salida", default="_salida/certificados")
    ap.add_argument("--pdf", action="store_true", help="Saca también el PDF de cada uno")
    ap.add_argument("--unido", action="store_true", help="Además, un solo PDF con todos (implica --pdf)")
    a = ap.parse_args()
    if a.pdf:                       # sin rsvg no hay PNG/PDF: mejor saberlo ya
        exige("rsvg-convert")

    if a.unido:
        a.pdf = True
    if not a.nombre and not a.lote:
        sys.exit("Dime a quién: --nombre \"el diseñador Pérez\"  o  --lote asistentes.csv")

    nombres = []
    if a.lote:
        ruta = Path(a.lote).expanduser()
        if not ruta.exists():
            sys.exit(f"No encuentro el CSV: {ruta}")
        with ruta.open(encoding="utf-8-sig", newline="") as fh:
            filas = list(csv.DictReader(fh))
        if not filas:
            sys.exit("El CSV está vacío.")
        col = next((c for c in filas[0] if c and c.strip().lower() in
                    ("nombre", "nombres", "name", "nombre completo", "participante")), None)
        if not col:
            sys.exit(f"El CSV no tiene columna «nombre». Tiene: {list(filas[0])}")
        vistos = set()
        for f in filas:
            n = (f.get(col) or "").strip()
            if n and n.lower() not in vistos:
                vistos.add(n.lower()); nombres.append(n)
        print(f"  {len(filas)} filas → {len(nombres)} nombres únicos")
    else:
        nombres = [a.nombre]

    out = Path(a.salida)
    if not out.is_absolute():
        out = RAIZ / out
    out.mkdir(parents=True, exist_ok=True)
    pdfs, svgs = [], []
    for n in nombres:
        base = out / f"certificado-{slug(n)}"
        base.with_suffix(".svg").write_text(construir(n, a), encoding="utf-8")
        svgs.append(base.with_suffix(".svg"))
        if a.pdf:
            subprocess.run(["rsvg-convert", "-f", "pdf", str(base.with_suffix(".svg")),
                            "-o", str(base.with_suffix(".pdf"))], check=True)
            pdfs.append(base.with_suffix(".pdf"))
        print(f"  ✓ {n}  ·  folio {folio(n, a.evento)}")

    # En un lote se audita UNO: la maqueta es idéntica en todos, sólo cambia el nombre.
    # Auditar 60 certificados serían 60 llamadas al modelo para el mismo diseño.
    if svgs:
        if len(svgs) > 1:
            print(f"  (audito 1 de {len(svgs)}: la maqueta es la misma en todos)")
        auditoria.desde_generador(svgs[:1], f"certificado de participación de IAvanza, "
                                            f"A4 horizontal · «{a.evento}»")

    if a.unido and pdfs:
        try:
            from pypdf import PdfWriter
        except ImportError:
            print("  ⚠  falta pypdf (pip3 install pypdf): no puedo unirlos"); return
        wr = PdfWriter()
        for f in pdfs:
            wr.append(str(f))
        destino = out / f"TODOS-{slug(a.evento)}.pdf"
        with destino.open("wb") as fh:
            wr.write(fh)
        print(f"\n✓ {len(pdfs)} certificados en {rotulo(out, RAIZ)}/")
        print(f"✓ unido: {rotulo(destino, RAIZ)}")
    else:
        print(f"\n✓ {len(nombres)} en {rotulo(out, RAIZ)}/")


if __name__ == "__main__":
    main()
