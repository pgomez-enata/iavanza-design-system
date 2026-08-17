#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
firma.py — la firma de correo, con la marca de Enlata.

    python3 firma.py                  # con los datos verificados de Piero
    python3 firma.py --comarca        # con el lockup Enlata × IAvanza
    python3 firma.py --nombre "Nombre Apellido" --cargo "Cargo" --correo "nombre@ejemplo.org"

SAca CUATRO archivos, y cada uno existe por una razón técnica, no por gusto:

  firma.html              ← la recomendada. Imagen ALOJADA en una URL pública.
  firma-sin-imagenes.html ← sin una sola imagen. No se puede romper en ningún cliente.
  firma-incrustada.html   ← imagen en base64. Sirve en Apple Mail y Outlook de escritorio;
                             en Gmail sale roto. Úsala sólo si no puedes alojar nada.
  firma.txt               ← la versión de texto plano.

⚠️ POR QUÉ NO TODO EN UN ARCHIVO CON LA IMAGEN DENTRO
Gmail NO renderiza imágenes en base64 (`data:`URI). Comprobado en los datos crudos de
caniemail: «n» en las cuatro plataformas de Gmail, re-testeado en mayo de 2024. Tampoco
acepta SVG. Así que para que la firma se vea en Gmail —que es donde va a estar -la imagen
tiene que vivir en una URL pública. Mientras no esté subida, usa la versión sin imágenes:
es la única que funciona en todas partes desde el primer día.

⚠️ EXCEPCIÓN DELIBERADA A LA REGLA DEL TRAZO
Todo el resto del sistema convierte el texto a trazo (DESIGN.md §4.3). Aquí NO: en un
correo el texto tiene que ser texto de verdad, para que se pueda copiar, para que el
enlace se pueda pulsar y para que escale con la tipografía del lector. Es la única pieza
del sistema que rompe esa regla, y lo hace a propósito.

⚠️ DÓNDE SE SUBE LA IMAGEN
Por defecto apunta a `www.enlata.do` — con **www**, no al dominio pelado: el apex está
detrás de Cloudflare Access y una imagen ahí saldría rota para todo el mundo. Los archivos
que hay que subir quedan en la carpeta `subir/`, con el nombre exacto que espera el HTML.
"""

import argparse, base64, re, shutil, subprocess, sys
from pathlib import Path
import auditoria
from entorno import exige
from piezas import PRIM, ROLE, RAIZ, TOK, contacto

# ── marca Enlata. Del manual de identidad, no muestreados de un PNG ──────────
# (los PNG traen los hex un paso corrido: #3E1FDB en vez de #3F1FDB. Artefacto del ráster.)
INDIGO      = "#3F1FDB"     # PANTONE 2370 CP · primario
INDIGO_OSC  = "#2C14A8"     # hover del sitio
MAGENTA     = "#E500DA"     # PANTONE 226 CP · co-primario. SÓLO GRANDE
MAGENTA_TXT = "#B800AF"     # el magenta para texto pequeño: el #E500DA no pasa contraste
TINTA       = "#000000"
SUAVE       = "#6B6B75"     # --muted del sitio
LINEA       = "#E7E4F5"     # --line del sitio

# Poppins es la sustituta aprobada de MADE TOMMY; en correo no se puede cargar, así que
# la cadena cae en lo que haya. Anton hace lo mismo por MachineStd en los titulares.
PILA      = "'Poppins','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
PILA_DISP = "'Anton','Arial Narrow',Impact,'Helvetica Neue',Arial,sans-serif"

BASE_URL = "https://www.enlata.do/assets/img/firma"

# ── el logo ───────────────────────────────────────────────────────────────────
# ⚠️ LA PASTILLA ESTÁ RETIRADA. Piero la marcó como vieja el 2-ago-2026: es la placa
# índigo con «EN LATA.» en blanco. NO es sólo otra presentación del mismo logo — el
# LETTERING es distinto (la plana es más pesada y más ancha, y lleva el cuadrado índigo
# y el punto magenta). Todo lo derivado de ella queda fuera de uso, incluido el kit
# entero de `04 Marca/logo_enlata/`, que se trazó con potrace desde ese arte.
#
# Mientras Piero no entregue el archivo definitivo, se usa la construcción PLANA del
# vector que mandó el diseñador el 1-ago-2026, que es la entrega más reciente que hay.
# Cuando llegue el bueno:  python3 firma.py --logo /ruta/al/logo.svg
LOGO_ENLATA  = RAIZ / "co-marca" / "enlata-wordmark.svg"
LOGO_COMARCA = RAIZ / "co-marca" / "lockup-enlata-x-iavanza-color.svg"

# Rutas del arte retirado. Si alguna vuelve a aparecer en el código, es un error.
RETIRADOS = (
    "pdf_enlata/assets/logo-color-t.png",
    "pdf_enlata/assets/logo-color.png",
    "logo_enlata/png/enlata-wordmark-color-original.png",
    "logo_enlata/svg/enlata-wordmark-blanco.svg",
    "logo_enlata/svg/enlata-wordmark-indigo.svg",
    "enlata-pill-clean.png",
    "enlata-pill.png",
)


def _rasterizar(a):
    """Deja en `subir/` los PNG que hay que colgar, ya al doble de tamaño para retina."""
    if a.comarca:
        # ancho de pantalla 230 → el archivo va a 460 (2×)
        ancho_px, alto_px = 460, round(460 * 240.0 / 2026.4)
        destino = a.dir_subir / "enlata-iavanza-firma.png"
        subprocess.run(["rsvg-convert", str(LOGO_COMARCA), "-w", str(ancho_px),
                        "-o", str(destino)], check=True)
        return destino, 230, round(alto_px / 2)
    fuente = Path(a.logo).expanduser() if a.logo else LOGO_ENLATA
    if not fuente.exists():
        sys.exit(f"No encuentro el logo: {fuente}")
    for r in RETIRADOS:
        if str(fuente).endswith(r) or fuente.name == Path(r).name:
            sys.exit(f"⚠️  «{fuente.name}» es la construcción RETIRADA (la pastilla índigo).\n"
                     f"    Piero la marcó como vieja el 2-ago-2026. Pásame el arte nuevo con --logo.")
    ancho_px = 300                                    # 150 de pantalla × 2
    destino = a.dir_subir / "enlata-firma.png"
    if fuente.suffix.lower() == ".svg":
        vb = [float(t) for t in re.search(r'viewBox="([\d.\s-]+)"',
                                          fuente.read_text(encoding="utf-8")).group(1).split()]
        alto_px = round(ancho_px * vb[3] / vb[2])
        subprocess.run(["rsvg-convert", str(fuente), "-w", str(ancho_px), "-o", str(destino)],
                       check=True)
    else:
        from PIL import Image
        im = Image.open(fuente)
        alto_px = round(ancho_px * im.height / im.width)
        im.resize((ancho_px, alto_px), Image.LANCZOS).save(destino, optimize=True)
    return destino, 150, round(alto_px / 2)


# ─────────────────────────────────────────────────────────────── los bloques
def _lineas_contacto(a):
    """Las líneas de contacto, cada una con su enlace. Devuelve HTML."""
    filas = []
    if a.correo:
        filas.append((f'<a href="mailto:{a.correo}" style="color:{INDIGO};">{a.correo}</a>', ""))
    if a.correo2:
        filas.append((f'<a href="mailto:{a.correo2}" style="color:{INDIGO};">{a.correo2}</a>', ""))
    if a.telefono:
        tel = "+1" + a.telefono.replace("-", "").replace(" ", "")
        filas.append((f'WhatsApp <a href="https://wa.me/{tel[1:]}" style="color:{INDIGO};">'
                      f'{a.telefono}</a>', ""))
    if a.web:
        filas.append((f'<a href="https://{a.web}" style="color:{INDIGO};">{a.web}</a>', ""))
    if a.comunidad:
        filas.append((f'<a href="https://{a.comunidad}" style="color:{INDIGO};">{a.comunidad}</a>',
                      "comunidad"))
    if a.linkedin:
        filas.append((f'<a href="https://{a.linkedin}" style="color:{INDIGO};">LinkedIn</a>', ""))
    out = []
    for html, nota in filas:
        extra = (f' <span style="color:{SUAVE};font-size:12px;">· {nota}</span>') if nota else ""
        out.append(f'<div style="font-size:13px;line-height:20px;color:{TINTA};'
                   f'font-family:{PILA};">{html}{extra}</div>')
    return "\n        ".join(out)


def _identidad(a):
    return (f'<div style="font-size:16px;line-height:22px;font-weight:700;color:{TINTA};'
            f'font-family:{PILA};">{a.nombre}</div>\n'
            f'        <div style="font-size:13px;line-height:19px;color:{SUAVE};'
            f'font-family:{PILA};padding:2px 0 10px;">{a.cargo}'
            f'{" · " + a.org if a.org else ""}</div>')


def _barra():
    """El remate: índigo y magenta. El magenta aquí es una superficie, no texto — que es
    la única forma en que el manual lo permite («solo grande»)."""
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
            f'style="border-collapse:collapse;margin-top:12px;">\n'
            f'  <tr>\n'
            f'    <td width="96" height="4" bgcolor="{INDIGO}" '
            f'style="width:96px;height:4px;background-color:{INDIGO};font-size:1px;line-height:1px;">'
            f'&nbsp;</td>\n'
            f'    <td width="32" height="4" bgcolor="{MAGENTA}" '
            f'style="width:32px;height:4px;background-color:{MAGENTA};font-size:1px;line-height:1px;">'
            f'&nbsp;</td>\n'
            f'  </tr>\n</table>')


def _envolver(logo_html, a, nota):
    return f"""<!--
  FIRMA DE CORREO — {a.nombre} · {a.org}
  {nota}

  GENERADA por firma.py. Para cambiar un dato, vuelve a correr el script:
    python3 firma.py --nombre "…" --cargo "…" --correo "…"

  Maquetada con <table> y CSS en línea a propósito: Outlook de escritorio en Windows
  renderiza con el motor de Word y no entiende flex ni grid, y Gmail descarta la
  etiqueta <style>. El texto va como texto de verdad, no como trazo: en un correo tiene
  que poder copiarse y pulsarse.
-->
<!-- El fondo blanco explícito NO es decorativo: en modo oscuro el cliente atenúa el
     lienzo y un texto en #000000 sin fondo propio se vuelve ilegible. Sobre un correo
     normal este blanco no se nota; en modo oscuro es lo que salva la firma. -->
<table role="presentation" cellpadding="0" cellspacing="0" border="0" bgcolor="#FFFFFF"
       style="border-collapse:collapse;background-color:#FFFFFF;">
 <tr><td style="padding:14px 16px 16px;">
  <table role="presentation" cellpadding="0" cellspacing="0" border="0"
         style="border-collapse:collapse;font-family:{PILA};color:{TINTA};">
    <tr>
      <td style="padding:0 16px 0 0;vertical-align:top;">
        {logo_html}
      </td>
      <td width="3" bgcolor="{INDIGO}"
          style="width:3px;background-color:{INDIGO};font-size:1px;line-height:1px;">&nbsp;</td>
      <td style="padding:0 0 0 16px;vertical-align:top;">
          {_identidad(a)}
          {_lineas_contacto(a)}
      </td>
    </tr>
  </table>
  {_barra()}
 </td></tr>
</table>
"""


# ───────────────────────────────────────────────────────── las tres versiones
def con_url(a, archivo, ancho, alto):
    img = (f'<img src="{a.base_url.rstrip("/")}/{archivo.name}" width="{ancho}" height="{alto}" '
           f'alt="{a.org or "Enlata"}" '
           f'style="display:block;border:0;outline:none;text-decoration:none;'
           f'width:{ancho}px;height:{alto}px;">')
    return _envolver(img, a, "Versión RECOMENDADA: la imagen vive en una URL pública, que es "
                            "la única forma de que se vea en Gmail.")


def incrustada(a, archivo, ancho, alto):
    b64 = base64.b64encode(archivo.read_bytes()).decode()
    img = (f'<img src="data:image/png;base64,{b64}" width="{ancho}" height="{alto}" '
           f'alt="{a.org or "Enlata"}" '
           f'style="display:block;border:0;outline:none;text-decoration:none;'
           f'width:{ancho}px;height:{alto}px;">')
    return _envolver(img, a, "⚠️ Imagen INCRUSTADA en base64. Funciona en Apple Mail y en "
                            "Outlook de escritorio. En GMAIL SALE ROTA. Úsala sólo si no "
                            "puedes alojar la imagen en ningún sitio.")


def sin_imagenes(a):
    """Ni una imagen. Es la única versión que no puede fallar en ningún cliente."""
    # Sin imágenes no se puede reproducir el lettering, así que NO se imita: se escribe el
    # nombre en negro con el punto en magenta, que es la lógica de la construcción plana.
    # Imitar la pastilla índigo sería reproducir el arte retirado.
    pill = (f'<div style="font-family:{PILA_DISP};font-size:26px;line-height:30px;'
            f'letter-spacing:.02em;color:{TINTA};white-space:nowrap;">ENLATA'
            f'<span style="color:{MAGENTA_TXT};">.</span></div>')
    return _envolver(pill, a, "Versión SIN IMÁGENES: el nombre va escrito, no dibujado. No es el "
                              "lettering de la marca —eso no se puede hacer sin imagen— pero no se "
                              "puede romper y funciona desde el primer día, sin subir nada.")


def texto_plano(a):
    l = ["--", a.nombre, a.cargo + (" · " + a.org if a.org else "")]
    contacto = [x for x in (a.correo, a.correo2) if x]
    if a.telefono:
        contacto.append(f"WhatsApp {a.telefono}")
    if contacto:
        l.append(" · ".join(contacto))
    for x in (a.web, a.comunidad, a.linkedin):
        if x:
            l.append(x)
    return "\n".join(l) + "\n"


# ────────────────────────────────────────────────────────── guía de instalación
def guia(a, archivo, ancho, alto):
    url = f'{a.base_url.rstrip("/")}/{archivo.name}'
    return f"""# Cómo poner esta firma en tu correo

Hay tres archivos porque cada cliente de correo se comporta distinto. Empieza por saber
cuál te toca.

## ¿Cuál uso?

| Si usas… | Usa este archivo |
|---|---|
| **Gmail** (web o app) y la imagen ya está subida | `firma.html` |
| **Gmail** y la imagen NO está subida todavía | `firma-sin-imagenes.html` |
| **Apple Mail**, **Outlook de escritorio** | `firma.html`, o `firma-incrustada.html` si no puedes subir la imagen |
| Cualquiera, y no quieres depender de nada | `firma-sin-imagenes.html` |

> ⚠️ **Gmail no muestra imágenes incrustadas.** Es un límite de Gmail, no un error del
> archivo: descarta las imágenes en `base64`. Por eso la versión buena necesita que el
> logo esté colgado en una dirección pública.

---

## Paso 0 — subir el logo (una sola vez)

En la carpeta `subir/` está **`{archivo.name}`** ({archivo.stat().st_size // 1024} KB,
{ancho * 2}×{alto * 2} px, al doble de tamaño para que se vea nítido en pantallas retina).

Súbelo al sitio para que quede accesible en esta dirección exacta:

```
{url}
```

Cuando esté, pégala en el navegador. Si ves el logo, ya está. Si te pide contraseña o da
error, la firma saldrá con la imagen rota para todo el mundo: usa entonces
`firma-sin-imagenes.html`.

> ⚠️ Tiene que ser **www.enlata.do**, no `enlata.do` a secas. El dominio pelado está
> detrás de Cloudflare Access y pide autenticación, así que la imagen no cargaría.

---

## Paso 1 — Gmail

Gmail **no** deja pegar código HTML. Hay que pegar la firma ya dibujada:

1. En Finder, haz doble clic en **`firma.html`**. Se abre en el navegador y verás la firma.
2. Selecciona todo lo que se ve: haz clic justo antes del logo y arrastra hasta el final,
   o pulsa `⌘ A`.
3. Copia con `⌘ C`.
4. Abre Gmail → rueda de ajustes (arriba a la derecha) → **«Ver todos los ajustes»**.
5. En la pestaña **«General»**, baja hasta **«Firma»** y pulsa **«Crear nueva»**. Ponle un
   nombre (por ejemplo «Enlata»).
6. Haz clic dentro del recuadro grande y pega con `⌘ V`.
7. Justo debajo, en **«Valores predeterminados de firma»**, elige esa firma para los
   correos nuevos y para las respuestas.
8. Baja hasta el final de la página y pulsa **«Guardar cambios»**. Sin ese botón no se
   guarda nada.

**Compruébalo:** mándate un correo a ti mismo y ábrelo en el móvil. Si el logo no
aparece, vuelve al Paso 0.

---

## Paso 2 — Apple Mail (la app Mail del Mac)

1. Mail → menú **Mail** → **Ajustes** → pestaña **Firmas**.
2. A la izquierda elige la cuenta; pulsa **`+`** para crear una firma y ponle nombre.
3. **Desmarca** «Usar siempre la fuente de mis mensajes» (si no, se come el formato).
4. Abre `firma.html` en el navegador, selecciona todo (`⌘ A`), copia (`⌘ C`) y pega en el
   recuadro de la firma.
5. Abajo, en **«Elegir firma»**, selecciona la que acabas de crear.

Si al pegar se pierde el formato, cierra Mail del todo (`⌘ Q`), ábrelo y repite: Mail
guarda las firmas al cerrar.

---

## Paso 3 — Outlook

- **Outlook en el navegador o el Outlook nuevo:** Ajustes → Correo → Redactar y responder
  → pega la firma en el recuadro.
- **Outlook clásico de Windows:** Archivo → Opciones → Correo → **Firmas** → Nueva → pega.
  Ese Outlook dibuja los correos con el motor de Word: las esquinas redondeadas salen
  cuadradas y algún espacio puede bailar un poco. Es normal y no se puede evitar.

---

## Reglas para no romperla después

- **No la retoques a mano** dentro de Gmail. Si hay que cambiar un dato, se vuelve a
  generar con `firma.py` y se pega de nuevo. Editar dentro del cliente mete etiquetas
  sueltas que luego se ven en el correo de otra persona.
- **No añadas más imágenes** (ni banners de eventos, ni sellos). Cada imagen es una
  ocasión más de que salga roto y de que el correo caiga en spam.
- **No pongas frases legales largas.** Gmail recorta el mensaje pasados unos 102 KB y
  esconde el resto tras un «…».
- Si cambias de cargo, se cambia aquí y se vuelve a pegar en los tres sitios.

---

## Lo que lleva esta firma

| Campo | Valor |
|---|---|
| Nombre | {a.nombre} |
| Cargo | {a.cargo} |
| Organización | {a.org} |
| Correo | {a.correo}{" · " + a.correo2 if a.correo2 else ""} |
| WhatsApp | {a.telefono or "— (fuera a propósito)"} |
| Web | {a.web} |
| Comunidad | {a.comunidad or "—"} |
| LinkedIn | {a.linkedin or "—"} |
"""


def previsualizacion(a, archivo):
    """Una página para VER las tres versiones antes de instalar nada, incluida la de
    fondo oscuro. Los `src` apuntan al archivo local, no a la URL: así se ve el diseño
    aunque el logo no esté subido todavía."""
    def local(nombre):
        t = (a.dir_salida / nombre).read_text(encoding="utf-8")
        return t.replace(f'{a.base_url.rstrip("/")}/{archivo.name}', f"subir/{archivo.name}")

    def caja(rotulo, cuerpo, bg, fg):
        return (f'<div style="background:{bg};padding:24px 28px;border-radius:10px;margin:0 0 18px;">'
                f'<div style="font:600 11px/1.4 -apple-system,sans-serif;letter-spacing:.09em;'
                f'text-transform:uppercase;color:{fg};opacity:.5;margin-bottom:14px;">{rotulo}</div>'
                f'{cuerpo}</div>')

    return ('<!doctype html><meta charset="utf-8"><title>Firma — previsualización</title>\n'
            '<body style="margin:0;padding:30px;background:#EDEDF2;max-width:840px;'
            'font-family:-apple-system,sans-serif;">\n'
            '<p style="font:13px/1.6 -apple-system,sans-serif;color:#44444C;margin:0 0 22px;">'
            'Así se ve cada versión. Aquí el logo se lee del disco, así que se ve aunque no '
            'esté subido todavía; en el correo de verdad hace falta la URL pública.</p>\n'
            + caja("1 · firma.html — la recomendada", local("firma.html"), "#FFFFFF", "#000")
            + caja("2 · firma-sin-imagenes.html — funciona desde el primer día, sin subir nada",
                   local("firma-sin-imagenes.html"), "#FFFFFF", "#000")
            + caja("3 · la recomendada en modo oscuro — el fondo blanco propio es lo que la salva",
                   local("firma.html"), "#16161A", "#FFFFFF")
            + '</body>\n')


def main():
    ap = argparse.ArgumentParser(description="Firma de correo con la marca Enlata",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    # Los valores por defecto salen de `tokens.contacto` (y de `tokens/contacto.local.json` si
    # existe). NO son inventados: vienen de la «Firma común para todos los correos» del GEW 2026
    # y del cierre de cargo del 31-jul-2026. Antes estaban a mano aquí; se centralizaron el
    # 8-ago-2026 para poder empaquetar el sistema sin repartir el celular de nadie.
    C = contacto()
    ap.add_argument("--nombre", default=C.get("nombre", ""))
    ap.add_argument("--cargo", default=C.get("cargo", ""))
    ap.add_argument("--org", default=C.get("org", ""),
                    help="Con tilde: así se llama la página de LinkedIn")
    ap.add_argument("--correo", default=C.get("correo", ""))
    ap.add_argument("--correo2", default=C.get("correo_institucional", ""),
                    help="El institucional. Vacío para quitarlo")
    ap.add_argument("--telefono", default=C.get("telefono", ""),
                    help="⚠️ es a la vez el institucional y el celular de Piero. "
                         "Usa --sin-telefono si no quieres que salga en cada correo")
    ap.add_argument("--sin-telefono", action="store_true", dest="sin_telefono")
    ap.add_argument("--web", default=C.get("web", ""))
    ap.add_argument("--comunidad", default="", help="Ej: nas.com/iavanza-do")
    ap.add_argument("--linkedin", default=C.get("linkedin", ""),
                    help="⚠️ la buena. La vieja con «-1166bb34» ya no se usa")
    ap.add_argument("--comarca", action="store_true",
                    help="Usa el lockup Enlata × IAvanza en vez de la pastilla de Enlata")
    ap.add_argument("--logo", default="",
                    help="Arte del logo de Enlata (SVG o PNG). Por defecto, la construcción "
                         "PLANA del vector del diseñador. ⚠️ la pastilla índigo está RETIRADA")
    ap.add_argument("--base-url", default=BASE_URL, dest="base_url",
                    help=f"Dónde vivirá la imagen. Por defecto {BASE_URL}")
    ap.add_argument("--salida", default="", help="Carpeta de salida")
    a = ap.parse_args()
    exige("rsvg-convert")            # antes de escribir nada, no a mitad del lote

    if a.sin_telefono:
        a.telefono = ""
    if not a.comarca and not a.logo and not LOGO_ENLATA.exists():
        sys.exit(f"No encuentro el vector de Enlata en {LOGO_ENLATA}")

    out = Path(a.salida) if a.salida else RAIZ / "plantillas" / "firma"
    if not out.is_absolute():
        out = RAIZ / out
    a.dir_salida = out
    a.dir_subir = out / "subir"
    a.dir_subir.mkdir(parents=True, exist_ok=True)

    archivo, ancho, alto = _rasterizar(a)
    escritos = {
        "firma.html": con_url(a, archivo, ancho, alto),
        "firma-sin-imagenes.html": sin_imagenes(a),
        "firma-incrustada.html": incrustada(a, archivo, ancho, alto),
        "firma.txt": texto_plano(a),
        "COMO-INSTALAR.md": guia(a, archivo, ancho, alto),
    }
    print(f"\n▸ firma de {a.nombre} — {a.cargo}, {a.org}"
          f"{'  (co-marca Enlata × IAvanza)' if a.comarca else ''}")
    for nombre, txt in escritos.items():
        (out / nombre).write_text(txt, encoding="utf-8")
        print(f"  ✓ {nombre}  ({len(txt.encode()) / 1024:.1f} KB)")
    print(f"  ✓ subir/{archivo.name}  ({archivo.stat().st_size // 1024} KB, "
          f"{ancho*2}×{alto*2} px)")
    (out / "_previsualizacion.html").write_text(previsualizacion(a, archivo), encoding="utf-8")
    print("  ✓ _previsualizacion.html  ← ábrela con doble clic para verlas las tres")

    pesa = len(escritos["firma-incrustada.html"].encode()) // 1024
    if pesa > 90:
        print(f"\n  ⚠  la versión incrustada pesa {pesa} KB y Gmail recorta el mensaje a los "
              f"~102 KB. Otra razón para no usarla.")
    auditoria.desde_generador([out / n for n in escritos if n.endswith(".html")],
                              "firma de correo con la marca Enlata")
    ruta = out.relative_to(RAIZ) if out.is_relative_to(RAIZ) else out
    print(f"\nEn {ruta} — empieza por COMO-INSTALAR.md\n"
          f"  · Gmail no muestra imágenes en base64: usa firma.html con la imagen subida,\n"
          f"    o firma-sin-imagenes.html mientras no lo esté.\n")


if __name__ == "__main__":
    main()
