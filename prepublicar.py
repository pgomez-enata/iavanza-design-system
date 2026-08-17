#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prepublicar.py — la puerta antes de que algo salga del taller.

Barre una carpeta buscando lo que NO debe llegar a un repo público: correos y teléfonos
reales, el RNC, rutas de la máquina de nadie, credenciales y nombres de personas. Devuelve
código de salida 1 si encuentra algo, para que `empaquetar.py` se pare solo.

    python3 prepublicar.py                      # barre el sistema local (va a encontrar cosas:
                                                #   aquí SÍ viven los datos reales)
    python3 prepublicar.py _salida/iavanza-publico   # barre el paquete: aquí debe salir limpio
    python3 prepublicar.py --autoprueba         # se prueba a sí mismo, en las dos direcciones

⚠️ POR QUÉ EXISTE, y por qué no basta con «tener cuidado»: un repo público guarda el
historial. Un correo que se sube y se borra al día siguiente sigue ahí, y los bots que
raspan GitHub ya lo tienen. No hay marcha atrás, así que la comprobación tiene que ser
automática y tiene que poder decir «no».

⚠️ LO QUE ESTE ESCÁNER NO VE: texto dentro de imágenes. Los PNG y los SVG con trazo ya
convertido no se leen. Para eso está la lista de imágenes que imprime al final, y la
comprobación de caras de `encuadre.caras()` que corre `empaquetar.py`.
"""

from pathlib import Path
import json
import re
import sys

RAIZ = Path(__file__).resolve().parent

# ⚠️ NO hay lista de extensiones que se leen. La había —11 extensiones— y el 9-ago-2026 dejó
# salir a un repo público el celular, el correo y el RNC de Piero dentro de
# `plantillas/correo-gew/apps-script/Codigo.gs`, porque `.gs` (Google Apps Script) no estaba
# en la lista. Una lista de lo que SÍ se lee se queda corta con el siguiente formato que
# aparezca, y el escáner calla en vez de avisar.
#
# Ahora es al revés: se intenta leer TODO, y sólo se salta lo que no decodifica como texto o
# lo que está en la lista de binarios conocidos. Equivocarse por leer de más cuesta unos
# segundos; equivocarse por leer de menos costó una fuga.
BINARIO = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".gif", ".bmp", ".tiff", ".ico",
           ".pdf", ".pptx", ".docx", ".xlsx", ".zip", ".gz", ".tar", ".dmg",
           ".ttf", ".otf", ".woff", ".woff2", ".eot",
           ".mp4", ".mov", ".mp3", ".wav", ".m4a", ".aac",
           ".pyc", ".so", ".dylib", ".ai", ".psd", ".sketch"}
FUERA = {"_fuente", "_derivados", "_salida", "__pycache__", ".git", "node_modules"}

# Valores que SÍ pueden aparecer: son los de ejemplo con los que sale el paquete.
#
# ⚠️ NO se añaden aquí los fixtures de `--autoprueba` (`809-555-0101`, `RNC 401999999`). Lo   # prepublicar: ok
# intenté el 17-ago-2026, cuando una línea de `INVENTARIO.md` que los cita frenó un
# empaquetado, y rompió la DIRECCIÓN 1 de la autoprueba: esos dos valores son precisamente los
# que demuestran que las reglas `telefono` y `rnc` disparan. Exonerarlos deja las dos reglas
# sin dientes, y una regla sin dientes se ve exactamente igual que una regla que pasa.
# La cita de la documentación se exime con el pragma en SU línea, que es por línea y se ve.
PERMITIDOS = {
    "nombre@ejemplo.org", "hola@ejemplo.org", "tu-correo@ejemplo.org",
    "author@example.com", "dev@company.com", "devtools@example.com",
    "809-000-0000", "18090000000", "000000000",
}
DOMINIOS_EJEMPLO = ("ejemplo.org", "example.com", "example.org", "ejemplo.com", "tudominio")


PRAGMA = "prepublicar: ok"     # en la MISMA línea, y sólo si es un ejemplo o una prueba

# ⭐ LA ÚNICA declaración del largo mínimo de un nombre a proteger. `empaquetar.py` la importa
# de aquí. Estaba escrita en los dos ficheros con el mismo valor, y eso no es redundancia: es
# un punto ciego compartido. Ver `_nombres_de_personas` para lo que costó.
LARGO_MINIMO_NOMBRE = 3


def _tokens(carpeta=None):
    f = Path(carpeta or RAIZ) / "tokens" / "tokens.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _nombres_de_personas(carpeta=None, extra=None):
    """Los champions a proteger.

    ⚠️ ESTA FUNCIÓN CAUSÓ LA FUGA DEL 9-ago-2026 y por eso ahora acepta `extra`. Sacaba la
    lista de `tokens.json` de la carpeta que estaba escaneando; pero `empaquetar.py` VACÍA
    esos champions al sanear, así que al escanear el paquete la lista salía con 0 nombres,
    **la regla `persona` no llegaba a construirse**, y el escáner daba el visto bueno con 5
    nombres reales dentro de `SKILL.md`, `empaquetar.py` y `tokens.json`.

    Una regla que desaparece se ve exactamente igual que una regla que pasa. La lista tiene
    que venir de FUERA de lo que se audita —`empaquetar.py` la lee del taller y la pasa con
    `--nombres`— y si no viene, `informe()` lo dice en voz alta y falla.

    El autor del repo se excluye: aparece porque es quien publica. Está declarado en
    `meta.privado.nombres_permitidos` para que no parezca una excepción escondida.
    """
    tok = _tokens(carpeta)
    fuera = set(extra or [])
    for com in tok.get("color", {}).get("comunidades", {}).values():
        if isinstance(com, dict):
            fuera |= set(com.get("champions") or [])
    permitidos = set(tok.get("meta", {}).get("privado", {}).get("nombres_permitidos", []))
    if not permitidos:                       # el paquete conserva meta.privado, pero por si acaso
        permitidos = {"Piero", "Piero Gómez"}
    fuera -= permitidos
    # ⚠️ 3 LETRAS, NO 4. El filtro era `> 3` y dejaba fuera a una champion cuyo nombre tiene
    # exactamente tres letras. Consecuencia medida el 17-ago-2026: su nombre estaba publicado
    # en dos tablas del repo público —`DESIGN.md` y `logo/comunidades/LEEME.md`— desde el
    # 9-ago, y ni el saneo ni este escáner podían verlo, porque los dos usaban el mismo umbral.
    # Dos comprobaciones distintas con el mismo punto ciego no son dos comprobaciones.
    # El motivo original del umbral eran los falsos positivos, y estaba mal medido: con
    # `\b…\b` los nombres de 3 letras dan CERO coincidencias falsas en el paquete entero.
    # Por debajo de 3 no se baja: una o dos letras cazan cualquier sílaba.
    return {n for n in fuera if len(n) >= LARGO_MINIMO_NOMBRE}


def rx_personas(personas):
    """El patrón que caza a una persona, en las DOS formas en que aparece escrita.

    ⚠️ LA FORMA DE FICHERO SE ESCAPABA. `\\b(?:José Martínez)\\b`, con el espacio literal y
    sin `re.I`, no casa «overlay-josé-martínez.png». Por eso el nombre completo de una persona
    real salió al repo público dentro de un comentario de `auditoria.py` y siguió ahí desde el
    9 hasta el 17-ago-2026, con el escáner en verde. Ahora cada nombre compuesto lleva una
    alternativa que admite `-`, `_`, `.` o espacio entre sus partes.
    (El nombre de este ejemplo es ficticio: escribir aquí el de la persona que se filtró sería
    repetir la fuga dentro de su propio arreglo.)

    ⚠️ Y SÓLO ESA ALTERNATIVA ES INSENSIBLE A MAYÚSCULAS. La forma llana se queda sensible a
    propósito: con `re.I` de todo, «el diseñador» —que es el nombre de una champion— caza el
    gerundio de «ve armando tus materiales», y el saneo lo reescribiría como «ve el diseñador
    tus materiales». Medido en el paquete: 1 falso positivo, en `plantillas/correo-gew/
    H-whatsapp.txt`. Un nombre compuesto CON separador no puede colisionar con una palabra
    corriente, así que ahí la insensibilidad no cuesta nada.

    ⚠️ Y EL LÍMITE NO ES `\\b`. Para Python `_` es carácter de palabra, así que `\\bFulanita`
    NO casa «OVERLAY_Fulanita.png» — no hay frontera entre `_` y `F`. Lo cazó la prueba (d) de
    la autoprueba en el primer intento del arreglo. `(?<![^\\W_])` es «no venir después de una
    letra ni de un dígito», que sí deja pasar `_`, `.`, `-` y el principio del texto.
    """
    alt = []
    for n in sorted(personas, key=len, reverse=True):
        alt.append(re.escape(n))
        partes = n.split()
        if len(partes) > 1:
            alt.append("(?i:" + r"[\s._-]+".join(re.escape(p) for p in partes) + ")")
    return re.compile(r"(?<![^\W_])(?:" + "|".join(alt) + r")(?![^\W_])")


def reglas(carpeta=None, nombres=None):
    personas = _nombres_de_personas(carpeta, nombres)
    r = [
        ("correo", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]{2,}"),
         "Un correo real. En un repo público los bots lo raspan en horas."),
        ("telefono", re.compile(r"\b(?:\+?1[\s.-]?)?\(?8[024]9\)?[\s.-]?\d{3}[\s.-]?\d{4}\b"),
         "Un teléfono dominicano."),
        ("rnc", re.compile(r"\bRNC[\s:]*\d{9}\b|\b4\d{8}\b"),
         "Identidad fiscal. No pertenece a una plantilla."),
        # ⚠️ Esta regla nació coja: buscaba /Users/ y se le escapó `una carpeta local`, que es
        # como estaba escrita la ruta en meta.fuentes_de_verdad. Cubre las dos formas.
        ("ruta-de-maquina", re.compile(r"/Users/[\w.-]+|/home/[\w.-]+|[A-Z]:\\\\Users|"
                                       r"~/(?:Downloads|Desktop|Documents|Escritorio|Descargas)"),
         "Describe el disco de alguien. A nadie más le sirve."),
        ("credencial", re.compile(r"sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
                                  r"(?:api[_-]?key|token|password|passwd|secret|bearer)"
                                  r"\s*[:=]\s*['\"][^'\"]{8,}", re.I),
         "Una credencial."),
    ]
    if personas:
        r.append(("persona", rx_personas(personas),
                  "Nombre de una persona de la comunidad. Nadie le preguntó."))
    return r


def _permitido(valor):
    v = valor.strip()
    if v in PERMITIDOS:
        return True
    # «RNC 000000000» captura el prefijo dentro del hallazgo, así que la comparación se hace
    # también contra el valor pelado. Sin esto, el propio valor de ejemplo con el que sale el
    # paquete se marcaba 42 veces y la puerta no se podía cruzar nunca.
    pelado = re.sub(r"^(?:RNC|NCF)[\s:]*", "", v)
    if pelado in PERMITIDOS:
        return True
    return any(d in v.lower() for d in DOMINIOS_EJEMPLO)


def barrer(carpeta, nombres=None):
    """Devuelve (hallazgos, n_texto, n_binarios, imagenes). Un hallazgo es (regla, fichero, valor, linea)."""
    carpeta = Path(carpeta).resolve()
    if not carpeta.is_dir():
        raise SystemExit(f"No encuentro la carpeta: {carpeta}")
    R = reglas(carpeta, nombres)
    hallazgos, n_tx, n_bin, imgs = [], 0, 0, []
    for f in sorted(carpeta.rglob("*")):
        if not f.is_file():
            continue
        partes = set(f.relative_to(carpeta).parts)
        if FUERA & partes:
            continue
        rel = f.relative_to(carpeta).as_posix()
        if f.suffix.lower() in BINARIO:
            n_bin += 1
            imgs.append(rel)
            continue
        try:                                  # todo lo demás se INTENTA leer
            texto = f.read_bytes().decode("utf-8")
        except (UnicodeDecodeError, OSError):
            n_bin += 1                        # no era texto: se cuenta y se lista
            imgs.append(rel)
            continue
        n_tx += 1
        lineas = texto.split("\n")
        for nombre, rx, _ in R:
            for m in rx.finditer(texto):
                if _permitido(m.group(0)):
                    continue
                n_linea = texto.count("\n", 0, m.start()) + 1
                # ⚠️ La exención es POR LÍNEA, nunca por fichero ni por regla. Este escáner
                # tiene que llevar dentro ejemplos que parecen reales —son sus propias
                # pruebas— y exonerar el fichero entero taparía una fuga de verdad escrita
                # tres líneas más abajo. Ya pasó en auditoria.py dos veces con las reglas
                # hermanas: una exención declarada para una regla no la heredan las demás.
                if PRAGMA in lineas[n_linea - 1]:
                    continue
                hallazgos.append((nombre, rel, m.group(0)[:60], n_linea))
    return hallazgos, n_tx, n_bin, imgs


def informe(carpeta, nombres=None):
    R = {n: m for n, _, m in reglas(carpeta, nombres)}
    personas = _nombres_de_personas(carpeta, nombres)
    hallazgos, n_tx, n_bin, imgs = barrer(carpeta, nombres)
    print(f"\n\033[1m▸ prepublicar — ¿se puede subir esto a un repo público?\033[0m")
    print(f"   {Path(carpeta).resolve()}")
    print(f"   {n_tx} ficheros de texto leídos · {n_bin} binarios contados")
    print(f"   reglas activas: {', '.join(R)}\n")

    # ⚠️ Un verde con una regla apagada es peor que un rojo. Si no hay nombres que buscar, esto
    # NO ha comprobado personas, y decirlo es obligatorio: así se colaron 5 nombres reales el
    # 9-ago-2026, con el escáner diciendo «nada que no deba salir».
    sin_personas = not personas
    if sin_personas:
        print("  \033[1m✗ NO SE COMPROBÓ: personas\033[0m")
        print("      La lista de nombres a proteger salió vacía, así que la regla `persona`")
        print("      no existe y este barrido NO ha buscado ninguna persona.")
        print("      Pásala con `--nombres <fichero.json>` (`empaquetar.py` lo hace solo,")
        print("      leyéndola del taller, que es donde los champions siguen puestos).\n")

    if not hallazgos and not sin_personas:
        print("  ✓ nada que no deba salir\n")
    elif not hallazgos:
        print("  · ninguna de las reglas activas encontró nada\n")
    else:
        por_regla = {}
        for nombre, rel, val, ln in hallazgos:
            por_regla.setdefault(nombre, []).append((rel, val, ln))
        for nombre, lista in sorted(por_regla.items(), key=lambda x: -len(x[1])):
            ficheros = sorted({r for r, _, _ in lista})
            print(f"  ✗ \033[1m{nombre}\033[0m — {len(lista)} en {len(ficheros)} fichero(s)")
            print(f"      {R[nombre]}")
            for rel, val, ln in lista[:4]:
                print(f"      {rel}:{ln}  {val!r}")
            if len(lista) > 4:
                print(f"      … y {len(lista) - 4} más")
            print()
    if imgs:
        print(f"  ⚠ {len(imgs)} ficheros binarios que este escáner NO lee por dentro "
              f"(imágenes, fuentes, PDF, .pptx).")
        print(f"    Si alguno lleva texto o una cara, no lo va a ver. Los PDF y el .pptx del")
        print(f"    sistema se comprobaron a mano el 9-ago-2026 y estaban limpios.\n")
    return 1 if (hallazgos or sin_personas) else 0


def autoprueba():
    """Las dos direcciones. Silenciar una regla se ve igual que arreglarla, así que hay que
    comprobar que sigue marcando lo que era real de verdad."""
    import tempfile
    print("\n\033[1m▸ autoprueba del escáner\033[0m\n")
    # ⚠️ NINGÚN dato real aquí. La primera versión usaba el celular y el RNC de verdad como
    # fixtures, y el 9-ago-2026 salieron al repo público dentro de este mismo fichero: iban
    # exentos por el pragma, así que el escáner los dejaba pasar y estaban igual de publicados.
    # Una prueba con un dato real es una fuga con coartada.
    casos_malos = [
        ("correo",          'contacto = "fulano.detal@ejemploficticio.do"'),   # prepublicar: ok
        ("telefono",        "WhatsApp 809-555-0101"),   # prepublicar: ok
        ("rnc",             "Responsable: RNC 401999999"),   # prepublicar: ok
        ("ruta-de-maquina", 'FUENTE = "/Users/alguien/Downloads/logo.ai"'),   # prepublicar: ok
        ("ruta-de-maquina", '"vector oficial. ~/Downloads/Organizado/logos/"'),   # prepublicar: ok
        ("credencial",      'api_key = "abcd1234efgh5678"'),   # prepublicar: ok
        ("persona",         "| 01 | IA Design | Fulanita · Menganito |"),
    ]
    casos_buenos = [
        "no se mencionan cifras de dinero recaudado ni capital semilla",   # la regla, no una mención
        'cd "$(dirname "$0")"',                                           # variable de shell
        "escribe a nombre@ejemplo.org",                                   # el valor de ejemplo
        "llama al 809-000-0000",                                          # el valor de ejemplo
        "author@example.com",
    ]
    fallos = 0
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "tokens").mkdir()
        # el escáner saca los nombres de tokens.json: se lo damos
        (d / "tokens" / "tokens.json").write_text(json.dumps(
            {"color": {"comunidades": {"design": {"champions": ["Fulanita", "Menganito"]}}}}),
            encoding="utf-8")
        print("  DIRECCIÓN 1 — lo que es real debe marcarse:")
        for espera, txt in casos_malos:
            (d / "caso.md").write_text(txt, encoding="utf-8")
            h, *_ = barrer(d)
            visto = {n for n, rel, _, _ in h if rel == "caso.md"}
            ok = espera in visto
            fallos += 0 if ok else 1
            print(f"    {'✓' if ok else '✗ FALLA'}  {espera:16s} {txt[:46]!r}")
        (d / "caso.md").unlink()

        print("\n  DIRECCIÓN 2 — lo que NO es real debe pasar:")
        for txt in casos_buenos:
            (d / "caso.md").write_text(txt, encoding="utf-8")
            h, *_ = barrer(d)
            visto = [(n, v) for n, rel, v, _ in h if rel == "caso.md"]
            ok = not visto
            fallos += 0 if ok else 1
            print(f"    {'✓' if ok else '✗ FALSO POSITIVO ' + str(visto)}  {txt[:52]!r}")
        (d / "caso.md").unlink()

        # ── DIRECCIÓN 3: los tres fallos que dejaron salir datos reales el 9-ago-2026.
        # Van aquí y no en una nota, porque un fallo sin prueba vuelve.
        print("\n  DIRECCIÓN 3 — los tres fallos del 9-ago-2026, cada uno con su prueba:")

        # (a) `.gs` no estaba en la lista de extensiones que se leían, y Codigo.gs llevaba
        #     el celular, el correo y el RNC. Ahora se lee todo lo que decodifique como texto.
        (d / "Codigo.gs").write_text('replyTo: "fulano@ejemploficticio.do",',   # prepublicar: ok
                                     encoding="utf-8")
        h, *_ = barrer(d)
        ok = any(rel == "Codigo.gs" for _, rel, _, _ in h)
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  un .gs se lee  (era la fuga: 9 datos dentro)")
        (d / "Codigo.gs").unlink()

        # (b) un fichero SIN extensión, que la lista de antes tampoco cubría
        (d / "Makefile").write_text("MAIL = fulano@ejemploficticio.do",   # prepublicar: ok
                                    encoding="utf-8")
        h, *_ = barrer(d)
        ok = any(rel == "Makefile" for _, rel, _, _ in h)
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  un fichero sin extensión se lee")
        (d / "Makefile").unlink()

        # (c) LA GRAVE: con los champions vacíos —como quedan tras sanear— la regla `persona`
        #     no se construía y el escáner daba el visto bueno sin haber buscado a nadie.
        #     Ahora eso es un fallo declarado, y la lista se puede pasar desde fuera.
        (d / "tokens" / "tokens.json").write_text(json.dumps(
            {"color": {"comunidades": {"design": {"champions": []}}}}), encoding="utf-8")
        (d / "caso.md").write_text("| 01 | IA Design | Fulanita |", encoding="utf-8")
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            codigo_sin = informe(d)                       # sin lista: NO puede comprobar
        ok = codigo_sin == 1 and "NO SE COMPROBÓ" in buf.getvalue()
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  champions vacíos y sin --nombres → "
              f"lo DECLARA y falla (código {codigo_sin})")

        h, *_ = barrer(d, nombres=["Fulanita", "Menganito"])
        ok = any(n == "persona" and rel == "caso.md" for n, rel, _, _ in h)
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  con --nombres desde fuera → vuelve a cazar")

        # ── DIRECCIÓN 4: los dos fallos del 17-ago-2026. Los encontró un escáner escrito
        # aparte, clonando el repo YA publicado — no éste. Dos nombres reales llevaban
        # 8 días públicos con esta puerta en verde.
        print("\n  DIRECCIÓN 4 — los dos fallos del 17-ago-2026:")

        # (d) el umbral de largo. `> 3` dejaba fuera a quien se llama con tres letras, y el
        #     saneo usaba el mismo número copiado, así que ninguna de las dos capas la veía.
        (d / "caso.md").write_text("| 05 | IA Datos | Ana · Menganito |", encoding="utf-8")
        h, *_ = barrer(d, nombres=["Ana", "Menganito"])
        ok = any(n == "persona" for n, rel, _, _ in h if rel == "caso.md")
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  un nombre de 3 letras se caza "
              f"(umbral compartido: LARGO_MINIMO_NOMBRE={LARGO_MINIMO_NOMBRE})")

        # (e) LA QUE SALIÓ PUBLICADA: el nombre escrito como fichero, con guion y en minúscula.
        #     Iba dentro de un comentario de código y ni se marcaba ni se saneaba.
        for forma in ("overlay-fulanita-detal.png", "OVERLAY_Fulanita.Detal.PNG",
                      "fulanita detal"):
            (d / "caso.md").write_text(f"# el overlay «{forma}» no casaba", encoding="utf-8")
            h, *_ = barrer(d, nombres=["Fulanita Detal"])
            ok = any(n == "persona" for n, rel, _, _ in h if rel == "caso.md")
            fallos += 0 if ok else 1
            print(f"    {'✓' if ok else '✗ FALLA'}  forma de fichero: {forma!r}")

        # (f) y la dirección contraria del mismo arreglo: hacerlo insensible a mayúsculas del
        #     todo rompería el texto. «el diseñador» es una champion Y es un gerundio.
        (d / "caso.md").write_text("Y ve armando tus materiales: los pedimos 21 días antes.",
                                   encoding="utf-8")
        h, *_ = barrer(d, nombres=["el diseñador"])
        malo = [(n, v) for n, rel, v, _ in h if rel == "caso.md"]
        ok = not malo
        fallos += 0 if ok else 1
        # el rótulo escribe el gerundio en minúscula A PROPÓSITO: con la mayúscula, el saneo
        # del paquete lo sustituía y la línea publicada acababa diciendo «no es la champion
        # «el diseñador»», que no significa nada.
        print(f"    {'✓' if ok else '✗ FALSO POSITIVO ' + str(malo)}  "
              f"el gerundio «armando» no se confunde con el nombre de una champion")

        # (g) el pragma en un Markdown. `INVENTARIO.md` cita los fixtures al documentar la
        #     fuga, y esa línea frenó el empaquetado del 17-ago-2026. Se exime con el pragma
        #     dentro de un comentario HTML: por línea, y no se ve al renderizar.
        (d / "caso.md").write_text(
            "| Los fixtures son ficticios (`809-555-0101`, `RNC 401999999`). |"   # prepublicar: ok
            "<!-- prepublicar: ok -->\n"
            "| Y esta fila de al lado NO lleva pragma: 809-555-0102 |\n",   # prepublicar: ok
            encoding="utf-8")
        h, *_ = barrer(d)
        lineas = {ln for n, rel, _, ln in h if rel == "caso.md"}
        ok = 1 not in lineas and 2 in lineas
        fallos += 0 if ok else 1
        print(f"    {'✓' if ok else '✗ FALLA'}  el pragma en un Markdown exime SU fila (1) y "
              f"no la de al lado (2) — visto en {sorted(lineas)}")
        (d / "caso.md").unlink()

    print(f"\n  {'✓ el escáner mide lo que dice medir' if not fallos else f'✗ {fallos} fallo(s)'}\n")
    return 1 if fallos else 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(
        description="¿Hay algo en esta carpeta que no deba salir a un repo público?",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("carpeta", nargs="?", default=str(RAIZ),
                    help="Qué barrer. Por defecto, el sistema entero (donde SÍ viven los "
                         "datos reales, así que ahí va a encontrar cosas)")
    ap.add_argument("--autoprueba", action="store_true",
                    help="Se prueba a sí mismo en las dos direcciones y no barre nada")
    ap.add_argument("--nombres", default="",
                    help="JSON con la lista de nombres a proteger. OBLIGATORIO al barrer un "
                         "paquete ya saneado: ahí los champions están vacíos y sin esto la "
                         "regla `persona` no existe")
    a = ap.parse_args()
    if a.autoprueba:
        sys.exit(autoprueba())
    nombres = json.loads(Path(a.nombres).read_text(encoding="utf-8")) if a.nombres else None
    sys.exit(informe(a.carpeta, nombres))
