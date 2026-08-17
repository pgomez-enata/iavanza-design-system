#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
correo.py — los correos de la convocatoria, con el sistema de IAvanza.

    python3 correo.py                     # los siete correos, en sus tres formas
    python3 correo.py --solo A            # sólo el acuse de recibo
    python3 correo.py --comarca           # cabecera con el lockup Enlata × IAvanza
    python3 correo.py --base-url https://…  # dónde vivirán los PNG

El texto NO vive aquí. Vive en 03_CORREOS.md, dentro del proyecto GEW, que es la misma
fuente de la que sale el PDF de referencia. Si el texto cambia allí, cambia en los dos
sitios y no hay dos copias que se desincronicen.

SALE ESTO, y cada archivo existe por una razón:

  correo-X-*.html               ← PLANTILLA con los {{ }} intactos. Cabecera como imagen.
  correo-X-*--sin-imagenes.html ← PLANTILLA sin una sola <img>. La que se puede enviar HOY.
  correo-X-*.txt                ← PLANTILLA en texto plano, escrita, no derivada.
  _vista-previa/*               ← lo mismo pero relleno con datos de ejemplo, SÓLO para mirar.
  asuntos-y-preheaders.tsv      ← los ocho asuntos con su largo, para revisarlos de un vistazo.
  _previsualizacion.html        ← los siete juntos, para mirarlos sin abrir siete pestañas.
  subir/gew-cabecera-*.png      ← lo único que hay que subir a un servidor.
  apps-script/Codigo.gs         ← el envío automático del acuse desde Google Forms.
  COMO-ENVIAR.md                ← el paso a paso para quien no programa.

⚠️ POR QUÉ NO SE PARECE AL RESTO DEL SISTEMA
El resto del sistema dibuja con Pillow y convierte el texto a trazo (DESIGN.md §4.3).
Aquí no se puede: en un correo el texto tiene que ser texto de verdad, para que se pueda
copiar, para que el enlace se pueda pulsar y para que escale con la tipografía del lector.
firma.py ya declaró esa excepción y esta pieza la hereda.

⚠️ POR QUÉ TABLAS Y NO div
Outlook de Windows no dibuja con un motor de navegador: dibuja con el de Word. Ahí no hay
flex ni grid. Toda la maqueta va en <table> anidadas, que es lo único que entienden los
seis clientes que importan.

⚠️ POR QUÉ NO HAY @font-face
Gmail no carga tipografías web, y además borra el bloque <style> entero cuando encuentra
una regla @ anidada. Se pierde Archivo y se gana que el correo no se rompa. La pila
empieza por Archivo por si el lector la tiene instalada, y cae en Arial, que es lo que
va a renderizar en la práctica.

⚠️ PESO DEL TITULAR: 700, NO 800
tokens.json dice 800 para titulares, y eso vale para las piezas vectoriales, que empotran
la fuente. Aquí quien pinta es Arial, que sólo tiene 400 y 700: pedir 800 dispara la
negrita sintética y el motor de Word la redondea de forma impredecible.
"""
import argparse
import html as _html
import re
import subprocess
import sys
from pathlib import Path

from piezas import PRIM, RAIZ, contacto

# Contacto en UN solo sitio: `tokens.contacto`, pisable con `tokens/contacto.local.json`.
# Antes estaba a mano en cada uno de los sitios de abajo (8-ago-2026).
_C = contacto()

# ── Paleta. Sale de tokens.json vía piezas.py; aquí no se escribe ningún hex a mano ────
AZUL   = PRIM["azul"]           # #0262E5 — blanco encima 5.41:1
INK    = PRIM["ink"]            # #353535 — texto
SLATE  = PRIM["slate"]          # #3F566D — texto secundario
VELO   = PRIM["gris-velo"]      # #F3F4F4 — lienzo de la página y bloques de aviso
CLARO  = PRIM["gris-claro"]     # #E8EFEF — bordes y tarjetas de datos
CIAN   = PRIM["cian"]           # #71DFE2 — SÓLO superficie. Nunca en color:
BLANCO = PRIM["blanco"]

# La pila arranca por Archivo por si acaso, pero quien pinta es Arial.
PILA = "Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif"

ANCHO   = 600     # el ancho que sobrevive en todos los clientes
PADDING = 24      # deja una columna de texto de 552 px

# ⚠️ El texto de los correos NO vive en el sistema: vive en el proyecto de la convocatoria.
# Esta era la única ruta absoluta que quedaba en todo el sistema —apuntaba a la carpeta de
# Descargas de quien lo escribió— y en cualquier otra máquina no existe. Ahora se resuelve así:
#   1. --texto RUTA
#   2. la variable de entorno IAVANZA_TEXTO_GEW
#   3. los sitios donde ha estado ese proyecto, el reorganizado primero
# Si no está en ninguno, el script lo dice con las rutas que probó, en vez de reventar con un
# FileNotFoundError que no explica nada.
CANDIDATOS_GEW = [
    Path.home() / "Desktop/claude expririences/02 Fuentes/05 GEW 2026/Convocatoria_Actividades/fuentes",
    Path.home() / "Desktop/claude expririences/05 GEW 2026/Convocatoria_Actividades/fuentes",
    Path.home() / "Downloads/Organizado/05 GEW 2026/Convocatoria_Actividades/fuentes",
]


def dir_texto(ruta=None):
    """La carpeta con 03_CORREOS.md, o None si no aparece. No lanza: lo decide quien llama."""
    import os
    if ruta:
        return Path(ruta).expanduser()
    if os.environ.get("IAVANZA_TEXTO_GEW"):
        return Path(os.environ["IAVANZA_TEXTO_GEW"]).expanduser()
    return next((d for d in CANDIDATOS_GEW if (d / "03_CORREOS.md").exists()), None)


GEW = dir_texto() or CANDIDATOS_GEW[0]
FUENTE_TEXTO = GEW / "03_CORREOS.md"
SALIDA = RAIZ / "plantillas" / "correo-gew"
BASE_URL = "https://www.enlata.do/assets/img/gew2026"

# Nombre de archivo de cada correo. La letra sola no dice nada dentro de una carpeta.
NOMBRES = {
    "A": "correo-A-acuse", "B": "correo-B-aprobada", "C": "correo-C-falta-info",
    "D": "correo-D-lista-espera", "E": "correo-E-no-incluida",
    "F": "correo-F-materiales", "G": "correo-G-cierre",
}

# Valores de ejemplo. Sirven para la previsualización y como diccionario por defecto del
# Apps Script. No son datos reales: son plausibles, para poder ver el correo montado.
EJEMPLO = {
    "NOMBRE": "el diseñador", "NOMBRE_ACTIVIDAD": "Hackatón de Movilidad Eléctrica",
    "FECHA": "jueves 19 de noviembre", "FECHA_NOTIFICACION": "28 de agosto",
    "NIVEL": "2", "NOMBRE_NIVEL": "Cobertura ligera",
    "COORDINADOR": _C.get("nombre", ""), "CONTACTO_COORDINADOR": _C.get("telefono", ""),
    "FECHA_MATERIALES": "29 de octubre", "FECHA_REUNION": "5 de noviembre",
    "FECHA_LIMITE": "15 de septiembre", "PROXIMO_CORTE": "15 de octubre",
    "N": "2", "FECHAS_LIBRES": "el 17 o el 18 de noviembre",
    "RAZON": "la fecha que pediste ya tiene tres actividades del mismo formato.",
    "DIAS": "30", "LINK_TDR": "https://www.enlata.do/gew",
    "LINK_CARPETA": "https://www.enlata.do/gew", "LINK_CIERRE": "https://www.enlata.do/gew",
    "LISTA_SERVICIOS": "- Sistema de registro y control de asistencia\n"
                       "- Un recap y un clip editados\n"
                       "- Tu actividad en el calendario y en la difusión del movimiento\n"
                       "- Kit de plantillas de diseño\n"
                       "- Reporte de tu actividad y ficha en el Libro de Impacto",
    "LISTA_FALTANTES": "- La fecha tentativa\n- Quién es el responsable del día del evento\n"
                       "- Si necesitas lugar o lo tienes resuelto",
    "SI_TRANSMISION: checklist técnico confirmado por el lugar — internet, audio, energía, permiso de grabación":
        "Checklist técnico confirmado por el lugar: internet, audio, energía y permiso de grabación",
}

FIRMA = [
    ("Mesa de Articulación GEW 2026 · RD", 16, 22, 700, INK, None),
    ("Fundación Enlata × IAvanza Media", 14, 20, 400, SLATE, None),
    (f"{_C.get('nombre','')} · {_C.get('correo','')} · WhatsApp {_C.get('telefono','')}",
     14, 20, 400, SLATE, "correo"),
    (f"{_C.get('correo_institucional','')} · {_C.get('web','')}", 14, 20, 400, SLATE, "correo"),
    ("Semana Global de Emprendimiento 2026 · del 31 de octubre al 30 de noviembre, "
     "semana núcleo del 16 al 20", 13, 20, 400, SLATE, None),
]


# ════════════════════════════════════════════════════ 1 · leer el markdown
def _cortar_bloques(md):
    """Parte 03_CORREOS.md en {letra: {asunto, preheader, cuerpo}}."""
    correos = {}
    # Cada correo empieza con «# X · Título». La H no tiene :::mail y se trata aparte.
    for m in re.finditer(r"^# ([A-H]) · (.+?)$(.*?)(?=^# [A-H] · |^---\s*$\n^# |\Z)",
                         md, re.M | re.S):
        letra, titulo, resto = m.group(1), m.group(2), m.group(3)
        asunto = re.search(r"^\*\*Asunto:\*\* (.+?)$", resto, re.M)
        pre    = re.search(r"^\*\*Preheader:\*\* (.+?)$", resto, re.M)
        # El antetítulo y el titular son el texto MÁS GRANDE del correo. Estaban escritos a
        # mano aquí dentro, que es justo lo que el encabezado de este archivo dice que no
        # debe pasar: editar la fuente de verdad no los cambiaba. Ahora salen de ella.
        ante = re.search(r"^\*\*Antetítulo:\*\* (.+?)$", resto, re.M)
        tit  = re.search(r"^\*\*Titular:\*\* (.+?)$", resto, re.M)
        # ⚠️ El cuantificador va CODICIOSO a propósito. Con `.*?` la expresión cierra el
        # bloque en el primer `:::` que encuentra, que es el que cierra un `:::aviso`
        # anidado — y todo lo que venga después (medio correo y el botón) se pierde en
        # silencio. Pasó de verdad: A, C, D y F salieron truncados. Como `resto` ya está
        # acotado a un solo correo, el último `:::` de la sección es siempre el bueno.
        cuerpo = re.search(r"^:::mail\s*$(.*)^:::\s*$", resto, re.M | re.S)
        correos[letra] = {
            "titulo":    re.sub(r"\*(.+?)\*", r"\1", titulo).strip(),
            "asunto":    asunto.group(1).strip() if asunto else "",
            "preheader": pre.group(1).strip() if pre else "",
            "antetitulo": ante.group(1).strip() if ante else "",
            "titular":   tit.group(1).strip() if tit else "",
            "cuerpo":    cuerpo.group(1).strip() if cuerpo else "",
            "crudo":     resto,
        }
    return correos


def _sustituir(txt, valores):
    """Reemplaza {{MARCADOR}} por su valor de ejemplo. Si no hay valor, deja el marcador
    visible: es preferible que salte a la vista antes de enviarlo a que pase inadvertido."""
    def rep(m):
        return valores.get(m.group(1).strip(), "{{" + m.group(1).strip() + "}}")
    return re.sub(r"\{\{(.+?)\}\}", rep, txt)


def _en_linea(txt, sobre=BLANCO):
    """Negrita, cursiva y enlaces. Nada más: cuanto menos HTML, menos se rompe.

    El color del enlace va SIEMPRE en línea. Sin él, cada cliente lo pinta con su propio
    azul de navegador y el correo deja de ser de la marca. Y sobre gris claro el azul se
    queda en 4.64:1, así que ahí el enlace va en ink subrayado: la señal deja de depender
    del color."""
    color = AZUL if sobre in (BLANCO, VELO) else INK
    t = _html.escape(txt, quote=False)
    t = re.sub(r"\[(.+?)\]\((.+?)\)",
               lambda m: f'<a href="{m.group(2)}" style="color:{color};text-decoration:underline">'
                         f'{m.group(1)}</a>', t)
    # La negrita hereda el color de su contenedor cuando ese contenedor ya lo fija (las
    # etiquetas de la tabla van en slate): forzar ink aquí las repintaba y el token no
    # llegaba a verse. Sobre blanco sí conviene fijarlo, que es el caso normal.
    negrita = INK if sobre in (BLANCO, VELO) else "inherit"
    t = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="font-weight:700;color:{negrita}">\1</strong>', t)
    t = re.sub(r"(?<![\w*])\*([^*]+?)\*(?![\w*])", r"<em>\1</em>", t)
    return t


# ════════════════════════════════════════════════════ 2 · los bloques
def _fila(contenido):
    return f'<tr><td style="padding:0">{contenido}</td></tr>'


def _p(txt, sobre=BLANCO):
    return (f'<p style="margin:0 0 16px;font-family:{PILA};font-size:16px;line-height:26px;'
            f'color:{INK};text-align:left">{_en_linea(txt, sobre)}</p>')


def _h2(txt):
    return (f'<h2 style="margin:24px 0 8px;font-family:{PILA};font-size:20px;line-height:26px;'
            f'font-weight:700;color:{INK}">{_en_linea(txt)}</h2>')


def _lista(items, ordenada=False, sobre=BLANCO):
    et = "ol" if ordenada else "ul"
    li = "".join(
        f'<li style="font-family:{PILA};font-size:16px;line-height:26px;color:{INK};'
        f'padding-bottom:8px;mso-margin-bottom-alt:8px;'
        f'mso-line-height-rule:exactly">{_en_linea(x, sobre)}</li>' for x in items)
    return f'<{et} style="margin:0 0 16px;padding:0 0 0 22px">{li}</{et}>'


def _aviso(bloques):
    """Filete azul + fondo gris. El borde de 1 px NO es decorativo: cuando un cliente
    invierte los colores en modo oscuro, el gris y el blanco quedan indistinguibles y el
    bloque desaparece. El borde lo mantiene visible pase lo que pase."""
    dentro = "".join(bloques)
    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="margin:0 0 16px"><tr>'
        f'<td width="4" bgcolor="{AZUL}" style="width:4px;font-size:1px;line-height:1px">&nbsp;</td>'
        f'<td bgcolor="{VELO}" style="padding:16px 20px;border:1px solid {CLARO};border-left:0">'
        f'{dentro}</td></tr></table>')


def _tabla_datos(filas, encabezados=None, titulo=None):
    """Las dos tablas del correo B son DATOS, no maqueta: llevan <caption> visible y
    <th scope>. Por eso son las únicas dos tablas del paquete sin role="presentation"."""
    cap = (f'<caption style="caption-side:top;text-align:left;margin:0 0 8px;'
           f'font-family:{PILA};font-size:20px;line-height:26px;font-weight:700;color:{INK}">'
           f'{_html.escape(titulo)}</caption>') if titulo else ""
    # El separador va en BLANCO, no en gris claro: los bordes eran del mismo color que el
    # fondo de la tabla (#E8EFEF sobre #E8EFEF = 1.00:1) y la tabla se leía como una losa
    # plana, sin una sola línea. Es lo único que el correo B tiene que comunicar de un vistazo.
    LINEA = BLANCO
    et_lab = (f'font-family:{PILA};font-size:13px;line-height:18px;font-weight:700;'
              f'text-transform:uppercase;letter-spacing:.06em;color:{SLATE}')
    et_val = f'font-family:{PILA};font-size:16px;line-height:24px;color:{INK}'
    out = []
    if encabezados:
        out.append("<tr>" + "".join(
            f'<th scope="col" align="left" style="padding:12px 20px;background-color:{CLARO};'
            f'border-bottom:2px solid {LINEA};'
            f'{et_lab}">{_en_linea(h, CLARO)}</th>' for h in encabezados) + "</tr>")
        for f in filas:
            out.append("<tr>" + "".join(
                f'<td align="left" style="padding:12px 20px;border-top:1px solid {LINEA};'
                f'{et_val}">{_en_linea(c, CLARO)}</td>' for c in f) + "</tr>")
    else:
        for f in filas:
            out.append(
                f'<tr><th scope="row" align="left" style="padding:12px 20px;'
                f'border-top:1px solid {CLARO};{et_lab}">{_en_linea(f[0], CLARO)}</th>'
                f'<td align="left" style="padding:12px 20px;border-top:1px solid {LINEA};'
                f'{et_val}">{_en_linea(f[1], CLARO)}</td></tr>')
    return (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'bgcolor="{CLARO}" style="margin:0 0 16px;background-color:{CLARO};'
            f'border:1px solid {CLARO}">{cap}{"".join(out)}</table>')


def _href(u):
    """Deja el href utilizable. En los `mailto:` el asunto lleva el nombre de la actividad,
    que trae espacios y acentos: si va crudo dentro de la query, el enlace queda malformado.
    Se codifica sólo la parte de la consulta; la ruta y los marcadores {{ }} se respetan."""
    if "?" not in u:
        return _html.escape(u, quote=True)
    from urllib.parse import quote
    base, q = u.split("?", 1)
    partes = []
    for par in q.split("&"):
        if "=" in par:
            k, v = par.split("=", 1)
            # `safe` deja pasar el % ya escrito en la fuente y las llaves del marcador
            partes.append(k + "=" + quote(v, safe="%{}"))
        else:
            partes.append(par)
    return _html.escape(base + "?" + "&".join(partes), quote=True)


def _boton(texto, href):
    """Sin VML. La esquina redondeada se pierde en el Outlook clásico de Windows y no pasa
    nada: el sistema no tiene ningún token de radio, así que una esquina cuadrada no
    contradice a la marca. Lo que sí importa —color, tamaño, área de pulsación— aguanta
    en todos los clientes. 14 px de padding vertical sobre 20 px de línea = 48 px de alto,
    por encima del mínimo de WCAG."""
    return (
        f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="left" '
        f'style="margin:8px 0 24px"><tr>'
        f'<td bgcolor="{AZUL}" style="background-color:{AZUL};border-radius:8px;'
        f'padding:14px 28px">'
        f'<a href="{href}" style="display:inline-block;font-family:{PILA};font-size:16px;'
        f'line-height:20px;font-weight:700;color:{BLANCO};text-decoration:none">'
        f'{_html.escape(texto)}</a></td></tr></table>'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
        f'<tr><td height="8" style="font-size:1px;line-height:1px">&nbsp;</td></tr></table>')


# ════════════════════════════════════════════════════ 3 · markdown → bloques HTML
def _cuerpo_html(md):
    """Convierte el cuerpo de un correo. Reconoce lo que los ocho correos usan de verdad:
    párrafo, encabezado, lista, lista numerada, tabla, bloque de aviso y botón. Nada más;
    un parser genérico aquí sería código que nadie ejecuta."""
    out, i = [], 0
    lineas = md.split("\n")
    while i < len(lineas):
        ln = lineas[i]
        s = ln.strip()

        if not s:
            i += 1
            continue

        # bloque de aviso
        if s == ":::aviso":
            dentro, i = [], i + 1
            while i < len(lineas) and lineas[i].strip() != ":::":
                dentro.append(lineas[i]); i += 1
            i += 1
            # dentro del aviso el fondo es VELO: el enlace sigue en azul (11.13:1 de texto)
            trozos = _cuerpo_html("\n".join(dentro))
            # el último párrafo del aviso no lleva margen inferior
            if trozos: trozos[-1] = trozos[-1].replace("margin:0 0 16px", "margin:0")
            out.append(_aviso(trozos))
            continue

        # botón: un párrafo que es SÓLO un enlace
        mb = re.fullmatch(r"\[(.+?)\]\((.+?)\)", s)
        if mb:
            out.append(_boton(mb.group(1), mb.group(2)))
            i += 1
            continue

        # tabla
        if s.startswith("|") and i + 1 < len(lineas) and re.fullmatch(r"\|[\s\-:|]+\|", lineas[i + 1].strip()):
            cab = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            filas = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                filas.append([c.strip() for c in lineas[i].strip().strip("|").split("|")])
                i += 1
            # Una tabla de datos necesita <caption> visible, y el texto de esa leyenda ya
            # suele estar escrito justo encima como encabezado de sección. Si es así se
            # ABSORBE en vez de inventar otro: si no, el correo dice dos veces lo mismo
            # una línea debajo de la otra. Pasó de verdad en el correo B.
            titulo = "Datos de tu actividad"
            if out and out[-1].startswith("<h2"):
                titulo = re.sub(r"<[^>]+>", "", out.pop())
            # una cabecera vacía significa «esto es clave-valor», no una tabla con columnas
            if all(not c for c in cab):
                out.append(_tabla_datos(filas, titulo=titulo))
            else:
                out.append(_tabla_datos(filas, encabezados=cab, titulo=titulo))
            continue

        # lista numerada
        if re.match(r"^\d+\. ", s):
            items = []
            while i < len(lineas) and re.match(r"^\d+\. ", lineas[i].strip()):
                items.append(re.sub(r"^\d+\. ", "", lineas[i].strip())); i += 1
            out.append(_lista(items, ordenada=True))
            continue

        # lista con viñetas
        if s.startswith("- "):
            items = []
            while i < len(lineas) and lineas[i].strip().startswith("- "):
                items.append(lineas[i].strip()[2:]); i += 1
            out.append(_lista(items))
            continue

        # párrafo que es sólo un titular en negrita → encabezado de sección
        mh = re.fullmatch(r"\*\*(.+?)\*\*", s)
        if mh and len(s) < 90 and not s.rstrip("*").endswith("."):
            out.append(_h2(mh.group(1)))
            i += 1
            continue

        # párrafo normal (puede ocupar varias líneas seguidas)
        pars = [s]
        i += 1
        while i < len(lineas) and lineas[i].strip() and not re.match(
                r"^(\||\d+\. |- |:::)", lineas[i].strip()):
            pars.append(lineas[i].strip()); i += 1
        out.append(_p(" ".join(pars)))
    return out


# ════════════════════════════════════════════════════ 4 · el envoltorio
def _preheader(texto):
    """El texto que Gmail enseña en la bandeja detrás del asunto. Sin él, el cliente coge
    lo primero que encuentre en el HTML, que suele ser «Ver este correo en el navegador».
    El segundo div de caracteres invisibles evita que el cliente rellene el hueco con el
    principio del cuerpo."""
    relleno = "&#847;&zwnj;&nbsp;" * 60
    oculto = ("display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;"
              "opacity:0;overflow:hidden;mso-hide:all")
    return (f'<div style="{oculto}">{_html.escape(texto)}</div>'
            f'<div style="{oculto}">{relleno}</div>')


def _cabecera(con_imagen, base_url, comarca):
    if con_imagen:
        arch = "gew-cabecera-comarca.png" if comarca else "gew-cabecera-iavanza.png"
        w, h = (230, 27) if comarca else (200, 37)
        # El alt no es sólo para lectores de pantalla: es lo que se VE mientras la imagen
        # no carga, y Outlook bloquea imágenes por defecto. Sin estilo salía en negro con
        # serifas sobre el azul (3.88:1). Con blanco y la pila de la marca, 5.41:1.
        img = (f'<img src="{base_url}/{arch}" width="{w}" height="{h}" '
               f'alt="GEW 2026 · RD — Mesa de Articulación" '
               f'style="display:block;border:0;width:{w}px;height:{h}px;'
               f'font-family:{PILA};font-size:16px;line-height:20px;font-weight:700;'
               f'color:{BLANCO}" />')
    else:
        # Sin imagen la cabecera es texto blanco sobre la misma placa azul. No se degrada
        # a «nada»: se degrada a otra cosa que también es de la marca.
        img = (f'<div style="font-family:{PILA};font-size:18px;line-height:24px;'
               f'font-weight:700;color:{BLANCO};letter-spacing:.02em">GEW 2026 · RD<br />'
               f'<span style="font-size:13px;line-height:18px;font-weight:400;'
               f'color:{BLANCO}">Mesa de Articulación · Fundación Enlata × IAvanza Media</span></div>')
    return (f'<tr><td class="pad" bgcolor="{AZUL}" style="background-color:{AZUL};padding:{PADDING}px">'
            f'{img}</td></tr>')


def _titular(antetitulo, titulo):
    """La regla del sistema: el antetítulo va primero y EN AZUL, el título sigue en ink.
    En las piezas gráficas los dos colores van en la misma frase; aquí van en dos líneas,
    porque en HTML no se puede forzar que la frase corte justo donde cambia el color."""
    return (
        f'<tr><td class="pad" style="padding:32px {PADDING}px 0">'
        f'<div style="font-family:{PILA};font-size:13px;line-height:18px;font-weight:700;'
        f'text-transform:uppercase;letter-spacing:.06em;color:{AZUL}">'
        f'{_html.escape(antetitulo)}</div>'
        f'<h1 class="h1" style="margin:8px 0 0;font-family:{PILA};font-size:25px;'
        f'line-height:32px;font-weight:700;color:{INK}">{_html.escape(titulo)}</h1>'
        f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
        f'style="margin-top:16px"><tr><td width="56" height="3" bgcolor="{AZUL}" '
        f'style="width:56px;height:3px;font-size:1px;line-height:1px">&nbsp;</td></tr></table>'
        f'</td></tr>')


def _firma_html():
    filas = []
    for txt, size, lh, peso, color, tipo in FIRMA:
        t = _html.escape(txt)
        if tipo == "correo":
            t = re.sub(r"([\w.\-]+@[\w.\-]+)",
                       rf'<a href="mailto:\1" style="color:{AZUL};text-decoration:underline">\1</a>', t)
            t = re.sub(r"(?<![\w/@.])(enlata\.do)(?![\w@])",
                       rf'<a href="https://www.enlata.do" style="color:{AZUL};'
                       rf'text-decoration:underline">\1</a>', t)
            tel, wa = _C.get("telefono", ""), _C.get("whatsapp", "")
            if tel and wa:
                t = re.sub(re.escape(tel),
                           f'<a href="https://wa.me/{wa}" style="color:{AZUL};'
                           f'text-decoration:underline">{tel}</a>', t)
        filas.append(f'<div style="font-family:{PILA};font-size:{size}px;line-height:{lh}px;'
                     f'font-weight:{peso};color:{color}">{t}</div>')
    # El remate azul + cian es la geometría de firma.py traducida a los tokens de IAvanza.
    # El cian sólo puede ser superficie, nunca texto: sobre blanco da 1.57:1.
    remate = (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
              f'style="margin-bottom:16px"><tr>'
              f'<td width="96" height="4" bgcolor="{AZUL}" style="width:96px;height:4px;'
              f'font-size:1px;line-height:1px">&nbsp;</td>'
              f'<td width="32" height="4" bgcolor="{CIAN}" style="width:32px;height:4px;'
              f'font-size:1px;line-height:1px">&nbsp;</td></tr></table>')
    return (f'<tr><td class="pad" style="padding:32px {PADDING}px {PADDING}px;'
            f'border-top:1px solid {CLARO}">{remate}{"".join(filas)}</td></tr>')


def _pie():
    """Fuera de la tarjeta blanca. La Ley 172-13 no obliga a poner nada de esto DENTRO del
    correo —el deber de informar se cumple en el formulario—, así que esto es refuerzo, no
    cumplimiento. Lleva la ciudad, que sí está verificada en el pie de la web; NO lleva
    dirección postal, que no lo está, y un domicilio inventado sería peor que ninguno."""
    est = f'font-family:{PILA};font-size:13px;line-height:20px;color:{SLATE};margin:0 0 6px'
    lineas = [
        "Recibes este correo porque inscribiste una actividad en la convocatoria "
        "GEW 2026 · República Dominicana.",
        f'Responsable del tratamiento: {_C.get("org","")}, RNC {_C.get("rnc","")}, '
        f'{_C.get("ciudad","")}, República Dominicana.',
        f'Para acceder, rectificar o suprimir tus datos, escribe a '
        f'<a href="mailto:{_C.get("correo_institucional","")}" style="color:{SLATE};'
        f'text-decoration:underline">{_C.get("correo_institucional","")}</a>.',
        f'<a href="https://www.enlata.do/privacidad" style="color:{SLATE};'
        f'text-decoration:underline">Política de privacidad</a> · '
        f'Datos tratados conforme a la Ley 172-13.',
    ]
    return (f'<tr><td class="pad" style="padding:{PADDING}px">'
            + "".join(f'<p style="{est}">{l}</p>' for l in lineas) + "</td></tr>")


def _envolver(asunto, preheader, cabecera, bloques):
    cuerpo = (f'<tr><td class="pad" style="padding:{PADDING}px {PADDING}px 0">'
              + "".join(bloques) + "</td></tr>")
    # El condicional MSO da a Outlook una tabla de ancho fijo; el resto de clientes usan
    # el div con max-width, que es lo que permite que en el móvil se estreche solo.
    return f"""<!DOCTYPE html>
<html lang="es-DO" dir="ltr" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<meta http-equiv="X-UA-Compatible" content="IE=edge" />
<meta name="color-scheme" content="light" />
<meta name="supported-color-schemes" content="light" />
<title>{_html.escape(asunto)}</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch>
</o:OfficeDocumentSettings></xml>
<style>body,table,td,p,h1,h2,div,a,li{{font-family:Arial,sans-serif !important}}</style>
<![endif]-->
<style>
@media only screen and (max-width:620px){{
  .pad{{padding-left:16px !important;padding-right:16px !important}}
  .h1{{font-size:22px !important;line-height:28px !important}}
}}
</style>
</head>
<body lang="es-DO" dir="ltr" style="margin:0;padding:0;background-color:{VELO};">
{_preheader(preheader)}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{VELO}" style="background-color:{VELO}">
<tr><td align="center" style="padding:24px 8px">
<!--[if mso]><table role="presentation" width="{ANCHO}" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<div style="max-width:{ANCHO}px;margin:0 auto">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{BLANCO}" style="max-width:{ANCHO}px;background-color:{BLANCO};border:1px solid {CLARO}">
<tr><td height="6" bgcolor="{AZUL}" style="height:6px;font-size:1px;line-height:1px;background-color:{AZUL}">&nbsp;</td></tr>
{cabecera}
{cuerpo}
{_firma_html()}
</table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:{ANCHO}px">
{_pie()}
</table>
</div>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>
"""


# ════════════════════════════════════════════════════ 5 · texto plano
def _texto_plano(asunto, cuerpo_md):
    """Escrito, no derivado del HTML. MailApp exige `body` y no lo deduce del htmlBody:
    si no se le pasa, el que lea el correo en texto plano recibe una página en blanco."""
    t = cuerpo_md
    t = re.sub(r"^:::aviso\s*$", "", t, flags=re.M)
    t = re.sub(r"^:::\s*$", "", t, flags=re.M)
    # ⚠️ El separador se borra ANTES de convertir las filas. Al revés, «|---|---|» ya se ha
    # convertido en «  --- · ---» y no le quedan tuberías que reconocer: salía impreso.
    t = re.sub(r"^\s*\|[\s\-:|]+\|\s*$", "", t, flags=re.M)
    t = re.sub(r"^\|.*\|$", lambda m: "  " + " · ".join(
        c.strip() for c in m.group(0).strip("|").split("|") if c.strip()), t, flags=re.M)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1: \2", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<![\w*])\*([^*]+?)\*(?![\w*])", r"\1", t)
    t = re.sub(r"^- ", "  · ", t, flags=re.M)
    t = re.sub(r"\n{3,}", "\n\n", t)
    firma = "\n".join(x[0] for x in FIRMA)
    t = t.replace("{{FIRMA}}", "-- \n" + firma)
    pie = ("\n\n---\nRecibes este correo porque inscribiste una actividad en la convocatoria "
           "GEW 2026 · República Dominicana.\n"
           f"Responsable: {_C.get('org','')}, RNC {_C.get('rnc','')}. "
           f"Bajas y rectificaciones: {_C.get('correo_institucional','')}\n"
           "Política de privacidad: https://www.enlata.do/privacidad\n"
           "Datos tratados conforme a la Ley 172-13.")
    return asunto + "\n" + "=" * len(asunto) + "\n\n" + t.strip() + pie + "\n"


# ════════════════════════════════════════════════════ 6 · el PNG de la cabecera
def _rasterizar(comarca=False):
    """El lockup en blanco, sobre placa azul QUEMADA en el propio píxel.

    ⚠️ La placa no es decoración. Un PNG con transparencia desaparece si el cliente ignora
    el bgcolor de la celda, y uno con fondo blanco se convierte en un parche brillante
    cuando el cliente invierte los colores. Con el azul dentro de la imagen, las tres
    estrategias de inversión que usan Gmail, Apple Mail y Outlook lo dejan intacto:
    reescriben color CSS, no píxeles."""
    if not SALIDA.exists():
        SALIDA.mkdir(parents=True)
    dst_dir = SALIDA / "subir"
    dst_dir.mkdir(exist_ok=True)
    if comarca:
        src, w, h, nombre = RAIZ / "co-marca" / "lockup-enlata-x-iavanza-blanco.svg", 460, 54, "gew-cabecera-comarca.png"
    else:
        src, w, h, nombre = RAIZ / "logo" / "iavanza-lockup-blanco.svg", 400, 74, "gew-cabecera-iavanza.png"
    if not src.exists():
        print(f"  ⚠️  no está {src.name}: no se genera {nombre}")
        return None
    dst = dst_dir / nombre
    tmp = dst_dir / ("_" + nombre)
    try:
        subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", str(tmp), str(src)],
                       check=True, capture_output=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"  ⚠️  rsvg-convert falló ({e}); la cabecera va en texto")
        return None
    from PIL import Image
    marca = Image.open(tmp).convert("RGBA")
    placa = Image.new("RGBA", marca.size, tuple(int(AZUL[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    placa.alpha_composite(marca)
    placa.convert("RGB").save(dst, "PNG", optimize=True)
    tmp.unlink()
    return dst


# ════════════════════════════════════════════════════ 7 · main
def _antetitulo(letra):
    return {"A": "Acuse de recibo", "B": "Actividad aprobada", "C": "Falta información",
            "D": "Lista de espera", "E": "Nuestra respuesta", "F": "Faltan 21 días",
            "G": "Cierre"}[letra]


def _titulo_corto(letra):
    return {"A": "Recibimos tu actividad", "B": "Entras al calendario oficial",
            "C": "Nos falta poco para evaluarla", "D": "Tu actividad, en lista de espera",
            "E": "Nuestra respuesta sobre tu actividad", "F": "Necesitamos tus materiales",
            "G": "Cerremos con datos"}[letra]


def _apps_script(correos, base_url):
    """El envío automático del acuse. Se genera desde aquí para que el diccionario de
    marcadores no se separe nunca del que usan las plantillas."""
    d = SALIDA / "apps-script"
    d.mkdir(exist_ok=True)
    # ⚠️ NO se rellenan aquí los datos de la persona (nombre, actividad, fechas). Si una
    # columna del formulario falta, tiene que verse «{{NOMBRE}}» en el correo y saltar a la
    # vista, no salir un nombre plausible que nadie detecta. Sólo van por defecto los datos
    # que son iguales para todos.
    FIJOS = ("FECHA_NOTIFICACION", "LINK_TDR", "LINK_CARPETA", "LINK_CIERRE")
    defectos = ",\n  ".join(f'"{k}": "{EJEMPLO[k]}"' for k in FIJOS if k in EJEMPLO)
    # la PLANTILLA, no la vista previa: es la que conserva los {{ }} que rellenar()
    # sustituye con los datos reales de cada inscrito.
    html = (SALIDA / f"{NOMBRES['A']}--sin-imagenes.html").read_text(encoding="utf-8")
    txt = (SALIDA / f"{NOMBRES['A']}.txt").read_text(encoding="utf-8")
    js_html = html.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    js_txt = txt.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    asunto_js = '"' + correos["A"]["asunto"].replace('"', '\\"') + '"'
    (d / "Codigo.gs").write_text(f"""/**
 * Envío automático del acuse de recibo (correo A) de la convocatoria GEW 2026 · RD.
 *
 * CÓMO SE INSTALA — ver COMO-ENVIAR.md, paso 3.
 *
 * ⚠️ Va la versión SIN IMÁGENES a propósito. La versión con imagen necesita que el PNG
 *    de la cabecera esté subido a {base_url}; mientras no lo esté, la imagen saldría
 *    rota. Cuando se suba, cambia HTML por el contenido de {NOMBRES['A']}.html.
 *
 * ⚠️ Se envían LAS DOS partes: htmlBody y body. MailApp exige `body` y NO lo deduce del
 *    HTML; sin él, quien lea el correo en texto plano recibe un mensaje vacío.
 *
 * NO EDITES ESTE ARCHIVO A MANO: sale de correo.py, que a su vez lee 03_CORREOS.md.
 */

// Columna de la hoja de respuestas → marcador de la plantilla.
// Ajusta los nombres a los títulos EXACTOS de tus preguntas del formulario.
var COLUMNAS = {{
  "Correo electrónico": "_EMAIL",
  "Nombre y apellido": "NOMBRE",
  "Nombre de la actividad": "NOMBRE_ACTIVIDAD"
}};

// Lo que se usa cuando la columna viene vacía.
var POR_DEFECTO = {{
  {defectos}
}};

var ASUNTO = {asunto_js};
var HTML = `{js_html}`;
var TEXTO = `{js_txt}`;

function onFormSubmit(e) {{
  var v = {{}};
  for (var k in POR_DEFECTO) v[k] = POR_DEFECTO[k];

  var cabeceras = e.range.getSheet().getRange(1, 1, 1, e.range.getSheet().getLastColumn())
                   .getValues()[0];
  var fila = e.range.getValues()[0];
  var para = null;
  for (var i = 0; i < cabeceras.length; i++) {{
    var destino = COLUMNAS[String(cabeceras[i]).trim()];
    if (!destino) continue;
    var valor = String(fila[i] || "").trim();
    if (destino === "_EMAIL") {{ para = valor; }}
    else if (valor) {{ v[destino] = valor; }}
  }}
  if (!para) {{ Logger.log("Sin correo de destino en la fila; no se envía."); return; }}

  MailApp.sendEmail({{
    to: para,
    replyTo: "{_C.get('correo','')}",          // B pide responder a este correo
    name: "Mesa de Articulación GEW 2026 · RD",
    subject: rellenar(ASUNTO, v),
    htmlBody: rellenar(HTML, v),
    body: rellenar(TEXTO, v)
  }});
}}

function rellenar(txt, v) {{
  return txt.replace(/\\{{\\{{(.+?)\\}}\\}}/g, function (todo, clave) {{
    var k = clave.trim();
    return v[k] !== undefined ? v[k] : todo;   // si falta, se ve el marcador y salta a la vista
  }});
}}

// Sólo para la función de prueba. El envío real NUNCA usa estos valores.
var DE_PRUEBA = {{
  "NOMBRE": "el diseñador", "NOMBRE_ACTIVIDAD": "Hackatón de Movilidad Eléctrica",
  "FECHA_NOTIFICACION": "28 de agosto", "LINK_TDR": "https://www.enlata.do/gew"
}};

/** Pruébalo antes de activarlo: cámbiate el correo y ejecútalo a mano.
 *  ⚠️ Esta función usa datos de ejemplo. Que salga bien NO prueba que el envío real
 *  funcione: para eso, rellena el formulario tú mismo (paso 7 de COMO-ENVIAR.md). */
function prueba() {{
  MailApp.sendEmail({{
    to: "{_C.get('correo','')}",
    replyTo: "{_C.get('correo','')}",
    name: "Mesa de Articulación GEW 2026 · RD",
    subject: "[PRUEBA] " + rellenar(ASUNTO, DE_PRUEBA),
    htmlBody: rellenar(HTML, DE_PRUEBA),
    body: rellenar(TEXTO, DE_PRUEBA)
  }});
}}
""", encoding="utf-8")


def _como_enviar(letras, correos):
    filas = "\n".join(
        f"| **{l}** | {correos[l]['titulo']} | `{NOMBRES[l]}` |" for l in letras)
    (SALIDA / "COMO-ENVIAR.md").write_text(f"""# Cómo enviar estos correos

Siete correos de la convocatoria GEW 2026, con el sistema de diseño de IAvanza.
No hace falta saber programar para usarlos.

| | Para qué | Archivo |
|---|---|---|
{filas}

Más `H-whatsapp.txt`, que es para pegar en WhatsApp y no es un correo.

---

## 1. Míralos antes de nada

Abre **`_previsualizacion.html`** con doble clic. Salen los siete seguidos, rellenos con
datos de ejemplo, para que veas cómo le llegan a la persona.

## 2. Plantilla y vista previa: no las confundas

En la carpeta principal están las **plantillas**: llevan los huecos `{{NOMBRE}}`,
`{{FECHA}}`, etc. sin rellenar. **Son las que se envían.**

En `_vista-previa/` están las mismas, pero rellenas con datos inventados —«el diseñador», un
hackatón que no existe— **para que puedas ver cómo queda. Esas no se envían nunca.**

Si envías una de la vista previa, todo el mundo recibe el mismo nombre y la misma fecha.
Y el correo E, el de «no entra», llegaría con un motivo de rechazo inventado.

## 3. Cuál de las dos versiones usar

Cada correo viene en dos:

- **`…--sin-imagenes.html`** — **usa esta hoy.** No tiene ni una imagen, así que no
  depende de nada y se ve igual en todos los clientes de correo.
- **`…​.html`** — la cabecera es una imagen. Sólo funciona **después** de subir
  `subir/gew-cabecera-iavanza.png` a un servidor. Mientras no esté subida, sale rota.

Y el **`.txt`** de cada uno es la versión en texto plano. No es un descarte: es la que
recibe quien tiene el correo configurado sin formato, y hay que enviarla junto con la otra.

## 4. Enviar uno a mano, desde Gmail — paso a paso

1. Abre el archivo `…--sin-imagenes.html` con **doble clic**. Se abre en el navegador.
2. Selecciona todo con **⌘A** y copia con **⌘C**.
3. En Gmail, dale a **Redactar** y pega con **⌘V**.
4. Copia el asunto de la columna correspondiente de `asuntos-y-preheaders.tsv`.
5. Busca en el texto pegado las palabras entre llaves dobles —`{{{{NOMBRE}}}}`,
   `{{{{FECHA}}}}`— y sustitúyelas por los datos reales. **Si queda alguna, se ve.**
   Eso es a propósito: es preferible que salte a la vista antes de darle a enviar.
   Los enlaces `{{{{LINK_TDR}}}}`, `{{{{LINK_CARPETA}}}}` y `{{{{LINK_CIERRE}}}}` también hay que
   rellenarlos: **la página `enlata.do/gew` todavía no está publicada**, así que hoy no
   existe una dirección a la que apuntar. Usa el documento o la carpeta que corresponda.
6. Envíate el correo a ti mismo primero. Míralo en el teléfono. Después, mándalo.

⚠️ **Que la prueba salga bien no prueba que el envío real funcione.** La función `prueba`
del Apps Script usa datos de ejemplo: siempre se ve perfecta. La única comprobación que
vale es rellenar el formulario tú mismo y ver qué llega.

## 5. Enviar el acuse automáticamente

El correo **A** se envía solo cada vez que alguien completa el formulario.

1. Abre la **hoja de respuestas** del formulario en Google Sheets.
2. Menú **Extensiones → Apps Script**.
3. Borra lo que haya y pega entero el archivo **`apps-script/Codigo.gs`**.
4. Arriba del todo, en `COLUMNAS`, escribe los títulos **exactos** de tus tres preguntas:
   la del correo, la del nombre y la del nombre de la actividad. Si no coinciden letra por
   letra con los del formulario, no encuentra el dato.
5. Ejecuta la función **`prueba`** (menú desplegable arriba → `prueba` → ▶). Te llega un
   correo de prueba a ti. La primera vez Google pide permiso: *Configuración avanzada →
   Ir a (nombre del proyecto)*.
6. Si el correo de prueba se ve bien: panel izquierdo → ⏰ **Activadores** →
   **Añadir activador** → función `onFormSubmit`, origen **Desde una hoja de cálculo**,
   tipo **Al enviar el formulario**.
7. Rellena el formulario tú mismo una vez, para comprobarlo de punta a punta.

## 6. Si cambias un texto

**No edites estos archivos.** Se regeneran y perderías el cambio.

El texto vive en un solo sitio:
`05 GEW 2026/Convocatoria_Actividades/fuentes/03_CORREOS.md`

Cámbialo ahí y vuelve a correr:

```
python3 correo.py
```

Así el PDF de referencia y los correos siguen diciendo lo mismo.

## 7. Lo que hay que subir a un servidor (opcional)

Sólo el contenido de **`subir/`**: un PNG de 7 KB con la cabecera.
Va a `https://www.enlata.do/assets/img/gew2026/`. Mientras no esté ahí, usa la versión
sin imágenes, que no lo necesita.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Los correos de la convocatoria GEW, con el sistema IAvanza.")
    ap.add_argument("--solo", help="una sola letra: A…G")
    ap.add_argument("--comarca", action="store_true", help="cabecera con el lockup Enlata × IAvanza")
    ap.add_argument("--base-url", default=BASE_URL)
    ap.add_argument("--contenido", default=str(FUENTE_TEXTO),
                    help="El .md con el texto de los correos. Si no lo pasas, se busca en "
                         "IAVANZA_TEXTO_GEW y en las rutas conocidas del proyecto GEW")
    a = ap.parse_args()
    if not Path(a.contenido).expanduser().exists():
        raise SystemExit(
            "\nNo encuentro el texto de los correos.\n\n"
            f"  buscaba: {a.contenido}\n\n"
            "El texto NO vive en el sistema de diseño: vive en el proyecto de la convocatoria\n"
            "GEW, en `03_CORREOS.md`. Dile dónde está de una de estas tres formas:\n\n"
            "  python3 correo.py --contenido /ruta/al/03_CORREOS.md\n"
            "  export IAVANZA_TEXTO_GEW=/ruta/a/la/carpeta\n\n"
            "Rutas que se prueban solas:\n"
            + "\n".join(f"  · {d}" for d in CANDIDATOS_GEW) + "\n")

    md = Path(a.contenido).read_text(encoding="utf-8")
    correos = _cortar_bloques(md)
    SALIDA.mkdir(parents=True, exist_ok=True)

    print(f"fuente: {Path(a.contenido).name}")
    png = _rasterizar(a.comarca)
    if png:
        print(f"  {png.relative_to(SALIDA)}  {png.stat().st_size / 1024:.1f} KB")

    letras = [a.solo.upper()] if a.solo else [x for x in "ABCDEFG" if x in correos]
    tsv = ["letra\tarchivo\tasunto\tlargo_asunto\tpreheader\tlargo_preheader"]
    generados = []

    # ⚠️ ESTO ES LO MÁS IMPORTANTE DEL ARCHIVO.
    # Se escriben DOS juegos, y la diferencia no es cosmética:
    #
    #   plantillas/correo-gew/*.html   ← LA PLANTILLA, con los {{ }} intactos. Es la que se
    #                                    envía y la que lee el Apps Script.
    #   plantillas/correo-gew/_vista-previa/*.html ← rellena con datos de ejemplo, SÓLO para
    #                                    mirarla.
    #
    # La primera versión de esto escribía un solo juego, el relleno, y el Apps Script leía
    # ese. Como no quedaba ningún {{ }} que sustituir, `rellenar()` no tenía nada que hacer
    # y CADA INSCRITO habría recibido un correo saludando a «el diseñador» y hablando de un
    # hackatón que no era el suyo — y el de rechazo, con un motivo inventado. La prueba no
    # lo detectaba porque `prueba()` usa esos mismos valores de ejemplo: salía perfecta.
    PREV = SALIDA / "_vista-previa"
    PREV.mkdir(exist_ok=True)

    print("\ncorreo                        HTML   sin-img    txt")
    for letra in letras:
        c = correos[letra]
        base = NOMBRES[letra]
        pesos = []

        for modo, carpeta in (("plantilla", SALIDA), ("ejemplo", PREV)):
            vals = {} if modo == "plantilla" else EJEMPLO
            cuerpo_md = _sustituir(c["cuerpo"], vals).replace("{{FIRMA}}", "").strip()
            bloques = _cuerpo_html(cuerpo_md)
            asunto = _sustituir(c["asunto"], vals)
            for con_img, sufijo in ((True, ""), (False, "--sin-imagenes")):
                arriba = (_cabecera(con_img, a.base_url, a.comarca)
                          + _titular(c["antetitulo"], c["titular"]))
                doc = _envolver(asunto, c["preheader"], arriba, bloques)
                p = carpeta / f"{base}{sufijo}.html"
                p.write_text(doc, encoding="utf-8")
                if modo == "plantilla":
                    pesos.append(p.stat().st_size / 1024)
                    generados.append(p)
            ptxt = carpeta / f"{base}.txt"
            ptxt.write_text(_texto_plano(asunto, _sustituir(c["cuerpo"], vals)), encoding="utf-8")
            if modo == "plantilla":
                pesos.append(ptxt.stat().st_size / 1024)
                generados.append(ptxt)

        print(f"  {base:<26} {pesos[0]:5.1f}K  {pesos[1]:5.1f}K  {pesos[2]:5.1f}K")
        asunto_p = c["asunto"]
        tsv.append(f"{letra}\t{base}\t{asunto_p}\t{len(asunto_p)}\t{c['preheader']}\t{len(c['preheader'])}")

    # H no pasa por la plantilla: es WhatsApp, otro canal, y ahí los emoji sí van.
    if "H" in correos:
        h = re.sub(r"^> ?", "", correos["H"]["crudo"], flags=re.M)
        h = re.sub(r"\*\*(.+?)\*\*", r"*\1*", h)          # WhatsApp usa un asterisco
        h = "\n".join(l for l in h.split("\n") if l.strip() and not l.startswith("Este no pasa"))
        (SALIDA / "H-whatsapp.txt").write_text(h.strip() + "\n", encoding="utf-8")
        (SALIDA / "_vista-previa" / "H-whatsapp.txt").write_text(
            _sustituir(h, EJEMPLO).strip() + "\n", encoding="utf-8")
        tsv.append(f"H\tH-whatsapp\t(WhatsApp, sin asunto)\t0\t\t0")
        print(f"  {'H-whatsapp':<26} {'—':>6}  {'—':>6}  "
              f"{(SALIDA / 'H-whatsapp.txt').stat().st_size / 1024:5.1f}K")

    (SALIDA / "asuntos-y-preheaders.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")

    # previsualización: los siete seguidos, para no abrir siete pestañas
    tarjetas = []
    for letra in letras:
        base = NOMBRES[letra]
        tarjetas.append(
            f'<h2 style="font:700 15px/1.4 system-ui;margin:36px 0 6px;color:#111">'
            f'{letra} · {correos[letra]["titulo"]}</h2>'
            f'<p style="font:13px/1.5 system-ui;color:#555;margin:0 0 10px">'
            f'<b>Asunto:</b> {_html.escape(_sustituir(correos[letra]["asunto"], EJEMPLO))}<br>'
            f'<b>Preheader:</b> {_html.escape(correos[letra]["preheader"])}</p>'
            f'<iframe src="_vista-previa/{base}.html" width="620" height="900" '
            f'style="border:1px solid #ccc;background:#fff"></iframe>')
    (SALIDA / "_previsualizacion.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Correos GEW 2026 · IAvanza</title>'
        '<body style="margin:0;padding:28px;background:#F3F4F4;font-family:system-ui">'
        '<h1 style="font:700 22px/1.3 system-ui;margin:0 0 4px">Correos GEW 2026 · RD</h1>'
        '<p style="font:14px/1.5 system-ui;color:#555;margin:0">Sistema de diseño IAvanza. '
        '<b>Esto es una VISTA PREVIA con datos de ejemplo.</b> Los archivos que se envían '
        'están en la carpeta de arriba y llevan los marcadores {{ }} sin rellenar.</p>'
        + "".join(tarjetas) + "</body>", encoding="utf-8")

    _apps_script(correos, a.base_url)
    _como_enviar(letras, correos)
    print(f"\n{len(generados)} archivos en {SALIDA}")
    try:
        import auditoria
        auditoria.desde_generador(generados, contexto="correos de la convocatoria GEW 2026")
    except Exception as e:
        print(f"(auditoría no ejecutada: {e})")


if __name__ == "__main__":
    main()
