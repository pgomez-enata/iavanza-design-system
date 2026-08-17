#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — motor del sistema de diseño IAvanza.

TODO lo que hay en este repo que no sea `tokens/tokens.json`, `_fuente/` o los SVG
extraídos del .ai se GENERA con este script. Si cambias un color, cámbialo en
tokens.json y vuelve a correr esto: se propaga solo a CSS, YAML, Python, a los
logos recoloreados, a los patrones y a los overlays de vídeo.

    python3 build.py                # todo
    python3 build.py tokens         # tokens.css / .yaml / .py / paleta.txt
    python3 build.py fuentes        # instancia Archivo variable -> TTF estáticos
    python3 build.py logo           # recolorea isotipo y lockup
    python3 build.py patrones       # trama de puntos y fondo paramétricos
    python3 build.py componentes    # banner de expositor con texto EDITABLE
    python3 build.py iconos         # 38 iconos de trazo x 4 colores
    python3 build.py comarca        # lockup Enlata x IAvanza
    python3 build.py flyer          # plantilla del flyer de evento 16:9
    python3 build.py certificado    # certificado de participacion (muestra)
    python3 build.py zoom           # fondos virtuales + laminas + rotulo para OBS
    python3 build.py plantillas     # lienzos por formato (post, historia, LinkedIn, YouTube...)
    python3 build.py overlays       # PNG 1080x1920 para el pipeline de vídeo
    python3 build.py verificar      # AUDITORÍA: colores fuera de paleta, SVG rotos
    python3 build.py contacto       # hoja de contacto PNG de todo el sistema

Dependencias: fontTools y Pillow (pip3), y `rsvg-convert` (brew install librsvg).
`python3 build.py doctor` las comprueba todas y dice cómo instalar lo que falte.
"""

import json, os, re, sys, subprocess, shutil
from pathlib import Path
from entorno import doctor, exige

RAIZ = Path(__file__).resolve().parent
TOK  = json.loads((RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))

PRIM = {k: v["hex"] for k, v in TOK["color"]["primitivos"].items()}
ROLES = {k: v for k, v in TOK["color"]["roles"].items() if not k.startswith("_")}
ROLE  = {k: PRIM[v["ref"]] for k, v in ROLES.items()}
COMU = {k: v for k, v in TOK["color"]["comunidades"].items() if not k.startswith("_")}
DIVI = {k: v for k, v in TOK["color"]["divisiones"].items() if not k.startswith("_")}

def log(*a): print("  ", *a)
def titulo(t): print(f"\n\033[1m▸ {t}\033[0m")

def rsvg(svg: Path, png: Path, ancho=None, alto=None):
    cmd = ["rsvg-convert", str(svg), "-o", str(png)]
    if ancho: cmd += ["-w", str(ancho)]
    if alto:  cmd += ["-h", str(alto)]
    subprocess.run(cmd, check=True)


# ───────────────────────────────────────────────────────────── tokens derivados
def gen_tokens():
    titulo("tokens derivados")
    out = RAIZ / "tokens"

    # ---- CSS ----
    L = ["/* GENERADO por build.py desde tokens.json — NO EDITAR A MANO */",
         f"/* IAvanza design system v{TOK['meta']['version']} — {TOK['meta']['actualizado']} */",
         ":root {", "  /* primitivos */"]
    for k, v in TOK["color"]["primitivos"].items():
        est = v.get("estado")
        L.append(f"  --ia-{k}: {v['hex']};" + (f" /* {est} */" if est else ""))
    L.append("\n  /* roles — usa ESTOS en el código, no los primitivos */")
    for k, v in ROLES.items():
        L.append(f"  --ia-{k}: var(--ia-{v['ref']}); /* {v['uso']} */")
    L.append("\n  /* comunidades */")
    for k, v in COMU.items():
        L.append(f"  --ia-com-{k}: {v['hex']}; /* {v['nombre']} */")
    L.append("\n  /* divisiones (capa de marca) */")
    for k, v in DIVI.items():
        L.append(f"  --ia-div-{k}: {v['hex']};")
    L.append("\n  /* co-marca Enlata */")
    for k, v in TOK["color"]["co-marca-enlata"].items():
        if not k.startswith("_"): L.append(f"  --enlata-{k}: {v['hex']};")
    L.append("\n  /* tipografía */")
    for k, f in TOK["tipografia"]["familias"].items():
        if k.startswith("_"): continue
        ejes = " ".join(f"'{a}' {b}" for a, b in f["ejes"].items())
        L.append(f"  --ia-font-{k}: '{f['familia']}';")
        L.append(f"  --ia-fvar-{k}: {ejes};")
    L.append("\n  /* escala tipográfica (px) */")
    for k, v in TOK["tipografia"]["escala"].items():
        if not k.startswith("_"): L.append(f"  --ia-text-{k}: {v}px;")
    L.append("\n  /* espaciado (px) */")
    for k, v in TOK["espaciado"].items():
        if not k.startswith("_"): L.append(f"  --ia-space-{k}: {v}px;")
    L.append("}")
    (out / "tokens.css").write_text("\n".join(L) + "\n", encoding="utf-8")
    log("tokens.css")

    # ---- YAML (para los pipelines de vídeo, que leen YAML) ----
    def yml(o, ind=0):
        sp = "  " * ind; r = []
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    r.append(f"{sp}{k}:"); r.append(yml(v, ind + 1))
                else:
                    r.append(f"{sp}{k}: {json.dumps(v, ensure_ascii=False)}")
        elif isinstance(o, list):
            for v in o:
                if isinstance(v, (dict, list)):
                    r.append(f"{sp}-"); r.append(yml(v, ind + 1))
                else:
                    r.append(f"{sp}- {json.dumps(v, ensure_ascii=False)}")
        return "\n".join(x for x in r if x)
    (out / "tokens.yaml").write_text(
        "# GENERADO por build.py desde tokens.json — NO EDITAR A MANO\n" + yml(TOK) + "\n",
        encoding="utf-8")
    log("tokens.yaml")

    # ---- Python (para los scripts de ffmpeg / PIL) ----
    P = ['"""GENERADO por build.py desde tokens.json — NO EDITAR A MANO."""', ""]
    for k, v in PRIM.items():
        P.append(f'{k.upper().replace("-","_")} = "{v}"')
    P.append("")
    for k, v in ROLES.items():
        P.append(f'{k.upper().replace("-","_")} = "{PRIM[v["ref"]]}"')
    P.append("")
    P.append("COMUNIDADES = " + json.dumps({k: v["hex"] for k, v in COMU.items()}, indent=4, ensure_ascii=False))
    P.append("DIVISIONES  = " + json.dumps({k: v["hex"] for k, v in DIVI.items()}, indent=4, ensure_ascii=False))
    P.append("VIDEO       = " + json.dumps({k: v for k, v in TOK["video"].items() if not k.startswith("_")}, indent=4, ensure_ascii=False))
    P.append("")
    P.append("def rgb(h):\n    h = h.lstrip('#')\n    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))")
    (out / "tokens.py").write_text("\n".join(P) + "\n", encoding="utf-8")
    log("tokens.py")

    # ---- paleta plana para copiar y pegar en Canva / PowerPoint ----
    T = [f"PALETA IAvanza — v{TOK['meta']['version']} ({TOK['meta']['actualizado']})",
         "Copia y pega estos códigos en Canva, PowerPoint o donde te pidan un color.", "",
         "MARCA"]
    for k, v in ROLES.items():
        T.append(f"  {PRIM[v['ref']]}   {k:17s} {v['uso']}")
    T += ["", "COMUNIDADES"]
    for k, v in COMU.items():
        T.append(f"  {v['hex']}   {v['nombre']}")
    T += ["", "CO-MARCA ENLATA"]
    for k, v in TOK["color"]["co-marca-enlata"].items():
        if not k.startswith("_"): T.append(f"  {v['hex']}   Enlata {k}")
    (out / "paleta.txt").write_text("\n".join(T) + "\n", encoding="utf-8")
    log("paleta.txt")


# ───────────────────────────────────────────────────────── instancias de fuente
def gen_fuentes():
    titulo("fuentes — instancias estáticas de Archivo variable")
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
    except ImportError:
        log("⚠  falta fontTools:  pip3 install fonttools    (me salto este paso)"); return
    vf = RAIZ / "fuentes" / "Archivo-VF.ttf"
    if not vf.exists():
        log("⚠  no encuentro fuentes/Archivo-VF.ttf"); return
    quiere = {
        "Archivo-SemiExpanded-ExtraBold": {"wght": 800, "wdth": 112.5},   # logo / display
        "Archivo-ExtraBold":              {"wght": 800, "wdth": 100},     # titulares
        "Archivo-Bold":                   {"wght": 700, "wdth": 100},
        "Archivo-Medium":                 {"wght": 500, "wdth": 100},
        "Archivo-Regular":                {"wght": 400, "wdth": 100},     # cuerpo
    }
    for nombre, ejes in quiere.items():
        f = TTFont(str(vf))
        instantiateVariableFont(f, ejes, inplace=True, updateFontNames=True)
        dest = RAIZ / "fuentes" / f"{nombre}.ttf"
        f.save(str(dest))
        log(f"{nombre}.ttf  ({dest.stat().st_size//1024} KB)  {ejes}")


# ─────────────────────────────────────────────────────────── logo recoloreado
def gen_logo():
    titulo("logo — variantes recoloreadas desde el isotipo currentColor")
    base = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    variantes = {
        "iavanza-isotipo-azul.svg":   ROLE["primario"],
        "iavanza-isotipo-blanco.svg": PRIM["blanco"],
        "iavanza-isotipo-ink.svg":    PRIM["ink"],
        "iavanza-isotipo-velo.svg":   PRIM["gris-velo"],
    }
    for nombre, hexv in variantes.items():
        (RAIZ / "logo" / nombre).write_text(base.replace("currentColor", hexv), encoding="utf-8")
        log(f"{nombre}  {hexv}")

    dest = RAIZ / "logo" / "comunidades"
    for k, v in COMU.items():
        (dest / f"isotipo-{k}.svg").write_text(base.replace("currentColor", v["hex"]), encoding="utf-8")
    log(f"comunidades/isotipo-*.svg  ({len(COMU)} isotipos regenerados desde tokens)")

    # El isotipo sí se genera aquí; el LOCKUP no. Los lockups de comunidad llevan el nombre
    # trazado con la geometría medida del vector oficial y se generan aparte, con
    # `03 Comunidades/_generador/lockup.py` (necesita uharfbuzz, que el sistema no exige).
    # Sin este aviso, dar de alta una comunidad en los tokens dejaba el kit ROTO EN SILENCIO:
    # el 7-ago-2026, con IA Human e IA Teachers ya en tokens y sin sus lockups, `zoom.py
    # fondos` reventó a mitad del bucle y se quedaron sin regenerar tres fondos virtuales.
    faltan = [n for k in COMU
              for n in (f"lockup-{k}.svg", f"lockup-{k}-blanco.svg",
                        f"lockup-{k}-oscuro.svg", f"lockup-{k}-mono.svg")
              if not (dest / n).exists()]
    if faltan:
        log(f"⚠  faltan {len(faltan)} lockup(s) de comunidad: {', '.join(faltan[:6])}"
            f"{' …' if len(faltan) > 6 else ''}")
        log("   Genéralos con  03 Comunidades/_generador/lockup.py  antes de correr zoom.py, "
            "o el kit de webinar se queda a medias sin decirlo.")

    # variantes «sobre oscuro»: sólo las comunidades que no llegan a 3:1 contra el ink
    n = 0
    for k, v in COMU.items():
        so = v.get("sobre_oscuro")
        if not so: continue
        (dest / f"isotipo-{k}-oscuro.svg").write_text(base.replace("currentColor", so), encoding="utf-8")
        lock = dest / f"lockup-{k}-oscuro.svg"
        if lock.exists():
            s = lock.read_text(encoding="utf-8")
            viejo = next((h for h in re.findall(r'#[0-9A-Fa-f]{6}', s) if h.upper() != "#FFFFFF"), None)
            if viejo and viejo.upper() != so.upper():
                lock.write_text(s.replace(viejo, so), encoding="utf-8")
        n += 1
    log(f"comunidades/*-oscuro  ({n} recoloreadas a 3:1 contra #353535)")

    # Puyadores no tiene color propio: `hereda_de: primario`. Su lockup de color venía
    # del paquete oficial con el azul de entonces, así que se resincroniza aquí. Los de
    # blanco y mono no llevan azul, y el -oscuro ya lo arregló el bucle de arriba.
    for k, v in COMU.items():
        if v.get("hereda_de") != "primario":
            continue
        lock = dest / f"lockup-{k}.svg"
        if not lock.exists():
            continue
        s = lock.read_text(encoding="utf-8")
        viejo = next((h for h in re.findall(r'#[0-9A-Fa-f]{6}', s)
                      if h.upper() not in ("#FFFFFF", PRIM["ink"].upper())), None)
        if viejo and viejo.upper() != v["hex"].upper():
            lock.write_text(s.replace(viejo, v["hex"]), encoding="utf-8")
            log(f"comunidades/lockup-{k}.svg  {viejo} → {v['hex']}  (hereda del primario)")

    # lockups: se derivan del vector LIMPIO extraído del .ai (pág. 7).
    # OJO: el `iavanza-lockup.svg` del kit viejo era una hoja de contacto con tres
    # versiones apiladas; el viewBox recortaba a una, pero al incrustarlo salían las tres.
    ofi = (RAIZ / "logo" / "iavanza-lockup-oficial.svg").read_text(encoding="utf-8")
    def recolorear(texto, mapa):
        for viejo, nuevo in mapa.items():
            texto = texto.replace(viejo, nuevo)
        return texto
    AZ, IN = "rgb(1.960784%, 44.705882%, 86.666667%)", "rgb(20.799255%, 20.799255%, 20.799255%)"
    AZ2 = "rgb(1.998901%, 44.699097%, 86.698914%)"
    BL, VE = "rgb(100%, 100%, 100%)", "rgb(95.299072%, 95.700073%, 95.700073%)"
    # El vector del diseñador trae el lockup en #0572DD. Desde que el azul de la marca es
    # #0262E5 (2-ago) hay que recolorearlo: los dos azules se distinguen (ΔE2000 6.2), así que
    # un lockup sin tocar dentro de una pieza nueva se lee como dos azules en la misma pieza.
    # El original intacto se queda en iavanza-lockup-oficial.svg.
    (RAIZ / "logo" / "iavanza-lockup.svg").write_text(
        recolorear(ofi, {AZ: ROLE["primario"], AZ2: ROLE["primario"]}), encoding="utf-8")
    (RAIZ / "logo" / "iavanza-lockup-blanco.svg").write_text(
        recolorear(ofi, {AZ: BL, AZ2: BL, IN: BL}), encoding="utf-8")
    (RAIZ / "logo" / "iavanza-lockup-ink.svg").write_text(
        recolorear(ofi, {AZ: IN, AZ2: IN}), encoding="utf-8")
    (RAIZ / "logo" / "iavanza-lockup-velo.svg").write_text(
        recolorear(ofi, {AZ: VE, AZ2: VE, IN: VE}), encoding="utf-8")
    log("lockup: oficial · blanco · ink · velo (derivados del vector limpio del .ai)")

    _contacto_comunidades(dest)

    # PNG del isotipo a varios tamaños, para WhatsApp / favicon / avatares
    png = RAIZ / "logo" / "_png"; png.mkdir(exist_ok=True)
    for nombre in ["iavanza-isotipo-azul", "iavanza-isotipo-blanco"]:
        for w in (256, 512, 1024):
            rsvg(RAIZ / "logo" / f"{nombre}.svg", png / f"{nombre}-{w}.png", ancho=w)
    log("_png/ isotipo azul y blanco a 256 / 512 / 1024 px")


def _contacto_comunidades(dest):
    """La hoja de contacto de los lockups de comunidad, con su color y sus Champions.

    Se genera desde tokens.json en vez de quedarse como PNG suelto: la que venía del kit
    decía «LAS 11 COMUNIDADES» y traía Puyadores en el azul viejo (#0572DD), o sea que
    mentía en dos cosas a la vez y nadie tenía cómo rehacerla.
    """
    from piezas import inline, alto_para_isotipo, tam_para_ancho, BOLD, REGULAR
    ISOTIPO, MARGEN, FILA, CAB, X_TXT = 44, 48, 118, 150, 700
    W = 1260
    H = CAB + FILA * len(COMU) + 24
    INK, SLATE, AZUL = PRIM["ink"], PRIM["slate"], ROLE["primario"]

    p = [f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
         BOLD.paths(f"IAVANZA · LOCKUPS DE LAS {len(COMU)} COMUNIDADES",
                    BOLD.tam_para_caja_alta(34), MARGEN, 74, INK),
         REGULAR.paths("Texto convertido a trazos · Archivo SemiExpanded ExtraBold · "
                       "generado desde tokens.json",
                       REGULAR.tam_para_caja_alta(15), MARGEN, 108, SLATE)]
    # Un solo cuerpo para las trece líneas de Champions: el que deje caber la más larga
    # («IA Automate» tiene cuatro nombres y se salía del lienzo por la derecha).
    pies = {k: f'{v["hex"]}   ·   {" · ".join(v.get("champions") or []) or "Champions por definir"}'
            for k, v in COMU.items()}
    tam_pie = min(BOLD.tam_para_caja_alta(15),
                  min(tam_para_ancho(BOLD, t, W - MARGEN - X_TXT) for t in pies.values()))
    for i, (k, v) in enumerate(COMU.items()):
        y = CAB + i * FILA
        lock = dest / f"lockup-{k}.svg"
        if lock.exists():
            alto = alto_para_isotipo(lock, ISOTIPO)
            p.append(inline(lock, f"c{k}-", MARGEN, y + (FILA - alto) / 2 - 8, alto=alto))
        p.append(BOLD.paths(v["nombre"], BOLD.tam_para_caja_alta(19), X_TXT, y + 48, INK))
        p.append(BOLD.paths(pies[k], tam_pie, X_TXT, y + 78, SLATE))
        if i:
            p.insert(3, f'<rect x="{MARGEN}" y="{y - 6}" width="{W - MARGEN * 2}" '
                        f'height="1" fill="{PRIM["gris-velo"]}"/>')
    p.append(f'<rect x="0" y="{H - 10}" width="{W * .49:.0f}" height="10" fill="{AZUL}"/>')
    p.append(f'<rect x="{W * .49:.0f}" y="{H - 10}" width="{W - W * .49:.0f}" height="10" '
             f'fill="{INK}"/>')

    svg = dest / f"_contacto-{len(COMU)}-lockups.svg"
    svg.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n'
                   f'<!-- GENERADO por build.py desde tokens.json — NO EDITAR A MANO -->\n'
                   f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
                   f'width="{W}" height="{H}"><title>IAvanza — lockups de comunidad</title>\n'
                   + "\n".join(p) + "\n</svg>\n", encoding="utf-8")
    rsvg(svg, dest / f"_contacto-{len(COMU)}-lockups.png", ancho=W)
    svg.unlink()
    for viejo in dest.glob("_contacto-*-lockups.png"):
        if viejo.name != f"_contacto-{len(COMU)}-lockups.png":
            viejo.unlink()
            log(f"quitada {viejo.name} (la sustituye la de {len(COMU)})")
    log(f"comunidades/_contacto-{len(COMU)}-lockups.png  ({W}×{H})")


# ──────────────────────────────────────────────────────── patrones paramétricos
def gen_patrones():
    titulo("patrones — versiones paramétricas (los originales del .ai pesan 5 MB)")
    p = TOK["patrones"]["trama_puntos"]
    d, px, py = p["diametro"], p["paso_x"], p["paso_y"]
    col = ROLE["primario"]; o0, o1 = p["opacidad"]["izquierda"], p["opacidad"]["derecha"]
    W, H = px * 13, py * 8
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- GENERADO por build.py desde tokens.json — NO EDITAR A MANO.
     Trama de puntos IAvanza. Rejilla rectangular: paso X {px}, paso Y {py}, punto Ø {d}.
     Escálalo o recórtalo como quieras: es un <pattern>, se repite solo. -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">
<title>IAvanza — trama de puntos</title>
<defs>
  <pattern id="pts" width="{px}" height="{py}" patternUnits="userSpaceOnUse">
    <circle cx="{px/2}" cy="{py/2}" r="{d/2}" fill="{col}"/>
  </pattern>
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="{o0}"/>
    <stop offset="1" stop-color="#fff" stop-opacity="{o1}"/>
  </linearGradient>
  <mask id="m"><rect width="{W:.0f}" height="{H:.0f}" fill="url(#fade)"/></mask>
</defs>
<rect width="{W:.0f}" height="{H:.0f}" fill="url(#pts)" mask="url(#m)"/>
</svg>
'''
    (RAIZ / "patrones" / "trama-puntos.svg").write_text(svg, encoding="utf-8")
    log(f"trama-puntos.svg  ({len(svg)} bytes, antes 137 KB)")

    # fondo de portada 9:16: isotipo a sangre + trama
    iso = (RAIZ / "logo" / "iavanza-isotipo.svg").read_text(encoding="utf-8")
    dpath = re.search(r'<path d="([^"]+)"', iso).group(1)
    W, H = 1080, 1920
    fondo = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- GENERADO por build.py — fondo de portada 9:16: isotipo a sangre + trama de puntos. -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>IAvanza — fondo isotipo 9:16</title>
<defs>
  <pattern id="pts" width="{px/4:.2f}" height="{py/4:.2f}" patternUnits="userSpaceOnUse">
    <circle cx="{px/8:.2f}" cy="{py/8:.2f}" r="{d/8:.2f}" fill="{PRIM['blanco']}" fill-opacity=".22"/>
  </pattern>
</defs>
<rect width="{W}" height="{H}" fill="{ROLE['primario']}"/>
<!-- el isotipo va en blanco tenue, como el rayo del resto del sistema. Antes iba en dos
     tonos de azul, uno sobre otro: 1,15:1, invisible. Los dos azules de la marca sirven
     para poner una forma AL LADO de otra, no una ENCIMA de otra. -->
<g transform="translate(-160 620) scale(16.5)" opacity=".085">
  <path d="{dpath}" fill="{PRIM['blanco']}" fill-rule="evenodd"/>
</g>
<rect x="{W*0.55:.0f}" y="0" width="{W*0.45:.0f}" height="{H*0.28:.0f}" fill="url(#pts)"/>
</svg>
'''
    (RAIZ / "patrones" / "fondo-isotipo-9x16.svg").write_text(fondo, encoding="utf-8")
    rsvg(RAIZ / "patrones" / "fondo-isotipo-9x16.svg", RAIZ / "patrones" / "fondo-isotipo-9x16.png")
    log("fondo-isotipo-9x16.svg + .png  (1080×1920)")


# ────────────────────────────────────────── componentes con texto EDITABLE
# ──────────────────────────────────────────────────────────── set de iconos
# Trazo, caja 100×100, dibujo entre 10 y 90. El grosor sale de tokens.json.
ICONOS = {
 "fecha":       ('<rect x="12" y="24" width="76" height="64" rx="10"/><path d="M12 44h76"/>'
                 '<path d="M32 12v18M68 12v18"/>'
                 '<path d="M28 58h6M47 58h6M66 58h6M28 74h6M47 74h6M66 74h6"/>'),
 "hora":        '<circle cx="50" cy="50" r="38"/><path d="M50 26v26l17 12"/>',
 "modalidad":   ('<rect x="14" y="18" width="72" height="52" rx="8"/>'
                 '<path d="M43 34l18 10-18 10z"/><path d="M10 84h80"/>'),
 "lugar":       ('<path d="M50 90S18 62 18 42a32 32 0 0 1 64 0c0 20-32 48-32 48z"/>'
                 '<circle cx="50" cy="41" r="12"/>'),
 "presencial":  ('<path d="M16 88V26l28-14 28 14v62"/><path d="M12 88h76"/>'
                 '<path d="M34 44h8M58 44h8M34 62h8M58 62h8"/>'),
 "virtual":     ('<circle cx="50" cy="50" r="37"/><ellipse cx="50" cy="50" rx="16" ry="37"/>'
                 '<path d="M13 50h74"/>'),
 "personas":    ('<circle cx="27" cy="28" r="10.5"/><path d="M10 84C10 62 17 50 27 50s17 12 17 34"/>'
                 '<circle cx="73" cy="28" r="10.5"/><path d="M56 84C56 62 63 50 73 50s17 12 17 34"/>'),
 "ponente":     ('<rect x="38" y="10" width="24" height="42" rx="12"/>'
                 '<path d="M24 46a26 26 0 0 0 52 0"/><path d="M50 72v16"/><path d="M34 88h32"/>'),
 "cupo":        ('<rect x="14" y="24" width="72" height="60" rx="10"/><path d="M14 42h72"/>'
                 '<path d="M32 60h12M56 60h12"/>'),
 "gratis":      ('<path d="M52 12H22a10 10 0 0 0-10 10v30l38 38 38-38z"/><circle cx="33" cy="35" r="7"/>'),
 "enlace":      ('<path d="M42 58a18 18 0 0 0 26 0l14-14a18 18 0 1 0-26-26l-7 7"/>'
                 '<path d="M58 42a18 18 0 0 0-26 0L18 56a18 18 0 1 0 26 26l7-7"/>'),
 "correo":      ('<rect x="10" y="24" width="80" height="54" rx="8"/><path d="M12 30l38 26 38-26"/>'),
 "chat":        ('<path d="M88 50c0 19-17 34-38 34-5 0-10-1-14-2l-20 8 6-17c-6-6-10-14-10-23 0-19 17-34 38-34s38 15 38 34z"/>'
                 '<path d="M36 44h28M36 58h18"/>'),
 "certificado": ('<circle cx="50" cy="33" r="21.5"/>'
                 '<path d="M36 52L28 88l22-12 22 12-8-36"/>'),
 "en-vivo":     ('<circle cx="50" cy="50" r="10" fill="currentColor" stroke="none"/>'
                 '<path d="M30 33a26 26 0 0 0 0 34M70 33a26 26 0 0 1 0 34"/>'
                 '<path d="M21 21a44 44 0 0 0 0 58M79 21a44 44 0 0 1 0 58"/>'),
 "duracion":    ('<circle cx="50" cy="56" r="32"/><path d="M50 38v18h14"/>'
                 '<path d="M38 10h24"/><path d="M50 10v14"/>'),
 "nivel":       '<path d="M18 88V62M40 88V44M62 88V28M84 88V12"/>',
 "descarga":    ('<path d="M50 12v50"/><path d="M30 44l20 20 20-20"/>'
                 '<path d="M14 74v8a6 6 0 0 0 6 6h60a6 6 0 0 0 6-6v-8"/>'),
 "check":       '<circle cx="50" cy="50" r="38"/><path d="M32 51l13 13 24-27"/>',
 "flecha":      '<path d="M14 50h68"/><path d="M60 28l22 22-22 22"/>',
 "inscripcion": ('<path d="M20 12h44l18 18v54a6 6 0 0 1-6 6H20a6 6 0 0 1-6-6V18a6 6 0 0 1 6-6z"/>'
                 '<path d="M62 12v20h20"/><path d="M30 56l10 10 22-24"/>'),

 # ── canales ── Los cuatro primeros son MARCA AJENA. Van dibujados con nuestra regla de
 # trazo para que la fila de iconos de un pie de pieza no mezcle estilos, y eso vale para
 # una firma o un flyer. Donde la plataforma exija su glifo oficial (una insignia
 # «Síguenos en LinkedIn», un botón de la propia plataforma), va el glifo oficial, no éste.
 "whatsapp":    ('<path d="M88 48c0 20-17 36-38 36-6 0-12-1-17-4l-19 6 6-18c-5-6-8-13-8-20 '
                 '0-20 17-36 38-36s38 16 38 36z"/>'
                 '<path d="M39 36c-2 0-4 2-4 5 0 12 11 23 23 23 3 0 5-2 5-4 0-2-1-3-3-4l-5-2'
                 'c-2-1-3 0-4 1l-2 2c-4-2-7-5-9-9l2-2c1-1 2-2 1-4l-2-5c-1-1-2-1-2-1z"/>'),
 "linkedin":    ('<rect x="14" y="14" width="72" height="72" rx="14"/>'
                 '<circle cx="34" cy="34" r="4" fill="currentColor" stroke="none"/>'
                 '<path d="M34 46v26"/><path d="M52 72V46"/>'
                 '<path d="M52 57c0-8 18-9 18 3v12"/>'),
 "instagram":   ('<rect x="14" y="14" width="72" height="72" rx="20"/>'
                 '<circle cx="50" cy="50" r="17"/>'
                 '<circle cx="69" cy="31" r="4" fill="currentColor" stroke="none"/>'),
 "youtube":     ('<rect x="10" y="24" width="80" height="52" rx="14"/>'
                 '<path d="M44 38l22 12-22 12z"/>'),
 "web":         ('<rect x="12" y="20" width="76" height="60" rx="10"/><path d="M12 38h76"/>'
                 '<circle cx="25" cy="29" r="3.4" fill="currentColor" stroke="none"/>'
                 '<circle cx="38" cy="29" r="3.4" fill="currentColor" stroke="none"/>'
                 '<path d="M30 58h40"/>'),
 "telefono":    ('<rect x="30" y="10" width="40" height="80" rx="10"/><path d="M43 21h14"/>'
                 '<circle cx="50" cy="78" r="3.6" fill="currentColor" stroke="none"/>'),

 # ── lo que IAvanza enseña ──
 "ia":          ('<rect x="26" y="26" width="48" height="48" rx="8"/>'
                 '<rect x="41" y="41" width="18" height="18" rx="4"/>'
                 '<path d="M38 26V14M50 26V14M62 26V14M38 74v12M50 74v12M62 74v12"/>'
                 '<path d="M26 38H14M26 50H14M26 62H14M74 38h12M74 50h12M74 62h12"/>'),
 "datos":       ('<path d="M16 14v70h72"/><path d="M28 68l16-18 14 11 26-30"/>'
                 '<circle cx="84" cy="31" r="4" fill="currentColor" stroke="none"/>'),
 "automatizar": ('<path d="M22 50a28 28 0 0 1 46-21"/><path d="M56 26l12 3-3 12"/>'
                 '<path d="M78 50a28 28 0 0 1-46 21"/><path d="M44 74l-12-3 3-12"/>'),
 "idea":        ('<path d="M50 12c-14 0-25 11-25 24 0 9 5 14 8 20h34c3-6 8-11 8-20 '
                 '0-13-11-24-25-24z"/><path d="M38 70h24"/><path d="M43 82h14"/>'),
 "objetivo":    ('<circle cx="50" cy="50" r="36"/><circle cx="50" cy="50" r="19"/>'
                 '<circle cx="50" cy="50" r="5" fill="currentColor" stroke="none"/>'),
 "temario":     ('<path d="M30 26h56M30 50h56M30 74h38"/>'
                 '<circle cx="15" cy="26" r="4" fill="currentColor" stroke="none"/>'
                 '<circle cx="15" cy="50" r="4" fill="currentColor" stroke="none"/>'
                 '<circle cx="15" cy="74" r="4" fill="currentColor" stroke="none"/>'),
 "aviso":       ('<path d="M50 15l37 67H13z"/><path d="M50 41v20"/>'
                 '<circle cx="50" cy="72" r="3.6" fill="currentColor" stroke="none"/>'),
 "pregunta":    ('<path d="M88 46c0 19-17 34-38 34-5 0-10-1-14-2l-20 8 6-17c-6-6-10-14-10-23 '
                 '0-19 17-34 38-34s38 15 38 34z"/>'
                 '<path d="M40 38c1-7 6-11 12-11 6 0 11 4 11 10 0 6-6 8-9 11-2 2-2 3-2 5"/>'
                 '<circle cx="52" cy="62" r="3.4" fill="currentColor" stroke="none"/>'),
 "grabacion":   ('<rect x="12" y="30" width="50" height="40" rx="8"/>'
                 '<path d="M62 44l24-13v38L62 56z"/>'),
 "estrella":    '<path d="M50 14l11 22 24 4-17 17 4 24-22-12-22 12 4-24-17-17 24-4z"/>',
 # Tres personas, no dos: `personas` son una pareja y esto es un grupo. Los de los lados
 # van más pequeños y más abajo para que se lean DETRÁS. Todo dentro del área 10-90.
 "comunidad":   ('<circle cx="50" cy="28" r="12"/><path d="M31 84c0-13 8-23 19-23s19 10 19 23"/>'
                 '<circle cx="21" cy="43" r="8.5"/><path d="M14 82c0-9 4-15 11-17"/>'
                 '<circle cx="79" cy="43" r="8.5"/><path d="M86 82c0-9-4-15-11-17"/>'),
}

def gen_iconos():
    titulo("iconografía")
    cfg = TOK["iconografia"]
    out = RAIZ / "iconos"; out.mkdir(exist_ok=True)
    for nombre, cuerpo in ICONOS.items():
        for suf, color in (("", ROLE["primario"]), ("-ink", PRIM["ink"]),
                           ("-blanco", PRIM["blanco"]), ("-velo", PRIM["gris-velo"])):
            svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
                   f'<!-- GENERADO por build.py. Icono «{nombre}». Trazo {cfg["grosor"]} en caja de 100.\n'
                   f'     Es 0.077 × la altura dibujada, la misma regla que los iconos del diseñador. -->\n'
                   f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100" '
                   f'role="img" aria-label="{nombre}">\n<title>{nombre}</title>\n'
                   f'<g fill="none" color="{color}" stroke="{color}" stroke-width="{cfg["grosor"]}" '
                   f'stroke-linecap="{cfg["remates"]}" stroke-linejoin="{cfg["uniones"]}">\n{cuerpo}\n</g>\n</svg>\n')
            (out / f"{nombre}{suf}.svg").write_text(svg, encoding="utf-8")
    log(f"{len(ICONOS)} iconos × 4 colores = {len(ICONOS)*4} SVG en iconos/")

    try:
        from PIL import Image
    except ImportError:
        return
    tmp = RAIZ / "_derivados" / "_ic"; tmp.mkdir(parents=True, exist_ok=True)
    cols, cell = 7, 150
    filas = (len(ICONOS) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * cell, filas * cell), "#FFFFFF")
    # La caja declarada en tokens.json es 10-90. Con trazo centrado, la TINTA puede llegar
    # a medio trazo más: 6.9-93.1. Se mide aquí, sobre el mismo render que arma la hoja de
    # contacto, porque un icono que se sale se ve más grande que sus vecinos en la misma fila
    # y eso no se nota mirándolo solo. Así se pillaron cinco: en-vivo llegaba a 3 y a 96,8.
    ESC = 4                                  # 4 px por unidad: suficiente para medir el filo
    lim = cfg["area_dibujo"]
    dentro = (lim[0] - cfg["grosor"] / 2 - 0.6, lim[1] + cfg["grosor"] / 2 + 0.6)
    fuera = []
    for i, nombre in enumerate(ICONOS):
        o = tmp / f"{nombre}.png"; rsvg(out / f"{nombre}.svg", o, ancho=100 * ESC)
        im = Image.open(o).convert("RGBA")
        alfa = im.split()[3].point(lambda v: 255 if v > 24 else 0)
        caja = alfa.getbbox()
        if caja:
            x0, y0, x1, y1 = (v / ESC for v in caja)
            if min(x0, y0) < dentro[0] or max(x1, y1) > dentro[1]:
                fuera.append(f"{nombre} ({x0:.1f},{y0:.1f})–({x1:.1f},{y1:.1f})")
        im.thumbnail((104, 104), Image.LANCZOS)
        hoja.paste(im, ((i % cols) * cell + 23, (i // cols) * cell + 23), im)
    hoja.save(RAIZ / "iconos" / "_contacto-iconos.png")
    shutil.rmtree(tmp, ignore_errors=True)
    log("iconos/_contacto-iconos.png")
    if fuera:
        log(f"⚠  {len(fuera)} iconos se salen de la caja {dentro[0]:.1f}–{dentro[1]:.1f}:")
        for f in fuera:
            log(f"     {f}")
    else:
        log(f"caja de dibujo: los {len(ICONOS)} caben en {dentro[0]:.1f}–{dentro[1]:.1f} ✓")


def gen_componentes():
    """Píldoras y banners re-tipografiados en Archivo y convertidos a trazo.
    Los originales del diseñador (en Acumin) se conservan en _derivados/originales-acumin/."""
    titulo("componentes")
    from piezas import Pildora, Banner, envolver
    out = RAIZ / "componentes"

    # los del .ai, en Acumin, se apartan: son referencia, no producción
    viejos = RAIZ / "_derivados" / "originales-acumin"; viejos.mkdir(parents=True, exist_ok=True)
    for f in list(out.glob("*.svg")):
        if ".editable" in f.name or "-acumin" in f.name:
            f.unlink(missing_ok=True); continue
        destino = viejos / f.name
        if not destino.exists():
            shutil.move(str(f), str(destino))
    n = 0
    for f in viejos.glob("*.svg"):
        n += 1
    log(f"originales en Acumin apartados en _derivados/originales-acumin/ ({n})")

    # --- píldoras con el dato real ---
    cont = {k: v for k, v in TOK["componentes"]["pildora"]["contenido"].items() if not k.startswith("_")}
    for clave, cfg in cont.items():
        for suf, ci, ct in (("", ROLE["primario"], ROLE["texto"]),
                            ("-blanco", PRIM["blanco"], PRIM["blanco"]),
                            ("-velo", PRIM["gris-velo"], PRIM["gris-velo"])):
            pil = Pildora(cfg["icono"], cfg["lineas"])
            g, w = pil.svg(0, 0, 100, ci, ct)
            cab = (f'<!-- GENERADO por build.py — píldora «{clave}».\n'
                   f'     Texto en Archivo convertido a trazo. Para cambiar el dato:\n'
                   f'     edita tokens.json (componentes.pildora.contenido) y corre `python3 build.py componentes`,\n'
                   f'     o genera una suelta desde flyer.py. -->\n')
            (out / f"pildora-{clave}{suf}.svg").write_text(
                envolver(g, w, 100, f"IAvanza — píldora {clave}", cab), encoding="utf-8")
    log(f"{len(cont)} píldoras × 3 variantes (azul · blanco · velo) — incluida MODALIDAD PRESENCIAL")

    # --- banners de expositor ---
    for var in ("claro", "azul"):
        b = Banner("NOMBRE APELLIDO", "Cargo, Empresa", variante=var)
        (out / f"banner-expositor-{var}.svg").write_text(b.svg(), encoding="utf-8")
    log("banner-expositor-claro / -azul  (texto en Archivo, a trazo)")
    log("para uno con nombre real:  python3 flyer.py banner \"BILLY ROMERO\" \"CEO Cenntro Electric\"")


def gen_flyer():
    titulo("flyer de evento 16:9")
    r = subprocess.run([sys.executable, str(RAIZ / "flyer.py"), "--plantilla"],
                       cwd=RAIZ, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines():
        log(l)
    rsvg(RAIZ / "plantillas" / "flyer-evento--plantilla.svg",
         RAIZ / "plantillas" / "_ejemplo-flyer-evento.png", ancho=960)
    log("_ejemplo-flyer-evento.png")


def gen_flyer_vertical():
    """El mismo flyer en los tres lienzos verticales.

    ⚠️ Sus tres formatos se llaman `historia`, `retrato` y `cuadrado`, que NO son los lienzos
    genéricos `historia`/`post-retrato`/`post-cuadrado` de `formatos`: aquélla es una pieza con
    su propia anatomía (panel azul abajo, curva girada un cuarto de vuelta) y éstos son lienzos
    en blanco con sus plantillas `--claro/--azul/--guias`. Conviven a propósito.
    """
    titulo("flyer de evento en vertical (3 lienzos)")
    for fmt in ("historia", "retrato", "cuadrado"):
        r = subprocess.run([sys.executable, str(RAIZ / "flyer_vertical.py"),
                            "--formato", fmt, "--plantilla"],
                           cwd=RAIZ, capture_output=True, text=True)
        for l in (r.stdout + r.stderr).strip().splitlines():
            if l.strip():
                log(l.strip())
        if r.returncode:
            log(f"⚠  falló flyer_vertical.py --formato {fmt}")
            continue
        rsvg(RAIZ / "plantillas" / f"flyer-vertical--{fmt}.svg",
             RAIZ / "plantillas" / f"_ejemplo-flyer-vertical-{fmt}.png", ancho=540)
        log(f"_ejemplo-flyer-vertical-{fmt}.png")


# ───────────────────────────────────────────────────── lockup co-marca
def gen_comarca():
    """Enlata × IAvanza en una sola pieza, igualados por ALTURA DE CAJA ALTA.
    En el lockup de IAvanza la caja alta es 0.7393 del alto total (el isotipo sobresale);
    en el wordmark de Enlata la caja alta ES el alto total. De ahí sale la proporción."""
    titulo("co-marca Enlata × IAvanza")
    cm = TOK["co_marca"]; out = RAIZ / "co-marca"
    CAP_IA = TOK["logo"]["lockup"]["cap_height_x_alto_isotipo"]      # 0.7393

    def med(p):
        vb = re.search(r'viewBox="([\d.\s-]+)"', p.read_text(encoding="utf-8")).group(1).split()
        return float(vb[2]), float(vb[3])

    for tema, ia, en, linea in (("color", "iavanza-lockup.svg", "enlata-wordmark.svg", PRIM["gris-claro"]),
                                ("blanco", "iavanza-lockup-blanco.svg", "enlata-wordmark-tenue.svg", "#FFFFFF")):
        pia, pen = RAIZ / "logo" / ia, out / en
        wia, hia = med(pia); wen, hen = med(pen)

        H_IA = 240.0                       # alto del lockup de IAvanza en la pieza final
        cap  = H_IA * CAP_IA               # la caja alta a la que se igualan los dos
        H_EN = cap                         # en Enlata, caja alta = alto total
        W_IA = H_IA * wia / hia
        W_EN = H_EN * wen / hen

        grosor = cap * cm["separador"]["grosor_x_alto_caja"]
        aire   = cap * cm["separador"]["aire_a_cada_lado_x_alto_caja"]
        W = W_EN + aire * 2 + grosor + W_IA
        base = H_IA                                        # línea base común, abajo
        yen  = base - H_EN                                 # Enlata se alinea abajo
        xsep = W_EN + aire

        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- GENERADO por build.py — lockup co-marca Enlata × IAvanza, variante {tema}.
     Igualados por ALTURA DE CAJA ALTA ({cap:.1f}), no por alto total ni por ancho.
     Orden: Enlata (la fundación) primero, IAvanza (la comunidad) después.
     Separador: {grosor:.1f} de grosor con {aire:.1f} de aire a cada lado.
     ⚠️ Esta regla está DEDUCIDA de piezas anteriores, no la escribió nadie. Ver DECISIONES.md. -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W:.1f} {H_IA:.1f}" width="{W:.1f}" height="{H_IA:.1f}">
<title>Enlata × IAvanza ({tema})</title>
{_inline(pen, f"cm{tema}en-", 0, yen, W_EN)}
<rect x="{xsep:.1f}" y="{base - cap:.1f}" width="{grosor:.1f}" height="{cap:.1f}" fill="{linea}" rx="{grosor/2:.1f}"/>
{_inline(pia, f"cm{tema}ia-", xsep + grosor + aire, 0, W_IA)}
</svg>
'''
        (out / f"lockup-enlata-x-iavanza-{tema}.svg").write_text(svg, encoding="utf-8")
        log(f"lockup-enlata-x-iavanza-{tema}.svg  ({W:.0f}×{H_IA:.0f})")
    rsvg(out / "lockup-enlata-x-iavanza-color.svg", out / "_ejemplo-comarca.png", ancho=900)


# ─────────────────────────────────────────────── plantillas por formato
def _rejilla(v, paso):
    """Baja v hasta la línea de rejilla anterior, para que la trama no parta los puntos."""
    return round(v - (v % paso))


def _inline(ruta: Path, prefijo: str, x=0.0, y=0.0, ancho=None):
    """Incrusta un SVG dentro de otro usando un <svg> ANIDADO: crea su propio viewport,
    respeta el viewBox de origen y recorta lo que sobra. Los ids se renombran con un
    prefijo porque los SVG salidos del PDF repiten glyph-0-0, clip-1, etc."""
    s = ruta.read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([\d.\s-]+)"', s).group(1)
    vx, vy, vw, vh = [float(t) for t in vb.split()]
    cuerpo = s[s.index(">", s.index("<svg")) + 1: s.rindex("</svg>")]
    for pat in ("glyph-", "clip-", "surface", "pts", "fade"):
        cuerpo = cuerpo.replace(f'id="{pat}', f'id="{prefijo}{pat}')
        cuerpo = cuerpo.replace(f'href="#{pat}', f'href="#{prefijo}{pat}')
        cuerpo = cuerpo.replace(f'url(#{pat}', f'url(#{prefijo}{pat}')
    ancho = ancho or vw
    alto = ancho * vh / vw
    return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{ancho:.1f}" height="{alto:.1f}" '
            f'viewBox="{vb}" overflow="hidden">{cuerpo}</svg>')

def gen_plantillas():
    titulo("plantillas por formato")
    out = RAIZ / "plantillas"; out.mkdir(exist_ok=True)
    fmts = {k: v for k, v in TOK["formatos"].items() if not k.startswith("_")}
    # los formatos con generador propio no llevan plantilla genérica: la haría peor que su script
    for nombre, f in list(fmts.items()):
        if not f.get("generador"):
            continue
        del fmts[nombre]
        for sufijo in ("--claro.svg", "--azul.svg", "--guias.svg"):
            viejo = out / f"{nombre}{sufijo}"
            if viejo.exists():
                viejo.unlink()          # sobra: es de una versión anterior del build
                log(f"quito {viejo.name} (lo hace {f['generador']}, no la plantilla genérica)")
        log(f"{nombre}  → lo genera {f['generador']}")
    lock_c = RAIZ / "logo" / "iavanza-lockup.svg"
    lock_b = RAIZ / "logo" / "iavanza-lockup-blanco.svg"
    vb = re.search(r'viewBox="([\d.\s-]+)"', lock_c.read_text(encoding="utf-8")).group(1).split()
    lw, lh = float(vb[2]), float(vb[3])

    for nombre, f in fmts.items():
        W, H, mx, my = f["w"], f["h"], f["margen_x"], f["margen_y"]
        law = f["logo_ancho"]; lah = law * lh / lw
        pos = f["logo_pos"]
        arriba = f.get("seguro_arriba", 0)

        if pos == "abajo-izquierda":
            lgx, lgy = mx, H - my - lah
            tx, ty = mx, my + H * 0.11
        elif pos == "arriba-centro":
            lgx, lgy = (W - law) / 2, (arriba - lah) / 2
            tx, ty = mx, arriba + H * 0.10
        else:                                    # izquierda-centro (lienzos apaisados)
            lgx, lgy = mx, (H - lah) / 2
            tx, ty = mx + law + W * 0.045, H * 0.48

        tam = round(W * (0.085 if H >= W else 0.055), 1)

        for tema, bg, fg, sub, lock in (("claro", PRIM["blanco"], PRIM["ink"], PRIM["slate"], lock_c),
                                        ("azul",  ROLE["primario"], PRIM["blanco"], PRIM["gris-velo"], lock_b)):
            pcol = PRIM["blanco"] if tema == "azul" else ROLE["primario"]
            pop  = .22 if tema == "azul" else .14
            svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- GENERADO por build.py — plantilla «{nombre}» ({W}x{H}), tema {tema}.
     {f["uso"]}
     Para usarla: abre este archivo en un editor de texto y cambia el TITULO y la
     bajada de las dos ultimas lineas. Necesita Archivo instalada (fuentes/LEEME.md);
     si no la tienes, cae en Helvetica, que se le parece bastante. -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>IAvanza — {nombre} ({tema})</title>
<defs>
  <pattern id="pt-{nombre}-{tema}" width="{W*0.055:.1f}" height="{W*0.062:.1f}" patternUnits="userSpaceOnUse">
    <circle cx="{W*0.0275:.1f}" cy="{W*0.031:.1f}" r="{W*0.0098:.1f}" fill="{pcol}" fill-opacity="{pop}"/>
  </pattern>
</defs>
<rect width="{W}" height="{H}" fill="{bg}"/>
<!-- los bordes de dentro, alineados al paso de la rejilla: la trama arranca en el (0,0) del
     lienzo y si un borde cae dentro de un círculo se ven medias lunas (regla «trama») -->
<rect x="{_rejilla(W*0.62, W*0.055)}" y="0" width="{W-_rejilla(W*0.62, W*0.055)}" height="{_rejilla(min(H*0.30, W*0.30), W*0.062)}" fill="url(#pt-{nombre}-{tema})"/>

{_inline(lock, f"{nombre}{tema}-", lgx, lgy, law)}

<!-- ↓↓↓ edita estas dos líneas ↓↓↓ -->
<text x="{tx:.0f}" y="{ty:.0f}" font-family="Archivo, 'Helvetica Neue', Arial, sans-serif"
      font-weight="800" font-size="{tam}" fill="{fg}">TÍTULO AQUÍ</text>
<text x="{tx:.0f}" y="{ty + tam*0.95:.0f}" font-family="Archivo, 'Helvetica Neue', Arial, sans-serif"
      font-weight="400" font-size="{tam*0.42:.1f}" fill="{sub}">Una línea de bajada, corta.</text>
</svg>
'''
            (out / f"{nombre}--{tema}.svg").write_text(svg, encoding="utf-8")

        seg = ""
        if arriba:
            seg = (f'<rect x="0" y="0" width="{W}" height="{arriba}" fill="#E5004D" opacity=".10"/>'
                   f'<rect x="0" y="{H-f["seguro_abajo"]}" width="{W}" height="{f["seguro_abajo"]}" fill="#E5004D" opacity=".10"/>')
        guias = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Guias de «{nombre}»: margenes, caja del logo y zonas seguras. NO es para publicar. -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>IAvanza — guías {nombre}</title>
<rect width="{W}" height="{H}" fill="{PRIM["gris-claro"]}"/>
{seg}
<rect x="{mx}" y="{my}" width="{W-2*mx}" height="{H-2*my}" fill="none" stroke="#E5004D" stroke-width="2" stroke-dasharray="12 10"/>
<rect x="{lgx:.1f}" y="{lgy:.1f}" width="{law}" height="{lah:.1f}" fill="{ROLE["primario"]}" opacity=".28"/>
<circle cx="{tx:.0f}" cy="{ty:.0f}" r="7" fill="#E5004D"/>
<text x="{mx}" y="{max(24, my-14)}" font-family="Archivo, Arial" font-size="{max(16, W*0.017):.0f}" fill="#E5004D">{nombre} · {W}×{H} · margen {mx}/{my} · logo {law}px {pos} · el punto es la línea base del título</text>
</svg>
'''
        (out / f"{nombre}--guias.svg").write_text(guias, encoding="utf-8")
        log(f"{nombre}  {W}×{H}  (claro · azul · guías)")

    for n in ("post-cuadrado", "post-retrato", "historia", "portada-linkedin"):
        rsvg(out / f"{n}--azul.svg", out / f"_ejemplo-{n}.png", ancho=560)
    log("_ejemplo-*.png (4 previsualizaciones)")


# ───────────────────────────────────────────────────────── overlays para vídeo
def gen_overlays():
    """Compone los PNG rasterizando primero cada SVG y pegando con Pillow.
    (Inyectar el SVG del lockup dentro de otro SVG rompe el XML: el lockup trae
     su propio prólogo <?xml?> y <defs> con glifos.)"""
    titulo("overlays de vídeo 1080×1920")
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        log("⚠  falta Pillow:  pip3 install pillow"); return
    out = RAIZ / "overlays"; out.mkdir(exist_ok=True)
    W, H = TOK["video"]["lienzo_vertical"]
    top  = TOK["video"]["zona_segura_arriba_px"]
    tmp  = RAIZ / "_derivados" / "_tmp"; tmp.mkdir(parents=True, exist_ok=True)

    def lockup_png(ancho, blanco=True):
        src = RAIZ / "logo" / ("iavanza-lockup-blanco.svg" if blanco else "iavanza-lockup.svg")
        dst = tmp / f"lockup-{'b' if blanco else 'c'}-{ancho}.png"
        rsvg(src, dst, ancho=ancho)
        return Image.open(dst).convert("RGBA")

    lk = lockup_png(int(W * 0.42))
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # ⚠️ Esto centraba la marca de agua DENTRO de los `top` px, leyendo el número como «la zona
    # donde se puede poner algo». Es al revés: es la banda que la interfaz TAPA (ver
    # tokens.zona_segura), así que la marca de agua quedaba debajo del avatar y el nombre de la
    # cuenta. Mismo error que había en postevento.py, cazado el 7-ago-2026. Va justo DEBAJO.
    aire = 26
    wm.alpha_composite(lk, ((W - lk.width) // 2, top + aire))
    wm.save(out / "watermark-1080x1920.png")
    log(f"watermark-1080x1920.png  (lockup blanco {lk.width}×{lk.height}, "
        f"a {top + aire} px del borde: justo debajo de la banda que tapa la interfaz)")

    ec = Image.new("RGBA", (W, H), ROLE["primario"])
    lk = lockup_png(int(W * 0.62))
    ec.alpha_composite(lk, ((W - lk.width) // 2, int(H * 0.40)))
    d = ImageDraw.Draw(ec)
    ry = int(H * 0.53)
    d.rectangle([int(W * 0.19), ry, int(W * 0.81), ry + 4], fill=(255, 255, 255, 140))
    cta = TOK["video"]["endcard_cta"]
    ttf = RAIZ / "fuentes" / "Archivo-ExtraBold.ttf"
    if ttf.exists():
        fnt = ImageFont.truetype(str(ttf), 54)
        bb = d.textbbox((0, 0), cta, font=fnt)
        d.text(((W - (bb[2] - bb[0])) // 2, int(H * 0.575)), cta, font=fnt, fill="#FFFFFF")
    ec.convert("RGB").save(out / "endcard-1080x1920.png")
    log(f"endcard-1080x1920.png  (fondo {ROLE['primario']}, CTA «{cta}»)")
    shutil.rmtree(tmp, ignore_errors=True)


# ───────────────────────────────────────────────────────────────── auditoría
# ─────────────────────────────────────────────── sello y prueba de regresión
SELLO = RAIZ / "tokens" / "_sello.json"

# Estas cuatro salidas NO son deterministas: el PDF y el .pptx llevan la fecha de creación
# dentro, así que su hash cambia en cada corrida aunque el contenido sea idéntico. Medido el
# 7-ago-2026: de 503 ficheros de producción, repetir el build sólo mueve estos cuatro.
NO_SE_SELLAN = (".pdf", ".pptx")
SE_SELLAN = (".svg", ".png", ".css", ".yaml", ".txt", ".html", ".json")


def _sellables():
    """Las piezas de producción, en orden. Ni fuentes originales, ni derivados, ni _salida."""
    import hashlib
    fuera = {"_fuente", "_derivados", "_salida", "__pycache__"}
    for f in sorted(RAIZ.rglob("*")):
        if not f.is_file() or fuera & set(f.relative_to(RAIZ).parts):
            continue
        if f.suffix.lower() in NO_SE_SELLAN or f.suffix.lower() not in SE_SELLAN:
            continue
        if f.name.startswith("_sello"):
            continue
        if f.name.endswith(".local.json"):
            # Ficheros de una sola máquina (contacto.local.json). Si entraran, el sello
            # cambiaría de un ordenador a otro y dejaría de servir para comparar.
            continue
        yield f.relative_to(RAIZ).as_posix(), hashlib.sha256(f.read_bytes()).hexdigest()


def sello(construir=True):
    """Graba el hash de cada pieza. Se hace ANTES de tocar algo, para saber después qué se movió.

    ⚠️ CONSTRUYE PRIMERO, y no es opcional por capricho. El 7-ago-2026 sellé sin construir
    después de haber editado `correo.py`: el sello guardó la previsualización que había hecho
    el código VIEJO, y al día siguiente la primera regeneración honesta apareció como «1
    fichero cambiado» sin que nadie hubiera cambiado nada. Un sello de una salida rancia miente
    en la dirección peor: inventa un cambio y te hace buscar una causa que no existe.
    `--rapido` lo salta, y sólo vale si acabas de correr el build tú mismo.
    """
    import datetime
    if construir:
        titulo("build completo antes de sellar")
        for nombre in POR_DEFECTO:
            PASOS[nombre]()
    titulo("sello del sistema")
    h = dict(_sellables())
    SELLO.write_text(json.dumps(
        {"_nota": ("Hash de cada pieza de producción. `python3 build.py regresion` compara el "
                   "estado actual contra esto y dice exactamente qué cambió. Se regraba con "
                   "`python3 build.py sello`. Los PDF y el .pptx no entran: llevan fecha dentro."),
         "sellado": datetime.datetime.now().isoformat(timespec="seconds"),
         "piezas": len(h), "hashes": h}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log(f"{len(h)} piezas selladas en {SELLO.relative_to(RAIZ)}")
    log("ahora cambia lo que quieras, corre `python3 build.py` y luego `python3 build.py regresion`")


def regresion():
    """Compara el estado actual contra el sello. Es la prueba de que un cambio no tocó de más.

    No regenera nada: sólo mide. El uso es en tres pasos —`sello`, el cambio + `build.py`,
    `regresion`—, y lo que devuelve es el radio de impacto real del cambio, pieza por pieza.
    Sin esto, cambiar un token y correr el build deja 500 ficheros nuevos sin saber cuáles se
    movieron: es el mismo problema que el lote que revienta a la mitad, pero al revés.
    """
    titulo("prueba de regresión — ¿qué se movió desde el sello?")
    if not SELLO.exists():
        log("no hay sello todavía. Haz `python3 build.py sello` con el sistema como quieras")
        log("dejarlo, y a partir de ahí esto te dice qué cambia cada vez.")
        return 0
    viejo = json.loads(SELLO.read_text(encoding="utf-8"))
    antes, ahora = viejo["hashes"], dict(_sellables())
    cambiadas = sorted(k for k in antes if k in ahora and antes[k] != ahora[k])
    nuevas = sorted(set(ahora) - set(antes))
    idas = sorted(set(antes) - set(ahora))
    log(f"sello del {viejo.get('sellado', '?')}  ·  {len(antes)} piezas entonces, {len(ahora)} ahora")
    for etiqueta, lista in (("cambiadas", cambiadas), ("nuevas", nuevas), ("desaparecidas", idas)):
        if lista:
            log(f"\n  {len(lista)} {etiqueta}:")
            for k in lista[:40]:
                print(f"       {k}")
            if len(lista) > 40:
                print(f"       … y {len(lista) - 40} más")
    total = len(cambiadas) + len(nuevas) + len(idas)
    if not total:
        log("✓ ni un byte distinto: el sistema sale igual que cuando se selló")
    else:
        log(f"\n  {total} diferencia(s). Si son las que esperabas, resella con "
            f"`python3 build.py sello`.")
    return total


def verificar():
    titulo("auditoría — ¿hay algún color fuera de la paleta?")
    permitidos = set()
    for v in PRIM.values(): permitidos.add(v.upper())
    for v in COMU.values(): permitidos.add(v["hex"].upper())
    for v in DIVI.values(): permitidos.add(v["hex"].upper())
    for k, v in TOK["color"]["co-marca-enlata"].items():
        if not k.startswith("_"): permitidos.add(v["hex"].upper())
    for v in COMU.values():
        if v.get("sobre_oscuro"): permitidos.add(v["sobre_oscuro"].upper())
    permitidos |= {"#FFFFFF", "#000000"}
    tolerados = {k.upper(): v for k, v in TOK["color"]["tolerados"].items() if k.startswith("#")}
    permitidos |= set(tolerados)

    problemas = 0; revisados = 0
    for svg in sorted(RAIZ.rglob("*.svg")):
        if {"_fuente", "_derivados", "_salida"} & set(svg.parts): continue
        revisados += 1
        s = svg.read_text(encoding="utf-8", errors="ignore")
        hexes = {"#" + h.upper() for h in re.findall(r'#([0-9A-Fa-f]{6})\b', s)}
        for pct in re.findall(r'rgb\(([\d.]+)%,\s*([\d.]+)%,\s*([\d.]+)%\)', s):
            hexes.add("#%02X%02X%02X" % tuple(round(float(x) * 255 / 100) for x in pct))
        fuera = sorted(hexes - permitidos)
        if fuera:
            problemas += 1
            print(f"   ✗ {svg.relative_to(RAIZ)}")
            for h in fuera[:6]: print(f"       {h}")
            if len(fuera) > 6: print(f"       … y {len(fuera)-6} más")
    print(f"\n   {revisados} SVG revisados · {problemas} con colores fuera de paleta")
    if tolerados:
        print("   desviaciones toleradas (documentadas en tokens.json → color.tolerados):")
        for h, motivo in tolerados.items():
            print(f"     {h}  {motivo[:88]}")

    faltan = [x for x in ["logo/iavanza-isotipo.svg", "logo/iavanza-lockup.svg",
                          "tokens/tokens.json", "fuentes/Archivo-VF.ttf",
                          "componentes/banner-expositor-claro.svg", "patrones/trama-puntos.svg",
                          "iconos/fecha.svg", "plantillas/flyer-evento--plantilla.svg"]
              if not (RAIZ / x).exists()]
    print(f"   piezas obligatorias que faltan: {faltan if faltan else 'ninguna ✓'}")
    print("\n   decisiones aún abiertas (ver DECISIONES.md):")
    for d in TOK["meta"]["decisiones_pendientes"]:
        print(f"     · {d.split('.')[0]}")


# ─────────────────────────────────── arte retirado que no debe volver a entrar
ARTE_RETIRADO = ("logo-color-t.png", "logo-color.png", "enlata-pill-clean.png",
                 "enlata-pill.png", "enlata-wordmark-color-original.png",
                 "enlata-wordmark-blanco.svg", "enlata-wordmark-indigo.svg")


def retirados():
    """La pastilla índigo de Enlata quedó retirada el 2-ago-2026 y todo el kit
    `logo_enlata/` se trazó de ella. Si alguna de esas rutas reaparece en el código,
    la pieza saldría con el logo viejo y nadie se daría cuenta."""
    titulo("¿ha vuelto a entrar el arte retirado de Enlata?")
    hallado = []
    for py in sorted(RAIZ.glob("*.py")):
        dentro = False          # las propias listas de exclusión no cuentan como uso
        for i, linea in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
            if "RETIRADO" in linea and "(" in linea:
                dentro = True
                continue
            if dentro:
                if ")" in linea:
                    dentro = False
                continue
            if linea.lstrip().startswith("#"):
                continue
            for nombre in ARTE_RETIRADO:
                if nombre in linea:
                    hallado.append(f"{py.name}:{i}  {nombre}")
    if hallado:
        for h in hallado:
            log(f"⚠  {h}")
        log("La construcción vigente es la PLANA: co-marca/enlata-wordmark.svg")
    else:
        log("no · ninguna pieza usa la pastilla retirada ✓")
    return hallado


# ────────────────────────────────── auditoría de buen uso de marca
def auditar():
    """Reglas duras siempre; revisión visual con el modelo pequeño si hay con qué."""
    titulo("auditoría de buen uso de marca")
    import auditoria
    piezas = auditoria.todas()
    auditoria.revisar(piezas, "pieza del sistema de diseño de IAvanza")


# ───────────────────────────────────────────────────────────── hoja de contacto
def contacto():
    titulo("hoja de contacto")
    try:
        from PIL import Image
    except ImportError:
        log("⚠  falta Pillow"); return
    piezas = sorted(list((RAIZ / "componentes").glob("*.svg")) +
                    list((RAIZ / "logo").glob("*.svg")) +
                    list((RAIZ / "patrones").glob("*.svg")))
    tmp = RAIZ / "_derivados" / "_contacto"; tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for pz in piezas:
        o = tmp / (pz.stem + ".png")
        try: rsvg(pz, o, ancho=460); ims.append((pz.stem, Image.open(o).convert("RGBA")))
        except Exception: pass
    if not ims: return
    cols, cw, ch = 3, 480, 300
    filas = (len(ims) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * cw, filas * ch), "#FFFFFF")
    for i, (n, im) in enumerate(ims):
        im.thumbnail((cw - 40, ch - 60))
        hoja.paste(im, ((i % cols) * cw + (cw - im.width) // 2,
                        (i // cols) * ch + (ch - im.height) // 2), im)
    hoja.save(RAIZ / "_derivados" / "hoja-de-contacto.png")
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"hoja-de-contacto.png  ({len(ims)} piezas)")


# ──────────────────────────────────────────── certificado y kit de webinar
def gen_certificado():
    titulo("certificado de participación (muestra)")
    r = subprocess.run([sys.executable, str(RAIZ / "certificado.py"),
                        "--nombre", "NOMBRE APELLIDO APELLIDO",
                        "--evento", "Nombre del evento, que puede ser largo y ocupar dos líneas",
                        "--fecha", "6 de agosto de 2026", "--horas", "2", "--modalidad", "online",
                        "--firma", "Piero Gómez|Director Ejecutivo, Fundación Enlata",
                        "--firma", "Nombre Apellido|Cargo, Empresa",
                        "--qr", "https://chat.whatsapp.com/iavanza",
                        "--salida", "plantillas/certificado", "--pdf"],
                       cwd=RAIZ, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines():
        log(l.strip())
    log("para el lote real:  python3 certificado.py --lote asistentes.csv --evento \"…\" --pdf --unido")


def gen_zoom():
    titulo("kit de webinar (Zoom / Meet / Teams)")
    for paso in ("fondos", "laminas", "overlay"):
        r = subprocess.run([sys.executable, str(RAIZ / "zoom.py"), paso],
                           cwd=RAIZ, capture_output=True, text=True)
        for l in r.stdout.strip().splitlines():
            if l.strip().startswith("✓"): log(l.strip())
        if r.returncode:
            log(f"⚠  falló «{paso}»: {r.stderr.strip()[:200]}")


# ──────────────────────────────────────── carrusel y presentación (desde guion)
def gen_carrusel():
    titulo("carrusel 1080×1350 (ejemplo)")
    r = subprocess.run([sys.executable, str(RAIZ / "carrusel.py"), "--plantilla"],
                       cwd=RAIZ, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines():
        log(l.strip())


def gen_presentacion():
    titulo("presentación 16:9")
    for args in (["pptx"], ["deck", "--plantilla"]):
        r = subprocess.run([sys.executable, str(RAIZ / "presentacion.py"), *args],
                           cwd=RAIZ, capture_output=True, text=True)
        for l in (r.stdout + r.stderr).strip().splitlines():
            if l.strip():
                log(l.strip())
        if r.returncode:
            log(f"⚠  falló «presentacion.py {' '.join(args)}»")


# ────────────────────────────────────────────────── recap de post-evento
def gen_postevento():
    titulo("pieza de post-evento (ejemplo)")
    r = subprocess.run([sys.executable, str(RAIZ / "postevento.py"), "--plantilla"],
                       cwd=RAIZ, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines():
        if l.strip():
            log(l.strip())
    if r.returncode:
        log("⚠  falló postevento.py")


# ─────────────────────────────────────────────────────── firma de correo
def gen_firma():
    titulo("firma de correo (marca Enlata)")
    r = subprocess.run([sys.executable, str(RAIZ / "firma.py")],
                       cwd=RAIZ, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines():
        if l.strip():
            log(l.strip())
    if r.returncode:
        log("⚠  falló firma.py")


# ────────────────────────────────────────────── página visual de referencia
def gen_pagina():
    titulo("página visual de referencia")

    def swatch(hexv, nombre, nota=""):
        claro = int(hexv[1:3], 16) * 0.299 + int(hexv[3:5], 16) * 0.587 + int(hexv[5:7], 16) * 0.114 > 150
        return (f'<div class="sw"><div class="chip" style="background:{hexv};color:{"#353535" if claro else "#fff"}">'
                f'{hexv}</div><b>{nombre}</b><span>{nota}</span></div>')

    roles = "".join(swatch(PRIM[v["ref"]], k, v["uso"]) for k, v in ROLES.items())
    comus = "".join(swatch(v["hex"], v["nombre"],
                           (f'sobre oscuro → {v["sobre_oscuro"]}' if v.get("sobre_oscuro")
                            else f'{v["contraste_sobre_ink"]}:1 sobre ink'))
                    for v in COMU.values())
    enla = "".join(swatch(v["hex"], f"Enlata {k}") for k, v in TOK["color"]["co-marca-enlata"].items()
                   if not k.startswith("_"))

    def galeria(carpeta, patron="*.svg", fondo="#fff", excluir=()):
        d = RAIZ / carpeta
        items = sorted(p for p in d.glob(patron) if not any(x in p.name for x in excluir))
        return "".join(f'<figure style="background:{fondo}"><img src="{carpeta}/{p.name}" alt="{p.stem}">'
                       f'<figcaption>{p.name}</figcaption></figure>' for p in items)

    acc = "".join(f'<tr><td><code>{p["frente"]}</code></td><td><code>{p["fondo"]}</code></td>'
                  f'<td style="background:{p["fondo"]};color:{p["frente"]};font-weight:700">Aa texto</td>'
                  f'<td><b>{p["ratio"]}:1</b></td><td>{p["veredicto"]}</td></tr>'
                  for p in TOK["accesibilidad"]["pares"])

    tipos = "".join(
        f'<div class="tipo"><span style="font-family:Archivo;font-weight:{f["ejes"].get("wght",400)};'
        f'font-stretch:{f["ejes"].get("wdth",100)}%;font-size:38px">IAvanza ejecuta</span>'
        f'<code>{k} · {f["familia"]} · ' + " · ".join(f"{a} {b}" for a, b in f["ejes"].items()) + '</code></div>'
        for k, f in TOK["tipografia"]["familias"].items() if not k.startswith("_"))

    iconos = "".join(f'<img src="iconos/{n}.svg" title="{n}" alt="{n}">' for n in ICONOS)
    # con .get(): un formato al que le falte un campo sale con «—», no tumba el build entero
    tabla_fmt = "".join(
        f'<tr><td><b>{k}</b></td><td>{v.get("w","—")}×{v.get("h","—")}</td>'
        f'<td>{v.get("margen_x","—")}/{v.get("margen_y","—")}</td>'
        f'<td>{v.get("logo_ancho","—")} px</td><td>{v.get("logo_pos","—")}</td>'
        f'<td>{v.get("uso","")}</td></tr>'
        for k, v in TOK["formatos"].items() if not k.startswith("_"))
    pend = "".join(f"<li>{d}</li>" for d in TOK["meta"]["decisiones_pendientes"])
    cerr = "".join(f"<li>{d}</li>" for d in TOK["meta"].get("decisiones_cerradas", []))

    html = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sistema de diseño IAvanza v{TOK["meta"]["version"]}</title>
<style>
@font-face{{font-family:Archivo;src:url("fuentes/Archivo-VF.ttf");font-weight:100 900;font-stretch:62% 125%}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Archivo,system-ui,sans-serif;color:{PRIM["ink"]};background:#fff;line-height:1.5}}
header{{background:{ROLE["primario"]};color:#fff;padding:56px 40px}}
header h1{{margin:0;font-size:44px;font-weight:800;font-stretch:112.5%}}
header p{{margin:8px 0 0;opacity:.85}}
main{{max-width:1180px;margin:0 auto;padding:40px}}
h2{{font-size:26px;font-weight:800;margin:56px 0 6px;border-bottom:3px solid {ROLE["primario"]};display:inline-block;padding-bottom:4px}}
.nota{{color:{PRIM["slate"]};font-size:14px;margin:6px 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}}
.sw .chip{{height:76px;border-radius:10px;display:flex;align-items:flex-end;padding:8px;
  font:600 13px/1 ui-monospace,monospace;border:1px solid rgba(0,0,0,.08)}}
.sw b{{display:block;margin-top:8px;font-size:14px}}
.sw span{{display:block;font-size:12px;color:{PRIM["slate"]}}}
figure{{margin:0;border:1px solid {PRIM["gris-claro"]};border-radius:10px;padding:16px;text-align:center}}
figure img{{max-width:100%;height:86px;object-fit:contain}}
figcaption{{font-size:11px;color:{PRIM["slate"]};margin-top:10px;word-break:break-all}}
table{{width:100%;border-collapse:collapse;font-size:14px}}
td,th{{padding:8px 10px;border-bottom:1px solid {PRIM["gris-claro"]};text-align:left}}
code{{font:12px/1 ui-monospace,monospace;background:{PRIM["gris-claro"]};padding:2px 6px;border-radius:4px}}
.tipo{{padding:16px 0;border-bottom:1px solid {PRIM["gris-claro"]}}}
.iconos{{display:flex;flex-wrap:wrap;gap:14px}}
.iconos img{{width:64px;height:64px;border:1px solid {PRIM["gris-claro"]};border-radius:10px;padding:6px}}
.tipo code{{display:block;margin-top:6px;background:none;padding:0;color:{PRIM["slate"]}}}
.aviso{{background:#FFF8E1;border-left:5px solid #FB9800;padding:16px 20px;border-radius:0 10px 10px 0;margin:20px 0}}
.aviso b{{display:block;margin-bottom:6px}}
.ok{{background:#EAF6EC;border-left:5px solid #20A03F;padding:16px 20px;border-radius:0 10px 10px 0;margin:20px 0}}
.ok b{{display:block;margin-bottom:6px}}
.oscuro{{background:{PRIM["ink"]}}}
</style></head><body>
<header>
  <h1>Sistema de diseño IAvanza</h1>
  <p>v{TOK["meta"]["version"]} · {TOK["meta"]["actualizado"]} · generado desde <code style="background:rgba(255,255,255,.2);color:#fff">tokens/tokens.json</code></p>
</header>
<main>

<div class="ok"><b>Decisiones cerradas</b><ul>{cerr}</ul></div>
<div class="aviso"><b>Sigue abierto</b><ul>{pend}</ul></div>

<h2>Color · roles</h2>
<p class="nota">Usa estos, no los hex sueltos. Si un rol cambia, cambia en todas partes a la vez.</p>
<div class="grid">{roles}</div>

<h2>Color · comunidades</h2>
<p class="nota">Cuatro no llegan a 3:1 contra el ink y tienen versión aclarada para fondo oscuro.</p>
<div class="grid">{comus}</div>

<h2>Color · co-marca Enlata</h2>
<p class="nota">Verificado contra enlata.do y contra el paquete del diseñador: coinciden exacto.</p>
<div class="grid">{enla}</div>

<h2>Tipografía</h2>
<p class="nota">Una sola familia: Archivo (OFL). El logo ya está hecho con ella.</p>
{tipos}

<h2>Logo</h2>
<div class="grid">{galeria("logo")}</div>

<h2>Comunidades</h2>
<div class="grid">{galeria("logo/comunidades", "lockup-*.svg", excluir=("blanco", "oscuro"))}</div>
<p class="nota">Sobre fondo oscuro:</p>
<div class="grid oscuro" style="padding:14px;border-radius:12px">{galeria("logo/comunidades", "lockup-*-blanco.svg")}</div>

<h2>Componentes</h2>
<div class="grid">{galeria("componentes", "*.svg", excluir=("tenue",))}</div>
<p class="nota">Variantes velo (para poner sobre foto o vídeo):</p>
<div class="grid oscuro" style="padding:14px;border-radius:12px">{galeria("componentes", "*-tenue.svg")}</div>

<h2>Patrones</h2>
<div class="grid">{galeria("patrones")}</div>

<h2>Iconos</h2>
<p class="nota">Trazo {TOK["iconografia"]["grosor"]} en caja de 100 = 0.077 × la altura dibujada, la misma regla que los tres del diseñador. Cada uno viene también en ink, blanco y velo.</p>
<div class="iconos">{iconos}</div>

<h2>Plantillas por formato</h2>
<p class="nota">Cada formato trae tema claro, tema azul y una hoja de guías con márgenes y zonas seguras.</p>
<table><tr><th>Formato</th><th>Lienzo</th><th>Margen</th><th>Logo</th><th>Dónde va el logo</th><th>Para qué</th></tr>{tabla_fmt}</table>
<div class="grid" style="margin-top:18px">{galeria("plantillas", "*--azul.svg")}</div>

<h2>Co-marca Enlata × IAvanza</h2>
<p class="nota">Igualados por altura de caja alta. Enlata primero (la fundación), IAvanza después (la comunidad).</p>
<div class="grid"><figure><img src="co-marca/lockup-enlata-x-iavanza-color.svg" style="height:120px"></figure></div>

<h2>Accesibilidad</h2>
<p class="nota">AA texto normal = 4.5:1 · AA texto grande = 3:1 · AAA = 7:1 · gráfico no textual = 3:1</p>
<table><tr><th>Frente</th><th>Fondo</th><th>Muestra</th><th>Ratio</th><th>Veredicto</th></tr>{acc}</table>

<h2>Cómo se mantiene</h2>
<p class="nota">Edita <code>tokens/tokens.json</code> y corre <code>python3 build.py</code>.
Esta página también se regenera sola. Para auditar: <code>python3 build.py verificar</code>.</p>

</main></body></html>'''
    (RAIZ / "index.html").write_text(html, encoding="utf-8")
    log(f"index.html  ({len(html)//1024} KB) — ábrelo con doble clic")


PASOS = {"tokens": gen_tokens, "fuentes": gen_fuentes, "logo": gen_logo,
         "patrones": gen_patrones, "componentes": gen_componentes, "iconos": gen_iconos,
         "comarca": gen_comarca, "flyer": gen_flyer, "flyer-vertical": gen_flyer_vertical,
         "certificado": gen_certificado, "zoom": gen_zoom,
         "carrusel": gen_carrusel, "presentacion": gen_presentacion,
         "postevento": gen_postevento, "firma": gen_firma, "plantillas": gen_plantillas, "overlays": gen_overlays, "pagina": gen_pagina,
         "verificar": verificar, "retirados": retirados, "auditar": auditar, "contacto": contacto,
         "sello": sello, "regresion": regresion,
         "doctor": lambda: doctor()}

# Los pasos que corre `python3 build.py` sin argumentos, en orden. Vive aquí y no dentro del
# `__main__` porque `sello` también los necesita: sella un árbol recién construido, nunca uno
# que lleva días sin regenerarse.
POR_DEFECTO = ["tokens", "fuentes", "logo", "patrones", "componentes",
               "iconos", "comarca", "plantillas", "flyer", "flyer-vertical",
               "certificado", "zoom", "carrusel", "presentacion", "postevento", "firma",
               "overlays", "pagina", "contacto", "retirados", "verificar", "auditar"]

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--rapido"] or list(POR_DEFECTO)
    if "--rapido" in sys.argv[1:]:
        PASOS["sello"] = lambda: sello(construir=False)
    for a in args:
        if a not in PASOS:
            print(f"paso desconocido: {a}\ndisponibles: {', '.join(PASOS)}"); sys.exit(1)
    # El entorno se comprueba ANTES del primer paso: un build a medias deja la carpeta con
    # 40 SVG buenos y el resto del sistema en la versión anterior, y eso no se ve.
    # `doctor` es el único paso que se salta la comprobación: es el que la explica.
    if args != ["doctor"]:
        exige("rsvg-convert", "fontTools", "PIL")
    for a in args:
        PASOS[a]()
    print("\n✓ listo\n")
