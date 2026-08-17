#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
empaquetar.py — convierte el sistema en un repo público listo para GitHub.

    python3 empaquetar.py                          # a _salida/iavanza-publico/
    python3 empaquetar.py --destino ~/iavanza-repo  # a donde quieras
    python3 empaquetar.py --sin-logos              # sin logo/ ni co-marca/

Lo que hace, en orden:

  1. Copia el sistema, sin `_fuente/`, `_derivados/`, `_salida/`, el sello ni los `.local.json`.
  2. SANEA lo que `tokens.meta.privado` declara privado: contacto → valores de ejemplo,
     champions → vacío, `fuentes_de_verdad` → sin rutas de disco.
  3. Regenera todo DENTRO del paquete, para que lo derivado case con lo saneado.
  4. Añade lo que hace falta para que sea un plugin y un repo: los dos manifiestos, SKILL.md,
     LICENSE, README.md y .gitignore.
  5. Corre `prepublicar.py` sobre el resultado y **se para** si encuentra algo.
  6. Cuenta las salidas producidas contra las esperadas.

⚠️ NO publica. No crea el repo, no hace commit y no hace push. Deja la carpeta lista y
   te dice los comandos. Publicar en un repo público es irreversible: lo decide Piero.

⚠️ EL ORDEN DE LOS PASOS 2 Y 3 NO ES CASUAL. Si se regenera antes de sanear, los 47 ficheros
   que llevan el contacto dentro se hornean con los datos reales y el saneo ya no los alcanza:
   sólo arreglaría tokens.json y dejaría el correo en las plantillas. Sanear la fuente de
   verdad y regenerar DESPUÉS es lo que hace que el saneo llegue a todo.
"""

from pathlib import Path
import argparse
import json
import re
import shutil
import subprocess
import sys

import prepublicar

RAIZ = Path(__file__).resolve().parent

NO_VIAJA = {"_fuente", "_derivados", "_salida", "__pycache__", ".git", ".DS_Store"}
# COMO-PUBLICAR.md es la guía de Piero para publicar ESTE sistema: lleva sus rutas absolutas
# a propósito, porque son comandos para copiar y pegar. Saneadas quedan como «una carpeta
# local» y los comandos dejan de funcionar, así que enviarla rota es peor que no enviarla. El
# README cubre la instalación y `empaquetar.py --help` cubre el empaquetado.
NO_VIAJA_FICHERO = {"_sello.json", "COMO-PUBLICAR.md",
                    # ⚠️ Residuo del round-trip de rsvg del 1-ago-2026, en `overlays/`. Dentro
                    # no hay ni un hex: sólo `rgb()` en porcentajes, y uno de ellos
                    # (85,899353 % = 219 = 0xDB) es el gris RETIRADO de la paleta. Nada lo
                    # regenera —el build de hoy usa `_derivados/_tmp/`— y nadie lo referencia.
                    # `--todo` de la auditoría no lo miraba nunca, porque salta los nombres que
                    # empiezan por `_`, y este filtro tampoco lo paraba: aquí `_` no cuenta.
                    # Así que llevaba publicado desde el 9-ago. No se borra —eso lo decide
                    # Piero—, se deja fuera del paquete.
                    # ⚠️ Y NO se generaliza a «todo lo que empiece por `_`»: de los 18 ficheros
                    # así que viajan, 17 son legítimos (los `_ejemplo-*`, la fuente subset, las
                    # hojas de contacto y las dos previsualizaciones de correo). Medido.
                    "_tmp.svg"}

# Con qué se sustituye cada dato privado. Son valores obviamente de ejemplo a propósito: si
# alguien los deja sin cambiar, se ve al primer golpe de vista en la pieza.
CONTACTO_EJEMPLO = {
    "nombre": "Tu Nombre",
    "cargo": "Tu cargo",
    "org": "Tu organización",
    "correo": "nombre@ejemplo.org",
    "correo_institucional": "hola@ejemplo.org",
    "telefono": "809-000-0000",
    "whatsapp": "18090000000",
    "web": "ejemplo.org",
    "linkedin": "linkedin.com/in/tu-perfil",
    "comunidad": "",
    "rnc": "000000000",
    "ciudad": "Tu ciudad",
}

LICENCIA = """Licencia del sistema de diseño IAvanza
======================================

Este repositorio contiene DOS cosas con licencias distintas. Lee las dos.


1 · EL CÓDIGO Y LA DOCUMENTACIÓN — MIT
--------------------------------------

Copyright (c) 2026 Fundación Enlata

Se concede permiso, libre de cargo, a cualquier persona que obtenga una copia de este
software y de los archivos de documentación asociados (los ".py", ".md", ".json", ".css",
".yaml" y ".txt" de este repositorio), para usarlos sin restricción, incluyendo sin
limitación los derechos de usar, copiar, modificar, fusionar, publicar, distribuir,
sublicenciar y/o vender copias, y a permitir a las personas a quienes se les proporcione
hacer lo mismo, con las siguientes condiciones:

El aviso de copyright anterior y este aviso de permiso se incluirán en todas las copias o
partes sustanciales del software.

EL SOFTWARE SE PROPORCIONA "TAL CUAL", SIN GARANTÍA DE NINGÚN TIPO, EXPRESA O IMPLÍCITA,
INCLUYENDO PERO NO LIMITÁNDOSE A LAS GARANTÍAS DE COMERCIABILIDAD, IDONEIDAD PARA UN
PROPÓSITO PARTICULAR Y NO INFRACCIÓN. EN NINGÚN CASO LOS AUTORES O TITULARES DEL COPYRIGHT
SERÁN RESPONSABLES DE NINGUNA RECLAMACIÓN, DAÑO U OTRA RESPONSABILIDAD.


2 · LA MARCA — TODOS LOS DERECHOS RESERVADOS
--------------------------------------------

⚠️ Los logotipos, isotipos, lockups y nombres de "Enlata", "Fundación Enlata", "IAvanza" y
de sus comunidades —todo lo que está en `logo/`, `co-marca/` y `overlays/`— NO están
cubiertos por la licencia MIT de arriba. Son marcas de la Fundación Enlata y se publican
aquí únicamente para que el sistema funcione y se pueda auditar.

NO se concede permiso para:

  · usar estos logotipos en material propio, ni impreso ni digital;
  · producir piezas que parezcan emitidas por la Fundación Enlata o por IAvanza;
  · usar las marcas en productos, servicios, eventos o comunicaciones de terceros;
  · registrar estas marcas o cualquier variante en ninguna jurisdicción.

Si quieres usar el sistema para tu propia organización: cambia `tokens/tokens.json` y
sustituye el contenido de `logo/` por tu marca. Todo el motor está pensado para eso.

Para pedir permiso de uso de la marca, escribe a la Fundación Enlata.


3 · LAS TIPOGRAFÍAS — SIL Open Font License 1.1
-----------------------------------------------

`fuentes/` contiene Archivo y Poppins, ambas bajo SIL Open Font License 1.1. Sus licencias
completas viajan al lado, en `fuentes/OFL-Archivo.txt` y `fuentes/OFL-Poppins.txt`. La OFL
permite redistribuirlas siempre que la licencia se incluya, que es el caso.
"""

GITIGNORE = """# Datos de una sola máquina: tu contacto real no entra en el repo.
tokens/contacto.local.json
*.local.json
!*.local.json.ejemplo

# Salidas y originales pesados.
_salida/
_derivados/
_fuente/
tokens/_sello.json

# Sistema
__pycache__/
*.pyc
.DS_Store
"""


def log(m):
    print(f"   {m}")


def titulo(t):
    print(f"\n\033[1m▸ {t}\033[0m")


# ────────────────────────────────────────────────────────────── 1 · copiar

def copiar(destino):
    titulo("copiando el sistema")
    if destino.exists():
        # Se vacía SOLO lo que este script pone. Si apuntas a una carpeta con cosas tuyas,
        # se para: borrar lo que no es mío no me toca.
        ajenos = [f for f in destino.iterdir()
                  if f.name not in {".claude-plugin", "skills", "SKILL.md", "LICENSE",
                                    "README.md", ".gitignore", ".git"}
                  and not (RAIZ / f.name).exists()]
        if ajenos:
            raise SystemExit(
                f"La carpeta de destino tiene cosas que no salieron de aquí:\n" +
                "\n".join(f"  {f.name}" for f in ajenos[:8]) +
                f"\n\nElige otro --destino, o vacíala tú. Yo no borro lo que no puse.")
        for f in destino.iterdir():
            if f.name == ".git":                    # el historial se respeta
                continue
            shutil.rmtree(f) if f.is_dir() else f.unlink()
    destino.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(RAIZ.rglob("*")):
        rel = f.relative_to(RAIZ)
        if NO_VIAJA & set(rel.parts) or f.name in NO_VIAJA_FICHERO:
            continue
        if f.name.endswith(".local.json"):          # el .ejemplo sí viaja
            continue
        if not f.is_file():
            continue
        (destino / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, destino / rel)
        n += 1
    log(f"{n} ficheros copiados")
    return n


# ────────────────────────────────────────────────────────────── 2 · sanear

def personas_del_taller():
    """Los nombres a proteger, leídos SIEMPRE del taller. Nunca del paquete: allí ya están
    vacíos, y esa fue justo la causa de la fuga del 9-ago-2026."""
    tok = json.loads((RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))
    fuera = set()
    for com in tok.get("color", {}).get("comunidades", {}).values():
        if isinstance(com, dict):
            fuera |= set(com.get("champions") or [])
    fuera -= set(tok.get("meta", {}).get("privado", {}).get("nombres_permitidos", []))
    # El umbral es el MISMO que el del escáner, y por eso vive allí: tenerlo escrito dos veces
    # fue justo lo que dejó publicada a una champion de tres letras (ver `rx_personas`).
    return {n for n in fuera if len(n) >= prepublicar.LARGO_MINIMO_NOMBRE}


def sanear(destino):
    titulo("saneando lo que tokens.meta.privado declara privado")
    tf = destino / "tokens" / "tokens.json"
    tok = json.loads(tf.read_text(encoding="utf-8"))
    real = {k: v for k, v in tok.get("contacto", {}).items() if not k.startswith("_")}
    cambios = []

    # a) contacto → valores de ejemplo
    if "contacto" in tok:
        nota = tok["contacto"].get("_nota", "")
        tok["contacto"] = {"_nota": nota, **CONTACTO_EJEMPLO}
        cambios.append("contacto → valores de ejemplo")

    # b) champions → fuera. La lista de a quién proteger sale del TALLER, no de aquí.
    personas = personas_del_taller()
    for com in tok.get("color", {}).get("comunidades", {}).values():
        if isinstance(com, dict) and com.get("champions"):
            com["champions"] = []
    if personas:
        cambios.append(f"champions → vacío ({len(personas)} personas a proteger)")

    # c) fuentes_de_verdad → sin rutas de disco
    fv = tok.get("meta", {}).get("fuentes_de_verdad")
    if fv:
        limpio = []
        for s in fv:
            s = re.sub(r"\s*~?/[\w./ -]*(?:Downloads|Desktop|Users)[\w./ -]*", "", s)
            s = re.sub(r"\s*Copia en [\w./_-]+", "", s)
            limpio.append(s.strip().rstrip(".") + ".")
        tok["meta"]["fuentes_de_verdad"] = limpio
        cambios.append("fuentes_de_verdad → sin rutas de disco")

    # d) la marca de que esto es el paquete, no el taller
    tok["meta"]["paquete_publico"] = (
        "Este es el paquete PÚBLICO del sistema. El contacto y los nombres de personas se "
        "sustituyeron por valores de ejemplo con `empaquetar.py`. Pon los tuyos en "
        "`tokens/contacto.local.json` (copia `contacto.local.json.ejemplo`) y corre "
        "`python3 build.py`.")

    # e) ⚠️ Los nombres también están en la PROSA de tokens.json, no sólo en `champions`.
    #    `color.tolerados` pedía por su nombre al diseñador que unificara un hex, y salió
    #    9-ago-2026 porque el saneo sólo vaciaba el array. Se sustituye sobre el texto ya
    #    serializado, que es lo único que alcanza a cualquier nota, en cualquier rama.
    crudo = json.dumps(tok, ensure_ascii=False, indent=2) + "\n"
    if personas:
        crudo = _rx_personas(personas).sub("el diseñador", crudo)
    tf.write_text(crudo, encoding="utf-8")
    for c in cambios:
        log(c)

    # f) y en el resto de los ficheros de texto: tablas, prosa, comentarios de código
    n_md = _sanear_nombres(destino, personas)
    log(f"{n_md} ficheros con nombres de personas limpiados")

    # f) el contacto también está ESCRITO en la documentación y horneado en las plantillas
    #    ya generadas. Sanear sólo el JSON dejaría el correo en 45 ficheros: el paso (3)
    #    regenera lo que tiene generador, pero los correos del GEW no lo tienen —necesitan
    #    un fichero de contenido que vive fuera del sistema— y viajarían con el dato real.
    n_tx = _sanear_texto(destino, real)
    log(f"{n_tx} ficheros con el contacto escrito dentro, sustituido por el de ejemplo")
    return cambios


# Rutas locales citadas en la documentación como «de dónde salió esto». No aportan a nadie
# más y describen el disco de quien lo escribió.
RX_RUTA = re.compile(r"~?/(?:Users/[\w.-]+|Downloads|Desktop|Documents|Escritorio|Descargas)"
                     r"[\w./ '\"-]*")


def _sanear_texto(destino, real):
    """Sustituye el contacto real por el de ejemplo en todo lo que sea texto.

    Va por VALOR, no por regex de correo genérico: así no toca los correos de ejemplo que ya
    están puestos a propósito ni inventa sustituciones en direcciones ajenas. Lo único que se
    generaliza es el dominio propio —cualquier `algo@<dominio>` cae— porque los docstrings
    llevan variantes («nombre@ejemplo.org») que no están en la lista de claves.
    """
    dominio = (real.get("correo", "") or "@").split("@")[-1]
    # SOLO lo raspable o fiscal. El nombre, el cargo, la organización, el LinkedIn y la web
    # se quedan: son públicos y quitarlos destrozaría la documentación, que atribuye cada
    # decisión cerrada a quien la tomó. El escáner ya sabe que el autor puede aparecer
    # (`meta.privado.nombres_permitidos`), así que no es una excepción escondida.
    SALEN = ("correo", "correo_institucional", "telefono", "whatsapp", "rnc")
    pares = [(str(real[k]), CONTACTO_EJEMPLO[k]) for k in SALEN
             if real.get(k) and len(str(real[k])) > 3]
    pares.sort(key=lambda p: -len(p[0]))          # el largo primero, o el corto lo parte
    rx_correo_propio = re.compile(r"[\w.+-]+@" + re.escape(dominio)) if dominio else None

    n = 0
    for f in sorted(destino.rglob("*")):
        # misma regla que el escáner: se intenta leer todo. `.gs` no estaba en la lista de
        # antes, y ahí iban el celular, el correo y el RNC que se publicaron el 9-ago-2026.
        if not f.is_file() or f.suffix.lower() in prepublicar.BINARIO:
            continue
        if prepublicar.FUERA & set(f.relative_to(destino).parts):
            continue
        if f.name == "tokens.json":               # ya saneado arriba, y con su _nota
            continue
        try:
            original = f.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            continue
        fuera = []
        for linea in original.split("\n"):
            # ⚠️ El pragma se respeta también aquí. Si no, el saneo rompería las pruebas que
            # `prepublicar.py` lleva dentro: la línea que comprueba que se detecta
            # «una carpeta local» dejaría de contener «una carpeta local» y el escáner del
            # paquete pasaría su autoprueba sin estar comprobando nada.
            if prepublicar.PRAGMA in linea:
                fuera.append(linea)
                continue
            for viejo, nuevo in pares:
                linea = linea.replace(viejo, nuevo)
            if rx_correo_propio:
                linea = rx_correo_propio.sub(CONTACTO_EJEMPLO["correo"], linea)
            fuera.append(RX_RUTA.sub("una carpeta local", linea))
        t = "\n".join(fuera)
        if t != original:
            f.write_text(t, encoding="utf-8")
            n += 1
    return n


def _rx_personas(personas):
    """El MISMO patrón que usa el escáner, importado y no reescrito.

    Aquí había una copia, y las copias se desincronizan: la del escáner y la de aquí perdían
    las dos la forma «nombre-apellido» de un nombre de fichero, así que un comentario con
    «overlay-josé-martínez.png» ni se saneaba ni se marcaba. Ver `prepublicar.rx_personas`.
    """
    return prepublicar.rx_personas(personas)


def _sanear_nombres(destino, personas):
    """Quita los nombres de personas de TODO lo que sea texto: tablas, prosa y comentarios.

    Las tablas de comunidad los llevan en la última columna. Se sustituye la celda entera por
    «—» en vez de borrar nombre a nombre, que dejaría los separadores sueltos («· · ·»).

    ⚠️ Antes esto sólo miraba `.md`, `.txt` y `.html`. El 9-ago-2026 se publicaron 5 nombres
    reales que estaban en comentarios de `.py` y en notas de `.json` — sitios que esta función
    no abría. Ahora usa la misma regla que el escáner: se intenta leer todo, y sólo se salta lo
    que no decodifica como texto.
    """
    if not personas:
        return 0
    rx_persona = _rx_personas(personas)
    n = 0
    for f in sorted(destino.rglob("*")):
        if not f.is_file() or f.suffix.lower() in prepublicar.BINARIO:
            continue
        if prepublicar.FUERA & set(f.relative_to(destino).parts):
            continue
        try:
            f.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            continue
        t = original = f.read_text(encoding="utf-8")
        if not rx_persona.search(t):
            continue
        fuera = []
        for linea in t.split("\n"):
            if linea.lstrip().startswith("|") and rx_persona.search(linea):
                # celda por celda: la que sea SÓLO nombres, a «—»
                celdas = linea.split("|")
                for i, c in enumerate(celdas):
                    resto = rx_persona.sub("", c).replace("·", "").strip()
                    if rx_persona.search(c) and not resto:
                        celdas[i] = " — "
                    elif rx_persona.search(c):
                        celdas[i] = rx_persona.sub("el equipo de la comunidad", c)
                fuera.append("|".join(celdas))
            else:
                fuera.append(rx_persona.sub("el diseñador", linea))
        t = "\n".join(fuera)
        if t != original:
            f.write_text(t, encoding="utf-8")
            n += 1
    return n


# ─────────────────────────────────────────────── 3 · regenerar dentro del paquete

def regenerar(destino):
    titulo("regenerando dentro del paquete")
    log("(es lo que hace que el saneo llegue a las 47 piezas que llevan el contacto dentro)")
    r = subprocess.run([sys.executable, "build.py"], cwd=destino,
                       capture_output=True, text=True)
    if r.returncode != 0:
        cola = "\n".join((r.stdout + r.stderr).strip().split("\n")[-14:])
        raise SystemExit(f"El build falló DENTRO del paquete. Sin esto, lo derivado no case "
                         f"con lo saneado:\n\n{cola}")
    hechos = len([l for l in r.stdout.split("\n") if l.strip().startswith("·")
                  or l.strip().startswith("✓")])
    log(f"build completo, sin error (salida de {len(r.stdout.splitlines())} líneas)")
    return r.stdout


# ─────────────────────────────────────────────── 4 · lo que lo convierte en plugin

def manifiestos(destino, repo, autor, version):
    titulo("manifiestos del plugin")
    (destino / ".claude-plugin").mkdir(exist_ok=True)

    plugin = {
        "$schema": "https://json.schemastore.org/claude-code-plugin-manifest.json",
        "name": "iavanza",
        "displayName": "IAvanza",
        "version": version,
        "description": ("Sistema de diseño de IAvanza y de la co-marca Enlata × IAvanza: "
                        "flyers, carruseles, decks, certificados, recap, firma y correos, "
                        "con auditoría de marca automática."),
        "author": {"name": autor},
        "repository": f"https://github.com/{repo}",
        # No es un identificador SPDX porque no hay uno que diga «el código MIT y la marca
        # reservada». La convención para eso es apuntar al fichero, y el fichero lo explica.
        "license": "SEE LICENSE IN LICENSE",
        "keywords": ["diseño", "marca", "brand-system", "svg", "español", "iavanza", "enlata"],
    }
    (destino / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(plugin, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log(".claude-plugin/plugin.json")

    mercado = {
        "$schema": "https://json.schemastore.org/claude-code-marketplace.json",
        "name": "enlata",
        "description": "Sistemas de diseño y herramientas de la Fundación Enlata.",
        "owner": {"name": autor, "url": f"https://github.com/{repo.split('/')[0]}"},
        # ⚠️ LA FUENTE ES «./», LA RUTA RELATIVA A LA RAÍZ DEL MERCADO. Este repo es a la vez
        # el mercado y el plugin: el sistema vive en la raíz para que se lea en GitHub y para
        # que un `git clone` a ~/.claude/skills/ lo cargue tal cual.
        #
        # Antes era `{"source": "github", "repo": repo}` —la forma documentada— por miedo a
        # apostar a una sin documentar. El 17-ago-2026 se probó la instalación de verdad y esa
        # forma **NO INSTALA**: `claude plugin marketplace add` detecta que no hay SSH y cae a
        # HTTPS, pero `claude plugin install` intenta clonar por SSH y NO cae, así que revienta
        # con «No ED25519 host key is known for github.com». En una máquina sin clave SSH para
        # GitHub —la de Piero, y la de cualquiera que sólo use HTTPS— el plugin no se puede
        # instalar. Con «./» instala: el plugin se copia del clon que el mercado ya hizo, sin
        # segunda clonación y sin red.
        #
        # Y confirma la lección de agosto por el otro lado: `claude plugin validate` daba
        # «✔ Validation passed» con la forma que no instala. Validar no es instalar.
        "plugins": [{
            "name": "iavanza",
            "source": "./",
            "description": plugin["description"],
            "version": version,
            "category": "design",
            "tags": ["diseño", "marca", "español"],
        }],
    }
    (destino / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(mercado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log(".claude-plugin/marketplace.json")

    (destino / "LICENSE").write_text(LICENCIA, encoding="utf-8")
    (destino / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
    log("LICENSE · .gitignore")


def skill_md(destino, repo):
    """El SKILL.md del paquete. Es el de `~/.claude/skills/iavanza/` con UNA diferencia que
    importa: `IAVANZA_DIR` cae a la carpeta del propio plugin, no al Escritorio de Piero.
    Por eso el paquete SÍ funciona en la máquina de otra persona y la skill suelta no."""
    titulo("SKILL.md del paquete")
    origen = Path.home() / ".claude" / "skills" / "iavanza" / "SKILL.md"
    if not origen.exists():
        raise SystemExit(f"No encuentro el SKILL.md de origen: {origen}\n"
                         f"Es el que se adapta. Sin él no hay plugin.")
    t = origen.read_text(encoding="utf-8")

    # a) la resolución de la ruta: al plugin, no al Escritorio.
    #    Las LLAVES son obligatorias: Claude Code sustituye `${CLAUDE_PLUGIN_ROOT}` dentro del
    #    contenido de la skill, y así el `cd` ya lleva la ruta absoluta escrita. Sin llaves
    #    dependería de que la variable llegue al shell del Bash, que la documentación sólo
    #    garantiza para hooks y subprocesos de MCP/LSP — no para esto.
    t = re.sub(r'cd "\$\{IAVANZA_DIR:-[^"]*\}"',
               'cd "${IAVANZA_DIR:-${CLAUDE_PLUGIN_ROOT}}"', t)
    t = re.sub(r"^\s*2\. `una carpeta local*$",
               "2. `${CLAUDE_PLUGIN_ROOT}` — la carpeta de este plugin, que ES el sistema",
               t, flags=re.M)

    # b) el aviso de que esto es el paquete público
    aviso = f"""
## ⚠️ Este es el paquete público

Vienes del repo [{repo}](https://github.com/{repo}). El motor viaja DENTRO de este plugin,
así que funciona sin nada más instalado: `python3 build.py doctor` te dice si falta alguna
herramienta del sistema.

Dos cosas que NO viajan, a propósito:

- **El contacto** está con valores de ejemplo («Tu Nombre», `nombre@ejemplo.org`). Copia
  `tokens/contacto.local.json.ejemplo` a `tokens/contacto.local.json`, pon los tuyos y corre
  `python3 build.py`. Ese fichero no entra en git.
- **Los nombres de las personas** de cada comunidad se quitaron. Son voluntarios reales y
  nadie les preguntó si querían salir en un repo público.

**Los logotipos son marca registrada de la Fundación Enlata y NO están bajo la licencia MIT
del código.** Están aquí para que el sistema funcione y se pueda auditar, no para que se
usen en material de terceros. Lee `LICENSE` antes de publicar nada con ellos. Si vas a usar
el sistema para tu propia organización, sustituye `logo/` por tu marca: el motor está hecho
para eso.

**Fotografía y Co-marca son propuestas, no norma.** Las escribió Claude a partir de lo que ya
se hacía; el diseñador de la marca todavía no las ha revisado. Cuando una pieza dependa de
esas dos secciones, dilo en voz alta en vez de darlas por cerradas.
"""
    # va después del frontmatter y del primer título, para que se lea antes que las reglas
    partes = t.split("\n## ", 1)
    t = partes[0].rstrip() + "\n" + aviso + "\n## " + partes[1] if len(partes) == 2 else t + aviso
    (destino / "SKILL.md").write_text(t, encoding="utf-8")
    log(f"SKILL.md ({len(t)} bytes, {len(t.splitlines())} líneas)")


def readme(destino, repo, n_ficheros):
    titulo("README")
    t = f"""# Sistema de diseño IAvanza

El sistema de diseño de **IAvanza** y de la co-marca **Enlata × IAvanza**, completo: los
tokens, las tipografías, los logotipos, los generadores de cada pieza y una auditoría de
marca que corre sola en cada cosa que se produce.

No es una guía de estilo en PDF. Es un motor: escribes un guion en texto y sale el flyer,
el carrusel, el deck, el certificado o el correo, con la marca ya puesta y ya comprobada.

```bash
python3 build.py doctor      # ¿tengo lo que hace falta?
python3 build.py             # regenera el sistema entero
python3 flyer.py --plantilla # un flyer de ejemplo para ver la forma
```

## Qué trae

| | |
|---|---|
| **Fuente de verdad** | `tokens/tokens.json` — un solo fichero. Todo lo demás se genera de ahí |
| **Especificación** | [`DESIGN.md`](DESIGN.md) — la larga, con el por qué de cada decisión |
| **Por dónde empezar** | [`LEEME.md`](LEEME.md) |
| **Qué hay y dónde** | [`INVENTARIO.md`](INVENTARIO.md) |
| **Lo que está sin cerrar** | [`DECISIONES.md`](DECISIONES.md) |
| **Auditoría** | `auditoria.py` — 14 reglas duras, corre en cada pieza |

## Instalarlo como plugin de Claude Code

Dentro de Claude Code:

```
/plugin marketplace add {repo}
/plugin install iavanza@enlata
```

A partir de ahí pides «un flyer para el taller del jueves» y sale del sistema. Para
actualizarlo, `/plugin marketplace update enlata`.

Si prefieres tenerlo como carpeta y editarlo:

```bash
git clone https://github.com/{repo}.git ~/.claude/skills/iavanza
```

Se carga solo en la sesión siguiente, y lo que edites es lo que usa.

## Usarlo para TU marca

Está pensado para eso. Cambia `tokens/tokens.json` —los colores, las tipografías, los
formatos— sustituye el contenido de `logo/` por el tuyo, y corre `python3 build.py`. Los
generadores no tienen ni un color a mano: todos leen de los tokens.

Tu contacto va en `tokens/contacto.local.json` (copia el `.ejemplo` que está al lado). Ese
fichero no entra en git, así que cada persona tiene el suyo.

## Licencia

**El código y la documentación: MIT.** Cógelo y haz lo que quieras.

**La marca: no.** Los logotipos de Enlata y de IAvanza que están en `logo/`, `co-marca/` y
`overlays/` son marcas de la Fundación Enlata. Están aquí para que el sistema funcione y se
pueda auditar, no para que se usen en material de terceros ni para producir piezas que
parezcan de la Fundación. Lee [`LICENSE`](LICENSE), que lo dice con precisión.

Las tipografías (Archivo y Poppins) son SIL Open Font License 1.1, con su licencia al lado
en `fuentes/`.

## Lo que este repo NO trae

- **El contacto real.** Está con valores de ejemplo.
- **Los nombres de las personas** de cada comunidad. Son voluntarios y nadie les preguntó.
- **Las secciones de Fotografía y Co-marca son propuestas**, no norma cerrada: las escribió
  Claude a partir de lo que ya se hacía y el diseñador de la marca aún no las ha revisado.

---

{n_ficheros} ficheros · generado con `python3 empaquetar.py` desde el taller.
"""
    (destino / "README.md").write_text(t, encoding="utf-8")
    log(f"README.md ({len(t.splitlines())} líneas)")


# ─────────────────────────────────────────────── 5 · la puerta

def puerta(destino, personas):
    """⚠️ La lista de nombres se le PASA al escáner, leída del taller.

    El 9-ago-2026 no se le pasaba, y el escáner la sacaba del `tokens.json` de la carpeta que
    estaba auditando — la misma que `sanear()` acaba de vaciar. Resultado: 0 nombres que
    buscar, la regla `persona` no se construía, «✓ nada que no deba salir», y 5 nombres reales
    publicados. El escáner ya falla solo si le faltan los nombres, pero pasárselos es lo que
    hace que la comprobación exista.
    """
    titulo("la puerta: ¿se puede publicar esto?")
    lista = RAIZ / "_salida" / "_nombres-a-proteger.json"
    lista.parent.mkdir(parents=True, exist_ok=True)
    lista.write_text(json.dumps(sorted(personas), ensure_ascii=False), encoding="utf-8")
    log(f"nombres que el escáner va a buscar: {len(personas)} (leídos del taller)")
    r = subprocess.run([sys.executable, str(RAIZ / "prepublicar.py"), str(destino),
                        "--nombres", str(lista)], capture_output=True, text=True)
    print(r.stdout, end="")
    if r.returncode != 0:
        print(r.stderr, end="")
        raise SystemExit("\n✗ NO se publica. El escáner encontró algo que no debe salir.\n"
                         "  Arréglalo en el taller (o añade el puntero a "
                         "`tokens.meta.privado`) y vuelve a empaquetar.\n")
    return True


def caras(destino):
    """El escáner no lee dentro de las imágenes. Esto sí, con Vision."""
    titulo("¿alguna imagen lleva una cara?")
    try:
        sys.path.insert(0, str(RAIZ))
        import encuadre
    except ImportError as e:
        log(f"⚠ NO COMPROBADO: no pude cargar encuadre.py ({e})")
        return None
    fuera = ("logo/", "iconos/", "overlays/", "patrones/", "_salida", "_derivados")
    imgs = [f for f in sorted(destino.rglob("*"))
            if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
            and not any(x in f.relative_to(destino).as_posix() for x in fuera)]
    con, motivos = [], set()
    for f in imgs:
        try:
            cs = encuadre.caras(str(f))
        except Exception as e:
            motivos.add(str(e)[:60]); continue
        m = encuadre.vision_motivo()
        if cs:
            con.append((f.relative_to(destino).as_posix(), len(cs)))
        elif m:
            motivos.add(m)
    if motivos:
        log(f"⚠ NO COMPROBADO en algunas: {' · '.join(sorted(motivos))[:120]}")
    if con:
        log(f"⚠ {len(con)} imagen(es) CON CARA — ¿tienes permiso de esas personas?")
        for r, n in con[:6]:
            log(f"    {n} cara(s)  {r}")
    else:
        log(f"✓ ninguna de las {len(imgs)} imágenes revisadas lleva una cara")
    return con


# ─────────────────────────────────────────────── 6 · contar

def contar(destino, esperados):
    titulo("cuentas")
    reales = [f for f in destino.rglob("*") if f.is_file()
              and "__pycache__" not in f.parts and ".git" not in f.parts]
    peso = sum(f.stat().st_size for f in reales)
    log(f"{len(reales)} ficheros · {peso / 1048576:.1f} MB")
    # 4 manifiestos y documentos que añade este script, más lo que genera el build de dentro
    if len(reales) < esperados:
        log(f"⚠ ESPERABA AL MENOS {esperados} (los copiados) y hay {len(reales)}. "
            f"Algo se perdió: mira la salida del build.")
    return len(reales), peso


def main():
    ap = argparse.ArgumentParser(
        description="Arma el repo público del sistema de diseño. NO publica nada.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--destino", default=str(RAIZ / "_salida" / "iavanza-publico"))
    ap.add_argument("--repo", default="TU-USUARIO/iavanza-design-system",
                    help="El owner/repo de GitHub. Va en los manifiestos y en el README")
    ap.add_argument("--autor", default="Fundación Enlata")
    ap.add_argument("--version", default="")
    ap.add_argument("--sin-logos", action="store_true", dest="sin_logos",
                    help="Deja fuera logo/ y co-marca/. El sistema genera, pero sin la marca")
    a = ap.parse_args()

    destino = Path(a.destino).expanduser().resolve()
    version = a.version or json.loads(
        (RAIZ / "tokens" / "tokens.json").read_text(encoding="utf-8"))["meta"]["version"]

    print(f"\n\033[1m╭─ empaquetando el sistema de diseño IAvanza\033[0m")
    print(f"│  desde  {RAIZ}")
    print(f"│  hacia  {destino}")
    print(f"│  repo   {a.repo}  ·  v{version}")
    print(f"╰─ NO publica nada: al final te doy los comandos\n")

    n = copiar(destino)
    if a.sin_logos:
        titulo("quitando la marca (--sin-logos)")
        for d in ("logo", "co-marca", "overlays"):
            if (destino / d).exists():
                shutil.rmtree(destino / d)
                log(f"fuera {d}/")
    # ⚠️ EL ORDEN. Todo lo que se ESCRIBE va antes de sanear, y regenerar va después.
    #   · `skill_md` antes: el 9-ago-2026 estaba después, así que `SKILL.md` se escribía ya
    #     saneada la carpeta y nadie lo tocaba — salió publicado con un nombre real dentro.
    #   · `regenerar` después: si va antes, los 47 ficheros que llevan el contacto horneado
    #     salen con el dato real y el saneo sólo arregla tokens.json.
    manifiestos(destino, a.repo, a.autor, version)
    skill_md(destino, a.repo)
    # El número se escribe más abajo, cuando ya es cierto. Aquí va un 0 a propósito.
    readme(destino, a.repo, 0)
    sanear(destino)
    regenerar(destino)
    caras(destino)
    puerta(destino, personas_del_taller())
    n_final, _ = contar(destino, n)

    # ⚠️ LA CIFRA DEL README SE ESCRIBE AQUÍ, y no en `readme()`, por dos motivos medidos:
    #   · `readme()` corre ANTES de `regenerar` —tiene que ser antes de `sanear`, o se publica
    #     sin sanear, que es la fuga del 9-ago con `SKILL.md`—, así que allí cuenta el paquete a
    #     medio armar: decía 554 con 600 ficheros dentro.
    #   · y su `rglob` contaba además los objetos internos de `.git`, que crecen solos: 1155 el
    #     9-ago y 1209 el 17-ago sin haber añadido un solo fichero.
    # El único instante en que el número es cierto es después de `contar`. Se sustituye SÓLO el
    # número, así que este paso no puede introducir nada que el saneo no haya visto ya.
    rm = destino / "README.md"
    txt, k = re.subn(r"^\d+ ficheros · generado", f"{n_final} ficheros · generado",
                     rm.read_text(encoding="utf-8"), flags=re.M)
    if k != 1:
        raise SystemExit(f"No pude escribir la cuenta en el README: {k} coincidencias, "
                         f"esperaba 1. Si cambió el texto de `readme()`, ajusta este patrón.")
    rm.write_text(txt, encoding="utf-8")
    log(f"README: {n_final} ficheros (la cifra real, escrita al final)")

    print(f"\n\033[1m╭─ listo, y sin publicar\033[0m")
    print(f"│  {destino}")
    print(f"│")
    print(f"│  Lo que falta lo haces tú, porque es irreversible:")
    print(f"│    cd {destino}")
    print(f"│    git init -b main && git add -A")
    print(f'│    git commit -m "Sistema de diseño IAvanza"')
    print(f"│    gh repo create {a.repo} --public --source=. --push")
    print(f"│")
    print(f"│  Y para comprobar el plugin antes de subirlo:")
    print(f"│    claude plugin validate {destino} --strict")
    print(f"╰─\n")


if __name__ == "__main__":
    main()
