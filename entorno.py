#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
entorno.py — comprueba que la máquina tiene lo que el sistema necesita, ANTES de empezar.

Por qué existe: el sistema llama a `rsvg-convert` en **17 sitios de 11 scripts** y a `swiftc`
en uno, y ninguno de los dos se comprobaba. Si falta el binario, `subprocess.run(..., check=True)`
levanta `FileNotFoundError` a mitad del bucle: un lote de 30 certificados escribe 14, revienta y
lo que queda en la carpeta parece un lote bueno más corto. Es el fallo silencioso del frente 7.

Con esto, un generador dice al arrancar qué falta y cómo se instala, y no escribe nada.

    python3 entorno.py            # el informe completo
    python3 build.py doctor       # el mismo informe

Desde un script:

    from entorno import exige
    exige("rsvg-convert")         # se muere con la receta si no está
"""

import shutil
import subprocess
import sys
from importlib import util as _util

# ─────────────────────────────────────────────────── binarios
HERRAMIENTAS = {
    "rsvg-convert": dict(
        para="pasar los SVG a PNG y a PDF. Lo usan 11 de los 15 scripts, en 17 sitios",
        receta="brew install librsvg",
        critico=True,
    ),
    "swiftc": dict(
        para="compilar cara.swift, que localiza las caras con Vision para que el texto "
             "no las tape. Sin él, las piezas con foto se generan igual, pero la regla "
             "de «el texto no tapa caras» deja de COMPROBARSE",
        receta="xcode-select --install   (viene con las herramientas de línea de comandos de Xcode)",
        critico=False,
    ),
    "claude": dict(
        para="la revisión visual con modelo de auditoria.py. Las 14 reglas duras no lo necesitan",
        receta="si ya está instalado, abre una terminal, escribe `claude` y haz `/login` una vez",
        critico=False,
    ),
}

# ─────────────────────────────────────────────────── paquetes de Python
PAQUETES = {
    "fontTools": dict(
        para="leer los TTF y convertir el texto a trazo (todo el texto del sistema va a trazo)",
        receta="pip3 install fonttools", critico=True),
    "PIL": dict(
        para="medir las piezas, componer PNG y las reglas de zona segura y contraste de la auditoría",
        receta="pip3 install pillow", critico=True),
    "numpy": dict(
        para="el ajuste de la silueta y las medidas de encuadre de las fotos",
        receta="pip3 install numpy", critico=False),
}

_cache = {}


def hay(nombre):
    """¿Está disponible? Vale para binarios y para paquetes. Se cachea."""
    if nombre in _cache:
        return _cache[nombre]
    if nombre in PAQUETES:
        ok = _util.find_spec(nombre) is not None
    else:
        ok = shutil.which(nombre) is not None
    _cache[nombre] = ok
    return ok


def exige(*nombres):
    """Comprueba y se muere con la receta si falta algo. Llámalo al arrancar, no a mitad."""
    faltan = [n for n in nombres if not hay(n)]
    if not faltan:
        return
    lineas = ["", "No puedo empezar: falta lo siguiente en esta máquina.", ""]
    for n in faltan:
        info = HERRAMIENTAS.get(n) or PAQUETES.get(n) or {}
        lineas.append(f"  ✗ {n}")
        if info.get("para"):
            lineas.append(f"      hace falta para: {info['para']}")
        lineas.append(f"      instálalo con:   {info.get('receta', '—')}")
        lineas.append("")
    lineas.append("Cuando esté, vuelve a correr el mismo comando. Para ver el estado completo:")
    lineas.append("  python3 entorno.py")
    raise SystemExit("\n".join(lineas))


def version(binario):
    """La versión del binario, para el informe. Devuelve '' si no la sabe decir."""
    for bandera in ("--version", "-version", "version"):
        try:
            r = subprocess.run([binario, bandera], capture_output=True, text=True, timeout=8)
            salida = (r.stdout or r.stderr).strip().splitlines()
            if salida:
                return salida[0][:70]
        except (FileNotFoundError, subprocess.SubprocessError):
            return ""
    return ""


def doctor(silencioso=False):
    """Informe completo. Devuelve el número de cosas CRÍTICAS que faltan."""
    def log(*a):
        if not silencioso:
            print(*a)

    faltan_criticas = 0
    log("\n\033[1m▸ entorno del sistema de diseño IAvanza\033[0m")
    log(f"  python {sys.version.split()[0]}   ({sys.executable})")

    for titulo, tabla in (("herramientas", HERRAMIENTAS), ("paquetes de python", PAQUETES)):
        log(f"\n  {titulo}")
        for n, info in tabla.items():
            ok = hay(n)
            marca = "✓" if ok else ("✗" if info["critico"] else "·")
            etiqueta = "" if ok else ("  FALTA — " + ("imprescindible" if info["critico"] else "opcional"))
            extra = f"   {version(n)}" if ok and n in HERRAMIENTAS else ""
            log(f"    {marca} {n}{etiqueta}{extra}")
            if not ok:
                log(f"        para: {info['para']}")
                log(f"        instala: {info['receta']}")
                if info["critico"]:
                    faltan_criticas += 1

    # Las piezas del propio repo que sin ellas no se puede tipografiar nada.
    from pathlib import Path
    raiz = Path(__file__).resolve().parent
    log("\n  ficheros del repo")
    for rel in ("tokens/tokens.json", "fuentes/Archivo-ExtraBold.ttf", "fuentes/Archivo-Bold.ttf",
                "fuentes/Archivo-Regular.ttf", "logo/iavanza-lockup.svg"):
        existe = (raiz / rel).exists()
        log(f"    {'✓' if existe else '✗'} {rel}")
        if not existe:
            faltan_criticas += 1

    if faltan_criticas:
        log(f"\n  \033[1m✗ faltan {faltan_criticas} cosa(s) imprescindible(s).\033[0m "
            f"Instálalas antes de generar nada.\n")
    else:
        log("\n  \033[1m✓ el entorno está completo.\033[0m Lo opcional que falte sólo apaga "
            "comprobaciones, no rompe la generación.\n")
    return faltan_criticas


if __name__ == "__main__":
    raise SystemExit(1 if doctor() else 0)
