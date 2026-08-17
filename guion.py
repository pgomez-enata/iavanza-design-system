#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guion.py — el formato de texto con el que se escriben los carruseles y las presentaciones.

La idea: que el contenido se escriba en un archivo de texto normal (TextEdit sirve) y que
el diseño lo ponga la máquina. Así el que escribe no pelea con la maqueta y la maqueta
sale siempre igual.

EL FORMATO — una lámina empieza con «:: tipo» y debajo van pares «clave: valor»:

    # Las líneas que empiezan con almohadilla son notas: no salen en la pieza.

    :: portada
    antetitulo: FINANZAS PARA EMPRENDER
    titulo: Cinco errores al pedir un préstamo
    bajada: Lo que aprendimos en el webinar de agosto

    :: dato
    numero: 82%
    titulo: de los negocios que cierran lo hacen por flujo de caja
    cuerpo: No por falta de ventas: por no tener el dinero el día que toca pagar.

    :: texto
    numero: 01
    titulo: Confundir ventas con caja
    cuerpo: Vender mucho y cobrar a noventa días te deja sin dinero para la nómina.
    - Factura con fecha de cobro
    - Cobra antes de crecer

    :: cita
    cita: El crédito no es dinero gratis, es dinero con fecha.
    autor: Billy Romero, CEO Cenntro Electric

    # La rejilla se dibuja sola desde tokens.json: pinta TODAS las comunidades con su
    # color y su descriptor. No lleva contenido propio más que el titular y la bajada.
    :: rejilla
    titulo: Trece comunidades
    cuerpo: Entra a las que te sirvan. Puedes estar en las que quieras.

    :: cierre
    titulo: ¿Te sirvió?
    cuerpo: Guárdalo y compártelo con quien lo necesite.
    cta: nas.com/iavanza-do

LÁMINAS CON FOTO (sólo en presentacion.py) — la ruta va en `foto:` y puede ser ~/…

    :: foto
    foto: ~/Fotos/encuentro-julio.jpg
    antetitulo: IA LAB EN FINANZAS
    titulo: Cuatro sesiones, cuatro personas que ya lo hacen
    bajada: Del 10 al 26 de agosto, en línea
    # zona: izquierda|derecha|abajo|arriba  ← opcional; si no la pones, la elige el generador
    #       buscando el lado donde el texto NO TAPE NINGUNA CARA

    :: foto-texto
    foto: ~/Fotos/taller.jpg
    lado: derecha
    titulo: Lo que se ve en una sesión
    cuerpo: No es una clase magistral: es un laboratorio.
    - Traes tu caso
    - Sales con el flujo montado

    :: ponente
    foto: ~/Fotos/piero-recortado.png
    nombre: PIERO GÓMEZ
    puesto: Facilitador y consultor en IA aplicada
    cuerpo: Dos líneas de quién es y por qué habla de esto.

    :: galeria
    titulo: Lo que pasó en el último encuentro
    fotos: a.jpg, b.jpg, c.jpg
    pie: Encuentro de la comunidad, julio de 2026.

REGLAS
  · Un valor puede seguir en la línea de abajo (si no empieza por «clave:» ni por «-»).
  · Las líneas que empiezan con «- » son la lista de esa lámina.
  · « | » dentro de un texto fuerza un salto de línea donde tú quieras.
  · El tipo de lámina que no entienda el generador se avisa y se salta.
  · En `ponente`, si la foto es un RECORTE con fondo transparente va suelta encima de la
    silueta, como en el flyer; si es una foto normal se recorta CON la silueta.
  · `galeria` acepta de dos a cuatro fotos: con cuatro las pone en rejilla de 2×2.
  · `rejilla` (sólo en carrusel.py) no lleva contenido propio: se dibuja desde
    `color.comunidades` de tokens.json. Sólo le escribes `titulo` y `cuerpo`.
"""

import re
from pathlib import Path

CLAVE = re.compile(r"^([a-záéíóúñ_]+)\s*:\s*(.*)$", re.IGNORECASE)


class Lamina(dict):
    """Una lámina: un tipo, unas claves de texto y una lista opcional."""

    def __init__(self, tipo):
        super().__init__()
        self.tipo = tipo
        self.items = []

    def txt(self, clave, defecto=""):
        return (self.get(clave) or defecto).strip()

    def __repr__(self):
        return f"<{self.tipo} {dict(self)}{' +%d items' % len(self.items) if self.items else ''}>"


def leer(ruta):
    """Lee un guion y devuelve la lista de láminas, en orden."""
    ruta = Path(ruta).expanduser()
    if not ruta.exists():
        raise SystemExit(f"No encuentro el guion: {ruta}\n"
                         f"Saca uno de ejemplo con  --plantilla-guion")
    return parsear(ruta.read_text(encoding="utf-8"))


def parsear(texto):
    laminas, ultima = [], None
    for cruda in texto.splitlines():
        linea = cruda.rstrip()
        if not linea.strip() or linea.lstrip().startswith("#"):
            ultima = None
            continue
        if linea.lstrip().startswith("::"):
            laminas.append(Lamina(linea.lstrip()[2:].strip().lower()))
            ultima = None
            continue
        if not laminas:
            raise SystemExit("El guion tiene texto antes de la primera lámina.\n"
                             "Cada lámina empieza con una línea «:: tipo» (por ejemplo «:: portada»).")
        hoja = laminas[-1]
        if linea.lstrip().startswith("- "):
            hoja.items.append(linea.lstrip()[2:].strip())
            ultima = None
            continue
        m = CLAVE.match(linea.strip())
        if m:
            ultima = m.group(1).lower()
            hoja[ultima] = m.group(2).strip()
        elif ultima:                        # continuación del valor anterior
            hoja[ultima] = f"{hoja[ultima]} {linea.strip()}".strip()
        else:
            raise SystemExit(f"No entiendo esta línea del guion:\n  {linea}\n"
                             f"Las líneas van como «clave: valor» o como «- punto de lista».")
    return laminas


EJEMPLO = """\
# Guion de ejemplo de IAvanza. Cambia los textos y vuelve a correr el generador.
# Cada lámina empieza con «:: tipo». Los tipos que entiende el carrusel son:
#   portada · texto · dato · cita · rejilla · cierre
# La presentación entiende además: seccion · dos-columnas

:: portada
antetitulo: FINANZAS PARA EMPRENDER
titulo: Cinco errores al pedir un préstamo
bajada: Lo que salió en el webinar del 6 de agosto

:: dato
numero: 82%
titulo: de los negocios que cierran no lo hacen por falta de ventas
cuerpo: Lo hacen por flujo de caja: no tener el dinero el día que toca pagar.

:: texto
numero: 01
titulo: Confundir ventas con caja
cuerpo: Vender mucho y cobrar a noventa días te deja sin dinero para la nómina. La venta es una promesa; la caja es lo que tienes hoy.
- Ponle fecha de cobro a cada factura
- Cobra antes de crecer

:: texto
numero: 02
titulo: Pedir sin saber para qué
cuerpo: Un préstamo para tapar un hueco vuelve a abrir el hueco. Un préstamo para una máquina que produce más, se paga solo.

:: cita
cita: El crédito no es dinero gratis: es dinero con fecha.
autor: Nombre Apellido, Cargo

# Esta lámina no lleva contenido: se dibuja sola con las comunidades de tokens.json.
:: rejilla
titulo: Trece comunidades
cuerpo: Entra a las que te sirvan. Puedes estar en las que quieras, y salir de las que no.

:: cierre
titulo: ¿Te sirvió?
cuerpo: Guárdalo y compártelo con quien lo necesite.
cta: nas.com/iavanza-do
"""


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for l in leer(sys.argv[1]):
            print(l)
    else:
        print(EJEMPLO)
