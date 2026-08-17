#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
encuadre.py — coloca la foto recortada del ponente con el mismo plano en todos los formatos.

El error fácil es escalar la silueta «para que quepa»: si la foto es de cuerpo entero, la
cara acaba diminuta y la pieza pierde a la persona, que es lo único que la gente mira. Las
piezas del diseñador encuadran siempre a PLANO MEDIO, con la cabeza ocupando en torno al
28 % del alto del lienzo y la coronilla cerca del borde de arriba. Este módulo reproduce
esa regla: en vez de encajar la silueta entera, mide la cabeza y escala a partir de ella.

    from encuadre import medir_figura, encuadrar
    caja = encuadrar("piero.png", W=1920, H=1080, zona=(900, 1920))

`medir_figura` localiza la cabeza por el perfil de anchos de la silueta: la cabeza es
estrecha, el cuello es el mínimo local que hay debajo, y a partir de ahí el ancho se
dispara en los hombros. Funciona con cualquier persona de pie o sentada de frente.

Alto y EJE de la cabeza salen de Vision, no de la caja del recorte: la barbilla es el borde
de abajo de la caja de cara, y el eje se saca siguiendo el run de tinta de la cabeza fila a
fila. Medir la silueta a esa altura mete en la cuenta lo que suba junto a la cara —una mano,
un micrófono, un hombro— y descuadra la pieza. Ver `_eje_cabeza`.
"""

from pathlib import Path
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent

# Por qué falló Vision la última vez que se le preguntó. "" = funcionó. Lo lee vision_motivo().
_MOTIVO = ""

# Fracción del ALTO DEL LIENZO que debe ocupar la cabeza (coronilla → cuello).
# Medido sobre las piezas del diseñador: la cabeza domina, no la silueta.
CABEZA = 0.30
# Dónde cae la coronilla, en fracción del alto del lienzo.
CORONILLA = 0.06
# Qué parte de la banda coronilla→barbilla se mide para sacar el EJE de la cabeza. Al 80 %
# ya entra el hombro de un plano medio y al 100 % una mano alzada; al 70 % la banda es sólo
# cabeza. Comprobado el 3-ago-2026 contra la medida a mano de dsc9753 (356-362 px).
BANDA_EJE = 0.70


def _vision(ruta):
    """Lo que Vision ve en la imagen, ya en píxeles, o None si no encuentra cara.

    Es la medida buena de la cabeza. El perfil de anchos de la silueta falla cuando la cabeza
    va ladeada o el pelo sobresale: el primer estrechamiento cae en la nariz, no en el mentón
    (comprobado el 2-ago-2026 con la foto de Piero de _DSC9885, 371 px contra 577 reales).
    Compila `cara.swift` la primera vez y cuando el fuente cambia.
    """
    import json, subprocess
    global _MOTIVO
    fuente, binario = RAIZ / "cara.swift", RAIZ / "cara"
    if not fuente.exists():
        _MOTIVO = f"falta {fuente.name} en el repo"
        return None
    try:
        if not binario.exists() or binario.stat().st_mtime < fuente.stat().st_mtime:
            subprocess.run(["swiftc", "-O", str(fuente), "-o", str(binario)],
                           check=True, capture_output=True)
        salida = subprocess.run([str(binario), str(Path(ruta).expanduser())],
                                check=True, capture_output=True, text=True).stdout
        d = json.loads(salida)
        _MOTIVO = ""
        return d if d.get("caras") else None
    except FileNotFoundError:
        _MOTIVO = "falta swiftc para compilar cara.swift  →  xcode-select --install"
        return None
    except subprocess.CalledProcessError as e:
        err = (e.stderr or b"").decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        _MOTIVO = f"cara.swift falló: {err.strip().splitlines()[-1][:120] if err.strip() else e}"
        return None
    except Exception as e:                        # JSON ilegible, permisos, imagen rota…
        _MOTIVO = f"{type(e).__name__}: {e}"
        return None


def _cara_ponente(ruta):
    """La caja de cara del PONENTE —la más grande— o None. Las del fondo no interesan aquí."""
    d = _vision(ruta)
    return {k: d[k] for k in ("x", "y", "ancho", "alto", "barbilla")} if d else None


def vision_motivo():
    """'' si Vision funcionó; si no, POR QUÉ falló.

    Una lista de caras vacía quiere decir dos cosas muy distintas —«en esta foto no hay caras»
    o «no se pudo mirar»— y hasta el 7-ago-2026 se leían igual: `_vision` se comía cualquier
    excepción y devolvía None. Sin swiftc, la regla de que el texto no tapa caras dejaba de
    comprobarse y la pieza salía diciendo «no encontré caras», que suena a que está limpia.
    """
    return _MOTIVO or ""


def caras(ruta):
    """TODAS las cajas de cara que encuentra Vision, en px de la imagen (origen arriba-izq).

    Devuelve [] si no hay ninguna Y TAMBIÉN si Vision no está disponible: para distinguirlo,
    pregunta por `vision_motivo()`. Sirve para cumplir la regla de marca que dice que el texto
    no tapa caras — si no se sabe dónde están, la regla no se está cumpliendo, se está
    ignorando, y eso hay que decirlo.
    """
    d = _vision(ruta)
    return d.get("todas", []) if d else []


def _eje_cabeza(mask, cara, coronilla, cuello):
    """Eje horizontal de la CABEZA en px de la imagen, o None si Vision no encontró cara.

    Se queda, fila a fila, con el RUN horizontal de tinta que contiene el centro de la caja
    de cara. Medir la tinta de TODA la banda coronilla→barbilla no vale: cualquier cosa que
    suba a la altura de la cara —una mano alzada, un micrófono, el hombro de un plano medio—
    entra en la banda y corre el eje. Medido el 3-ago-2026: en dsc9753 la mano alzada lo
    llevaba a 624 px de 1200 cuando la cabeza está en 358,5, y el generador plantaba la cara
    encima del titular. Siguiendo el run de la cabeza eso no pasa, porque lo que hay al lado
    es tinta separada.

    Las filas donde la columna de la cara no tiene tinta se SALTAN, no se busca la tinta más
    cercana: si la coronilla de la silueta es la de la mano y no la de la cabeza, buscar al
    lado agarraría justo lo que se quiere evitar.
    """
    if not cara:
        return None
    cx = max(0, min(mask.shape[1] - 1, int(round(cara["x"] + cara["ancho"] / 2))))
    y1 = min(mask.shape[0], coronilla + max(1, int(BANDA_EJE * (cuello - coronilla))))
    izq, der = mask.shape[1], -1
    for y in range(coronilla, y1):
        fila = mask[y]
        if not fila[cx]:
            continue
        i = j = cx
        while i > 0 and fila[i - 1]:
            i -= 1
        while j < mask.shape[1] - 1 and fila[j + 1]:
            j += 1
        izq, der = min(izq, i), max(der, j)
    return (izq + der) / 2 if der >= 0 else None


def medir_figura(ruta):
    """Coronilla, cuello y hombros de una silueta PNG con alfa. Todo en px de la imagen."""
    ruta = Path(ruta).expanduser()
    if not ruta.exists():
        raise SystemExit(f"No encuentro la foto: {ruta}\n"
                         f"Tiene que ser un PNG recortado, con fondo transparente.")
    im = Image.open(ruta)
    if im.mode != "RGBA":
        raise SystemExit(f"«{Path(ruta).name}» no tiene canal alfa: no es un recorte.")
    alfa = np.array(im.split()[-1])
    mask = alfa > 128
    filas = mask.sum(axis=1)
    llenas = np.where(filas > 0)[0]
    if not len(llenas):
        raise SystemExit(f"«{Path(ruta).name}» está vacía.")
    coronilla, pie = int(llenas[0]), int(llenas[-1])

    # El cuello es el PRIMER mínimo local del perfil bajando desde la coronilla: la cabeza
    # ensancha, la mandíbula estrecha, y en los hombros el ancho se dispara. Buscar el
    # mínimo «del tercio superior» no vale: en una silueta de cuerpo entero ese tercio ya
    # incluye los hombros, y el mínimo cae en el pecho.
    # La caída se mide contra el ancho MÁXIMO DE LA CABEZA acumulado hasta ese punto, no
    # contra el máximo de la silueta: si la persona tiene un brazo extendido, el máximo
    # global es el brazo y ningún estrechamiento del cuello parece significativo a su lado.
    k = max(3, int(0.015 * (pie - coronilla)))          # ventana de suavizado y de vecindad
    s = np.convolve(filas.astype(float), np.ones(2 * k + 1) / (2 * k + 1), mode="same")
    cuello, pico = None, 0.0
    for i in range(coronilla, pie - k):
        pico = max(pico, s[i])
        if s[i] < 0.90 * pico and s[i] <= s[i + k]:      # estrechó y vuelve a ensanchar
            cuello = i
            break
    if cuello is None or cuello > coronilla + 0.35 * (pie - coronilla):
        cuello = coronilla + int(0.18 * (pie - coronilla))
        print(f"⚠  no encontré el cuello en «{Path(ruta).name}»; lo estimo al 18% de la silueta.")

    # Vision manda si encuentra cara: el perfil de anchos solo es el plan B.
    cara = _cara_ponente(ruta)
    if cara and coronilla < cara["barbilla"] < pie:
        cuello = cara["barbilla"]
    else:
        cara = None
        print(f"⚠  Vision no encontró cara en «{Path(ruta).name}»: mido la cabeza por el "
              f"perfil de la silueta, que se equivoca si la cabeza va ladeada.")

    # Los hombros: donde el ancho supera vez y media el del cuello.
    umbral = filas[cuello] * 1.5
    abajo = np.where(filas[cuello:] > umbral)[0]
    hombros = cuello + int(abajo[0]) if len(abajo) else cuello

    # El EJE de la cabeza, que es por donde se centra la figura en el lienzo. Sin cara de
    # Vision no hay semilla para seguir el run, y toca el plan B: la tinta de la banda
    # coronilla→barbilla, que se corre si algo sube a la altura de la cara. Se avisa arriba.
    eje = _eje_cabeza(mask, cara, coronilla, cuello)
    if eje is None:
        c = np.where(mask[coronilla:max(cuello, coronilla + 1)].any(axis=0))[0]
        eje = (c[0] + c[-1]) / 2 if len(c) else im.width / 2

    # Dónde empieza y acaba la TINTA a lo ancho. «ancho» es el de la imagen entera, que casi
    # siempre trae aire transparente a los lados: para avisar de que la figura se monta sobre
    # el texto hay que mirar el píxel, no la caja del PNG.
    cols = np.where(mask.any(axis=0))[0]

    # Perfil del canto IZQUIERDO de la tinta, por franjas. Sirve para saber si la figura se
    # monta con el texto A ESA ALTURA. La comprobación global no vale: en las piezas del
    # diseñador el titular convive con la CABEZA —que está arriba y a la derecha— y son los
    # hombros, más abajo, los que no pueden tocarlo. Con un único «canto izquierdo» el
    # generador rechazaba fotos que en realidad caben.
    N = 96
    perfil = []
    for i in range(N):
        f0 = coronilla + (pie - coronilla) * i // N
        f1 = max(f0 + 1, coronilla + (pie - coronilla) * (i + 1) // N)
        c = np.where(mask[f0:f1].any(axis=0))[0]
        perfil.append(int(c[0]) if len(c) else im.width)

    # El CANTO: dónde empieza y acaba la tinta en la última franja de la figura. Es lo que hay
    # que esconder cuando la foto es un busto —el corte recto del pecho—, y no es lo mismo que
    # la tinta global: en una figura de cuerpo entero la tinta global la marcan los brazos y el
    # canto son los pies, cuatro veces más estrecho (medido el 16-ago-2026: 1.195 px de tinta
    # global contra 46 de canto en `5-recorte-sucio`). Esconder el canto detrás del banner con
    # la medida global rechazaría tamaños que sí caben.
    f0 = max(coronilla, pie - max(2, int(0.01 * (pie - coronilla))))
    cc = np.where(mask[f0:pie + 1].any(axis=0))[0]
    canto = (int(cc[0]), int(cc[-1])) if len(cc) else (int(cols[0]), int(cols[-1]))

    # La PLUMA del recorte: por encima de la coronilla «dura» (alfa>128) hay unos píxeles de
    # borde suave que en la pieza terminada SÍ se ven, y se ven MULTIPLICADOS por la escala.
    # Importa para la regla de que la cabeza no llega al titular: con la coronilla dura pegada
    # a la línea de base, esa pluma se mete entre las últimas letras. Medido el 16-ago-2026:
    # 2 px de pluma en la foto del panel, que va ampliada 2,94× → 6 px sobre el titular.
    filas_suaves = np.where((alfa > 8).any(axis=1))[0]
    suave = int(filas_suaves[0]) if len(filas_suaves) else coronilla

    return {
        "ancho": im.width, "alto": im.height,
        "coronilla": coronilla, "coronilla_suave": suave, "cuello": cuello, "hombros": hombros,
        "alto_cabeza": cuello - coronilla,
        "eje_cabeza": eje, "cara": cara,
        "tinta_izq": int(cols[0]), "tinta_der": int(cols[-1]),
        "canto_izq": canto[0], "canto_der": canto[1],
        "perfil_izq": perfil, "perfil_y0": coronilla, "perfil_y1": pie,
    }


def canto_izquierdo(m, fx, fy, escala):
    """Devuelve izq(y) → x del canto izquierdo de la FIGURA a esa altura del lienzo.

    Fuera de la figura devuelve infinito, o sea «ahí no estorba». Toma el mínimo de la franja
    y sus dos vecinas: más vale sobrar aire que meter un hombro debajo de una línea de texto.
    """
    p, y0, y1 = m["perfil_izq"], m["perfil_y0"], m["perfil_y1"]

    def izq(y):
        fila = (y - fy) / escala
        if fila < y0 or fila > y1:
            return float("inf")
        i = int((fila - y0) / max(1, y1 - y0) * len(p))
        i = max(0, min(len(p) - 1, i))
        vecinas = p[max(0, i - 1): i + 2]
        return fx + min(vecinas) * escala
    return izq


def encuadrar(ruta, zona, cabeza=CABEZA, coronilla=CORONILLA, centro=0.5):
    """Devuelve (x, y, ancho, alto, medidas) para el <image> del SVG, a plano medio.

    zona    — (x0, y0, x1, y1) del área donde vive la figura: en el 16:9 es el panel azul
              entero, en los verticales el panel de abajo. Lo que sobresalga lo recorta el
              clip del panel, que es justo lo que hace que la figura salga por el borde.
    cabeza  — alto de la cabeza como fracción del ALTO DE LA ZONA, no del lienzo: en 9:16
              el lienzo es tan alto que un porcentaje sobre él daría una cabeza absurda.
    centro  — dónde cae el eje de la CABEZA dentro de la zona, en fracción. Se centra por
              la cabeza y no por la caja de la silueta: con un brazo extendido, centrar por
              la caja deja la cara descuadrada hacia el lado contrario. Desde que el eje se
              mide siguiendo el run de la cabeza (3-ago-2026) el número es literal: 0.70
              pone la cara en el 70 % del ancho de la zona, sea la postura la que sea. Antes
              había que compensarlo a mano foto por foto.
    """
    m = medir_figura(ruta)
    if m["alto_cabeza"] <= 0:
        raise SystemExit(f"No pude medir la cabeza en «{Path(ruta).name}».")
    x0, y0, x1, y1 = zona
    zw, zh = x1 - x0, y1 - y0

    escala = (cabeza * zh) / m["alto_cabeza"]
    ancho, alto = m["ancho"] * escala, m["alto"] * escala
    y = y0 + coronilla * zh - m["coronilla"] * escala

    x = x0 + zw * centro - m["eje_cabeza"] * escala

    visible = (y1 - y) / escala + m["coronilla"]          # hasta dónde del cuerpo se ve
    m["cabezas_visibles"] = (visible - m["coronilla"]) / m["alto_cabeza"]
    m["escala"] = escala
    # Cortar la figura por abajo es el recurso; cortarla por un LADO es un defecto: se lee
    # como un error de montaje. Se mide contra la zona para que el generador pueda avisar.
    m["desborde_izq"] = max(0.0, x0 - x)
    m["desborde_der"] = max(0.0, (x + ancho) - x1)
    return x, y, ancho, alto, m


def aviso_desborde(m, tolerancia=0.02, zona_ancho=None, recorta=True):
    """Texto de aviso si la figura se sale por un lado más de lo tolerable, o None.

    `recorta` dice si la pieza CORTA lo que se sale. Cuando no lo corta —el flyer 16:9 deja
    que la figura salga de la silueta, como hace el diseñador— salirse no es un defecto y el
    aviso no debe decir que «se verá cortada»: sería mentira y llevaría a encoger la foto."""
    if not zona_ancho:
        return None
    partes = []
    for lado, k in (("izquierda", "desborde_izq"), ("derecha", "desborde_der")):
        if m[k] > tolerancia * zona_ancho:
            partes.append(f"{m[k]:.0f} px por la {lado}")
    if not partes:
        return None
    if not recorta:
        return ("· la figura sale " + " y ".join(partes) + " de la silueta. Eso está bien: en las "
                "piezas del diseñador el cuerpo se sale de la forma.")
    return ("⚠  la figura se sale " + " y ".join(partes) + " de su panel: se verá cortada.\n"
            "     Baja --cabeza, mueve --foto-centro, o usa una foto de postura más compacta "
            "(un brazo extendido ensancha mucho la silueta).")


if __name__ == "__main__":
    import sys, json
    for r in sys.argv[1:]:
        print(r)
        print(json.dumps(medir_figura(r), indent=2, ensure_ascii=False))
