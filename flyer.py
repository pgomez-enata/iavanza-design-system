#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
flyer.py — arma el flyer de evento 16:9 de IAvanza, el mismo que usan hoy.

Es la composición del webinar de Cenntro: columna blanca a la izquierda con logo,
titular (el arranque EN AZUL, el resto en ink), regla, bajada, píldoras y logos de aliados;
a la derecha el rayo del isotipo a sangre con su trama de puntos, la foto del ponente
suelta encima y su banner; y la barra inferior azul/ink.

Todo el texto va en Archivo convertido a trazo: se ve igual en cualquier máquina.

EJEMPLO — el flyer de la imagen de referencia:

    python3 flyer.py \\
      --antetitulo "ÚLTIMA MILLA INTELIGENTE:" \\
      --titulo "Emprender con movilidad eléctrica y modelos de negocio sostenibles" \\
      --bajada "El futuro del transporte como oportunidad de negocio" \\
      --fecha "AGOSTO|06 DE 2026" --hora "7:00 P. M." --modalidad online \\
      --expositor "BILLY ROMERO" --puesto "CEO Cenntro Electric" \\
      --foto una carpeta local\\
      --salida _salida/flyer-cenntro.svg --png

Otros usos:

    python3 flyer.py banner "BILLY ROMERO" "CEO Cenntro Electric"   # sólo el banner
    python3 flyer.py --plantilla                                    # el flyer en blanco

Los saltos de línea se fuerzan con « | ». Sin él, el texto se reparte solo.
"""

import argparse, base64, json, subprocess, sys
from pathlib import Path
import auditoria
from entorno import exige
from piezas import (Pildora, Banner, Texto, envolver, inline, repartir, equilibrar, imagen,
                   silueta_rayo, silueta_borde, XBOLD, BOLD, REGULAR, PRIM, ROLE, RAIZ, TOK)

# ───────────────────────────────────────────── anatomía (medida en la referencia)
W, H       = 1920, 1080
MARGEN     = 128
CORTE      = 0.49 * W          # dónde pasa el blanco al azul
LOGO_Y     = 96
LOGO_W     = 480
TIT_CAP    = 36                # caja alta del antetítulo y del título
TIT_INTER  = 54                # línea base a línea base
TIT_BASE   = 300               # primera línea base
REGLA_W    = 276
REGLA_ALTO = 6
BAJ_CAP    = 30
BAJ_INTER  = 46
PILL_ALTO  = 58
PILL_Y     = 759
PILL_GAP   = 62
ALIADOS_Y  = 917
ALIADOS_H  = 47
BARRA_H    = 48
BANNER_W   = 435
BANNER_X   = 1270
BANNER_Y   = 752
# La silueta del rayo, colocada para 16:9. Sale de la tarjeta que aprobó Piero (allí la forma
# mide 0.895 del alto), reescalada a 1.32 para que la masa azul llegue al 53% del ancho, que es
# donde acaba la columna de texto. Con estos tres números el canto del asta pasa por x=950 a la
# altura de las píldoras: nunca se mete debajo del texto. Ver piezas.silueta_rayo.
SIL        = dict(alto=1.320, derecha=1.031, arriba=-0.0926)
FOTO_X     = 970               # la foto se recorta a este canto: la columna de texto acaba en 941

# ── modelo SIN FOTO: el panel se llena de contenido ───────────────────────────────────────
# Cuando el evento no tiene retrato del ponente, el panel derecho no se deja vacío: se ocupa
# con los puntos de «lo que aprenderás», icono + texto en blanco sobre el azul. La técnica es
# la de rehacer la jerarquía con tipografía y contenido en vez de dejar el hueco donde iba la
# cara; ver DESIGN.md, «El flyer de evento sin foto del ponente».
#
# PUNTOS_X = 1240 no es de ojo: el rayo es diagonal, así que el borde del azul se mueve con la
# altura. Medido sobre el PNG del 8-ago-2026, entre y=280 e y=700 el azul empieza como muy a la
# derecha en x=1213, así que 1240 deja 27 px de sobra en el punto más ajustado. Si cambias SIL,
# vuelve a medirlo: el generador avisa si un punto se sale por la derecha, pero NO puede saber
# solo si se ha caído sobre el blanco.
PUNTOS_X    = 1240
PUNTOS_Y    = 292             # alto del icono de la primera fila
PUNTOS_PASO = 112             # de una fila a la siguiente. Con 4 filas y 66 px de icono el
                              # bloque mide 402 px y cabe en la banda 292–700 (408 px). A 122
                              # se salía a 724 y dejaba sólo 28 px de aire hasta el banner.
PUNTOS_ICO  = 66              # alto del icono
PUNTOS_MAX  = 4               # más de cuatro y chocan con el banner del expositor (y=752)
PUNTOS_FIN  = 700             # el bloque no baja de aquí: 52 px de aire antes del banner
PUNTOS_AIRE = 40              # se le quita al ancho útil para que el texto no bese la trama

# ── por qué aquí NO hay retrato en círculo ───────────────────────────────────────────────
# Lo hubo hasta el 13-ago-2026: un headshot corporativo —cabeza y hombros, cortado recto al
# pecho— no sirve como figura a sangre, y se metía en un círculo con filo blanco. Piero lo
# retiró: «no puedes encerrar caras en círculos», el círculo no es una forma de la marca y la
# pieza se salía de la línea gráfica. Ver DECISIONES.md nº 12.
# Lo que se hace ahora con un busto: fundir su canto inferior en la masa azul —lo que hace
# flyer_vertical.py con `FUNDIDO`— o, mejor, pedir una foto de medio cuerpo.
# `variante-B-circulo-16x9.png` en 04 Marca/flyer_puyadores_zo/ se queda como está: lo ya
# publicado no se retoca.


# La de empotrar imágenes vive en piezas.py; aquí queda el nombre de siempre.
_imagen = imagen


def _canto_a_la_vista(png, minimo=100):
    """Columnas de CANTO RECTO visibles en el PNG ya renderizado. (0, None) si está limpio.

    Es la comprobación de frente 7 —el fallo silencioso— para las fotos: el generador coloca la
    figura por su silueta, o sea por el píxel más bajo de cada columna, y con eso NO puede saber
    que la foto se corta en recto a media altura. Una fila de butacas, una mesa o el borde de un
    recorte dejan un canto que el modelo no ve y el PNG sí. Medido el 16-ago-2026 con la foto de
    un panel: 117 columnas cortadas en y=972 y el generador dijo que todo bien.

    Un corte es un salto de color fuerte que ocurre en la MISMA fila a lo largo de cientos de
    columnas, con azul liso del panel debajo; un hombro de verdad es diagonal y reparte ese salto
    entre muchas filas. Sin la condición del azul, una CAMISA DE CUADROS marca igual.
    Se saltan las columnas del banner —su techo es un canto falso— y las filas de la barra del
    pie, donde apoyarse es justo lo que se busca.
    """
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGB")).astype(int)
    alto = a.shape[0]
    pan = a[:, FOTO_X:]
    azul = (pan[:, :, 2] >= 150) & (pan[:, :, 2] - pan[:, :, 0] >= 80)
    salto = np.abs(np.diff(pan, axis=0)).sum(axis=2) > 40
    n = alto - 5
    salto[:n] &= azul[5:] & ~azul[:n]
    salto[n:] = False
    salto[:, BANNER_X - 6 - FOTO_X: BANNER_X + BANNER_W + 6 - FOTO_X] = False
    cuenta = salto.sum(axis=1)
    cuenta[alto - BARRA_H - 7:] = 0
    y = int(np.argmax(cuenta))
    return (int(cuenta[y]), y) if cuenta[y] >= minimo else (0, None)


def _panel_puntos(puntos):
    """Los puntos de «lo que aprenderás», en el panel azul, cuando no hay foto.

    Cada punto es «icono:texto», y el texto admite « | » para forzar el salto de línea, igual
    que en el resto del sistema. El icono se busca en su variante `-blanco`: sobre el azul
    saturado del panel, el icono en color primario desaparece.
    """
    BLANCO = PRIM["blanco"]
    fuera = []
    if not puntos:
        return fuera
    tope, arriba = PUNTOS_MAX, PUNTOS_Y
    if len(puntos) > tope:
        print(f"  · {len(puntos)} puntos y sólo entran {tope}. Fuera queda "
              f"«{'», «'.join(s.partition(':')[2].replace('|', ' ') for s in puntos[tope:])}».")
        puntos = puntos[:tope]

    # ── parsear y validar antes de medir nada
    items = []
    for spec in puntos:
        icono, _, txt = spec.partition(":")
        icono, txt = icono.strip(), txt.strip()
        if not txt:
            print(f"  ⚠  el punto «{spec}» no trae texto; formato: icono:Texto del punto")
            continue
        if not (RAIZ / "iconos" / f"{icono}-blanco.svg").exists():
            print(f"  ⚠  no existe el icono «{icono}»: mira `ls iconos/` y usa el nombre base.")
            continue
        items.append((icono, txt))
    if not items:
        return fuera

    # ── un tamaño de texto COMÚN a todos los puntos, el mayor que quepa
    # Antes esto recortaba a 2 líneas y tiraba el resto del texto: el punto salía a medias y la
    # pieza parecía correcta. Ahora se encoge el cuerpo hasta que TODOS caben en 2 líneas, que
    # es lo que ya hace el resto del sistema con el rol y el nombre del banner. El icono no
    # cambia de tamaño: la columna tiene que quedar alineada.
    ancho_txt = W - MARGEN - (PUNTOS_X + PUNTOS_ICO + PUNTOS_ICO * Pildora.GAP) - PUNTOS_AIRE
    cap0 = PUNTOS_ICO * Pildora.CAP
    cap = None
    for k in (1.0, 0.96, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72):
        t = BOLD.tam_para_caja_alta(cap0 * k)
        if all(len(repartir(txt, BOLD, t, ancho_txt)) <= 2 for _, txt in items):
            cap = cap0 * k
            if k < 1.0:
                print(f"  · los puntos del panel no cabían a cuerpo pleno: los encogí a "
                      f"{k*100:.0f}% ({cap:.1f} px de caja alta)")
            break
    if cap is None:
        cap = cap0 * 0.72
        largo = max(items, key=lambda it: len(it[1]))[1]
        print(f"  ⚠  «{largo[:40]}…» no cabe en dos líneas ni al 72%: el punto va a salir "
              f"cortado. Acórtalo o pártelo con « | ».")
    tam = BOLD.tam_para_caja_alta(cap)
    inter = PUNTOS_ICO * Pildora.INTERLINEA
    tx = PUNTOS_X + PUNTOS_ICO + PUNTOS_ICO * Pildora.GAP

    # ── el bloque, centrado en la banda libre entre la cabecera del panel y el banner
    alto_bloque = (len(items) - 1) * PUNTOS_PASO + PUNTOS_ICO
    y0 = int(arriba + max(0, (PUNTOS_FIN - arriba - alto_bloque) // 2))
    # PUNTOS_FIN es el objetivo de centrado; BANNER_Y es el choque de verdad. Pasarse del
    # primero sólo aprieta el aire, y eso es una nota. Pasarse del segundo rompe la pieza.
    fin_real = y0 + alto_bloque
    if fin_real > BANNER_Y:
        print(f"  ⚠  el bloque de puntos acaba en y={fin_real} y el banner empieza en "
              f"{BANNER_Y}: se van a montar. Quita un punto.")
    elif fin_real > PUNTOS_FIN:
        print(f"  · el bloque llega a y={fin_real}, {BANNER_Y-fin_real} px por encima del "
              f"banner: cabe, pero con poco aire.")

    ancho_max = 0
    for i, (icono, txt) in enumerate(items):
        y = y0 + i * PUNTOS_PASO
        lineas = repartir(txt, BOLD, tam, ancho_txt)[:2]
        partes = [inline(RAIZ / "iconos" / f"{icono}-blanco.svg", f"pt{i}-",
                         PUNTOS_X, y, PUNTOS_ICO, PUNTOS_ICO)]
        if len(lineas) == 1:
            bases = [y + PUNTOS_ICO / 2 + cap / 2]
        else:
            bases = [y + cap + j * inter for j in range(len(lineas))]
        for l, by in zip(lineas, bases):
            partes.append(BOLD.paths(l, tam, tx, by, BLANCO))
            ancho_max = max(ancho_max, tx + BOLD.ancho(l, tam))
        fuera.append(f'<g>{"".join(partes)}</g>')

    if ancho_max > W - MARGEN:
        print(f"  ⚠  el punto más largo acaba en x={ancho_max:.0f} y el margen derecho está en "
              f"{W - MARGEN}: se sale de la pieza.")
    else:
        print(f"  · panel de puntos: {len(items)} filas, y {y0}–{y0+alto_bloque}, "
              f"texto hasta x={ancho_max:.0f} (margen en {W - MARGEN})")
    return fuera


def construir(a):
    AZUL, INK, BLANCO = ROLE["primario"], PRIM["ink"], PRIM["blanco"]
    p = []

    # ---- lienzo y silueta ----
    # La forma sobre la que va la foto es el RAYO del isotipo, gigante y a sangre, como en las
    # piezas del diseñador. Antes era una curva en S inventada por mí.
    p.append(f'<rect width="{W}" height="{H}" fill="{BLANCO}"/>')
    defs, silueta, tram_sil = silueta_rayo(W, H, **SIL)
    p.append(f'<defs>{defs}</defs>')
    p.append(silueta)
    recortar = getattr(a, "recorte_silueta", False) and bool(a.foto)
    if not recortar:
        # ⚠️ `silueta_rayo` devuelve la trama APARTE desde el 13-ago-2026. Si no se añade
        # aquí, la pieza sale sin la trama de puntos y NADIE se queja: comprobado, el 16:9
        # se generó sin ella hasta que se contaron las apariciones de `url(#sil-pts)`.
        p.append(tram_sil)
    if a.foto:
        # El encuadre lo decide encuadre.py a partir del tamaño de la CABEZA, no de la caja
        # de la silueta: encajar la silueta entera deja la cara diminuta en cuanto la foto
        # es de cuerpo entero, que es justo lo que no hacen las piezas del diseñador.
        # La foto NO se recorta: en las piezas del diseñador el cuerpo se sale de la forma, y
        # un canto recto le cortaba el brazo en seco. Lo que sí se vigila es que no llegue a la
        # columna de texto.
        # `--foto-centro` es el eje de la CABEZA dentro del panel, y desde el 3-ago-2026 el
        # número es literal (antes el eje se medía mal y había que compensarlo foto a foto).
        # El defecto 0.253 reproduce el flyer de Puyadores. Aquí el encuadre se afina por
        # pieza —lo que se busca es el MISMO aire a los dos lados del panel, y eso depende de
        # la postura—, así que una foto muy asimétrica todavía puede pedir el flag.
        from encuadre import encuadrar, aviso_desborde
        # `--foto-centro` por defecto es None, no 0.253: hace falta distinguir «no lo dieron»
        # de «lo dieron y da la casualidad de que vale el defecto», porque el corrimiento
        # automático de abajo NO debe pisar un encuadre puesto a mano. Con el defecto numérico,
        # `not a.foto_centro` era siempre falso y la corrección no llegó a correr nunca.
        CENTRO_DEF = 0.253
        centro = a.foto_centro if a.foto_centro is not None else CENTRO_DEF

        # ── las dos reglas que cerró Piero el 13-ago-2026 sobre este mismo 16:9 ──────────────
        #   1. «la cara no debe pasar de la línea de LUNES DE PUYADORES» → el alto de la CARA
        #      (la caja de Vision, no la coronilla) empieza en la línea de base del antetítulo,
        #      que es TIT_BASE. Antes la cara subía hasta arriba del todo, al nivel del logo.
        #   2. «la foto no debe estar por detrás de los textos» → cero solape. Correr la figura
        #      no siempre alcanza —con el brazo extendido faltaban 136 px y con el recorte
        #      sucio 165—, así que cuando no alcanza se ENCOGE la cabeza hasta que despeja. Una
        #      figura más pequeña es un compromiso; una figura por debajo del texto es un
        #      defecto, y hasta hoy salía publicado.
        #   3. (16-ago-2026, sobre esta misma pieza) «el busto puede ir más grande y el límite
        #      lo más bajo posible, para que no parezca mal montada» → la figura SE APOYA EN LA
        #      BARRA DEL PIE. El defecto es medido, no de ojo: con la foto del caso 1 —un busto
        #      de 1,6 cabezas— el canto recto del pecho caía en y=733 con 347 px de azul vacío
        #      debajo, que es exactamente el aspecto de collage. Aquí no hay banner ancho
        #      detrás del que esconderlo como en los verticales; lo único que tapa es la BARRA
        #      DEL PIE, que se dibuja después de la foto. Así que el canto tiene que llegar
        #      hasta ella: primero BAJANDO, que no cuesta tamaño, y creciendo sólo lo que falte.
        # Las tres se resuelven a la vez, porque encoger cambia dónde cae la cara y bajar la
        # figura cambia dónde cae el hombro: se prueba de mayor a menor y gana el primer tamaño
        # que las cumple.
        AIRE_TXT  = 24
        AIRE_CARA = 0.03 * H          # aire mínimo entre la barbilla y el techo del banner
        SUELO     = H - BARRA_H + 6   # la barra se dibuja DESPUÉS de la foto: 6 px dentro basta
        auto = a.foto_centro is None

        def _tope_barbilla(fx, esc, c):
            """Hasta dónde puede bajar la BARBILLA sin que el banner del expositor tape la cara.

            No es una preferencia de composición: el banner se dibuja ENCIMA de la foto, así que
            hundir la figura sin este tope rompería en silencio la regla de marca de que el
            texto no tapa un rostro. Si la cara no llega a caer sobre el banner —queda a su
            izquierda— no hay tope y la figura puede hundirse lo que haga falta.
            """
            if not a.expositor or not c:
                return float("inf")
            cx0 = fx + c["x"] * esc
            if cx0 + c["ancho"] * esc <= BANNER_X or cx0 >= BANNER_X + BANNER_W:
                return float("inf")
            return BANNER_Y - AIRE_CARA

        def _coloca(cab):
            """Colocación completa a ese tamaño de cabeza: corrimiento, bajada y hundido.

            El orden es el que es y no da igual: primero el corrimiento, que es sólo horizontal
            y no depende de la altura; luego la bajada de la regla 1; y al final el hundido del
            busto, que necesita saber si la cara ha quedado o no sobre el banner.
            """
            fx, fy, fw, fh, m = encuadrar(a.foto, (FOTO_X, 0, W, H), cabeza=cab,
                                          centro=centro, coronilla=a.coronilla)
            e, c = m["escala"], m.get("cara")
            falta = (CORTE + AIRE_TXT) - (fx + m["tinta_izq"] * e)
            margen_der = (W - 8) - (fx + m["tinta_der"] * e)
            corro = min(max(0.0, falta), max(0.0, margen_der)) if auto else 0.0
            fx += corro
            baja = hunde = 0.0
            if c and auto:
                baja = max(0.0, TIT_BASE - (fy + c["y"] * e))       # 1 · la cara no sube
                fy += baja
                # 3 · y ahora al revés: hundirla hasta la barra, sin pasar del tope de la
                #     barbilla. Una figura que YA llega al suelo da falta ≤ 0 y no se mueve.
                hunde = min(max(0.0, SUELO - (fy + m["perfil_y1"] * e)),
                            max(0.0, _tope_barbilla(fx, e, c) - (fy + (c["y"] + c["alto"]) * e)))
                fy += hunde
            return dict(fx=fx, fy=fy, fw=fw, fh=fh, m=m, e=e, c=c, corro=corro, baja=baja,
                        hunde=hunde, resto=falta - corro, canto=fy + m["perfil_y1"] * e)

        # ── cuánto tiene que CRECER el busto para llegar a la barra ──────────────────────────
        # El tamaño no se tantea: se despeja. Con la barbilla puesta en su tope, del mentón al
        # canto quedan (perfil_y1 − barbilla) px de foto, y esos píxeles tienen que cubrir lo que
        # va del tope al suelo. De ahí sale la escala exacta, y con ella la cabeza.
        # Si NO hay tope de barbilla, tampoco hay nada que crecer: bajar ya alcanza.
        cab0 = a.cabeza
        p0 = _coloca(cab0)
        if auto and p0["c"] and p0["canto"] < SUELO - 2:
            c0, e0, m0 = p0["c"], p0["e"], p0["m"]
            tope = _tope_barbilla(p0["fx"], e0, c0)
            bajo_menton = m0["perfil_y1"] - (c0["y"] + c0["alto"])
            if tope < float("inf") and bajo_menton > 0:
                e_fin = min((SUELO - tope) / bajo_menton,               # llegar a la barra
                            (tope - TIT_BASE) / c0["alto"],             # regla 1: la cara no sube
                            (W - 8 - (CORTE + AIRE_TXT)) /              # no salirse por la derecha
                            max(1, m0["tinta_der"] - m0["tinta_izq"]))
                if e_fin > e0:
                    cab0 = e_fin * m0["alto_cabeza"] / H
                    print(f"  · es un busto de {m0['perfil_y1']/m0['alto_cabeza']:.1f} cabezas y "
                          f"su canto recto quedaba a la vista en y={p0['canto']:.0f}, con "
                          f"{SUELO-p0['canto']:.0f} px de azul vacío debajo: crezco la cabeza del "
                          f"{a.cabeza*100:.0f} % al {cab0*100:.0f} % del alto para que se apoye "
                          f"en la barra del pie")

        eleg = None
        for paso in range(13):                       # 100 % → 40 % de la cabeza, de 5 en 5
            cab = cab0 * (1 - 0.05 * paso)
            pl = p0 if (paso == 0 and cab0 == a.cabeza) else _coloca(cab)
            if not auto or pl["resto"] <= 0:
                eleg = (paso, cab, pl)
                break
        if eleg is None:                              # ni al 40 % despeja: se avisa y se deja
            eleg = (paso, cab, pl)
        paso, cab, pl = eleg
        fx, fy, fw, fh, fm, esc = pl["fx"], pl["fy"], pl["fw"], pl["fh"], pl["m"], pl["e"]
        c = pl["c"]
        if auto:
            if pl["baja"] > 1:
                print(f"  · bajé la figura {pl['baja']:.0f} px: la cara pasaba de la línea del "
                      f"antetítulo (y={TIT_BASE})")
            if pl["hunde"] > 1:
                print(f"  · hundí la figura otros {pl['hunde']:.0f} px hasta que su canto "
                      f"llegó a y={pl['canto']:.0f} (la barra empieza en {H-BARRA_H})")
            if pl["corro"] > 1:
                print(f"  · moví la figura {pl['corro']:.0f} px a la derecha: se montaba con la "
                      f"columna de texto")
            if paso:
                print(f"  · encogí la cabeza al {100-5*paso:.0f} % ({cab:.3f} del alto): "
                      f"correrla no bastaba para despejar el texto")
            if pl["resto"] > 0:
                print(f"  ⚠  aún se monta {pl['resto']:.0f} px con el texto ni encogiendo la "
                      f"cabeza al {100-5*paso:.0f} %.\n"
                      f"     Esta foto no sirve para el 16:9: usa una de postura más compacta.")
            if pl["canto"] < SUELO - 2:
                print(f"  ⚠  el canto recto de la foto se ve: acaba en y={pl['canto']:.0f} y la "
                      f"barra del pie no empieza hasta {H-BARRA_H}, así que quedan "
                      f"{H-BARRA_H-pl['canto']:.0f} px de azul vacío debajo de la figura.\n"
                      f"     Pasa cuando la cara ya no puede bajar más sin que el banner la "
                      f"tape. Lo bueno de verdad es una foto de medio cuerpo.")

        img = (f'<image href="{_imagen(a.foto)}" x="{fx:.0f}" y="{fy:.0f}" '
               f'width="{fw:.0f}" height="{fh:.0f}"/>')
        if recortar:
            if fm.get("cara"):
                # misma salvaguarda que en los verticales: el recorte no «tapa» un rostro,
                # lo BORRA. Ver el aviso de flyer_vertical.py para los números medidos.
                c = fm["cara"]
                esc = fm["escala"]
                cx0 = fx + c["x"] * esc
                cy0, cy1 = fy + c["y"] * esc, fy + (c["y"] + c["alto"]) * esc
                canto_sil = silueta_borde(W, H, **SIL)
                fuera = [y for y in range(int(cy0), int(cy1) + 1, 4) if cx0 < canto_sil(y)]
                if fuera:
                    d = max(canto_sil(y) - cx0 for y in fuera)
                    print(f"  ⚠️⚠️  EL RECORTE SE COME LA CARA: el rostro asoma {d:.0f} px por "
                          f"la izquierda del canto, entre y={fuera[0]} y y={fuera[-1]}. Con "
                          f"--recorte-silueta ese trozo DESAPARECE. Sube --foto-centro o no "
                          f"uses el recorte con esta foto.")
            p.append(f'<g clip-path="url(#sil-recorte)">{img}</g>')
            p.append(tram_sil)
        else:
            p.append(img)
        av = aviso_desborde(fm, zona_ancho=W - FOTO_X, recorta=False)
        if av:
            print("  " + av)
        # El mismo defecto lo puede haber cantado ya el corrimiento automático de arriba, con
        # los px exactos que faltan. Si fue así, no se repite: dos avisos del mismo problema
        # con números distintos se leen como dos problemas.
        izq = fx + fm["tinta_izq"] * fm["escala"]
        if izq < CORTE + AIRE_TXT and a.foto_centro is not None:
            print(f"  ⚠  la figura llega a x={izq:.0f} y la columna de texto acaba en {CORTE:.0f}: "
                  f"se va a montar sobre el texto.\n"
                  f"     Baja --cabeza o mueve --foto-centro hacia la derecha.")
        print(f"  · foto: cabeza {fm['alto_cabeza'] * fm['escala']:.0f} px "
              f"({cab * 100:.0f}% del alto), se ve hasta {fm['cabezas_visibles']:.1f} cabezas")
    else:
        # El velo se queda siempre: es la textura del panel, no parte del andamio.
        p.append(f'<g clip-path="url(#sil-recorte)">'
                 f'<rect x="{FOTO_X}" y="150" width="{W-FOTO_X}" height="{H}" fill="{BLANCO}" fill-opacity=".10"/></g>')
        # El rótulo SÍ es andamio: dice dónde va la foto que falta. Con --sin-foto se calla,
        # y entonces la pieza es publicable con el panel limpio (evento cuyo ponente aún no
        # tiene retrato). Sin el flag sigue saliendo, que es lo que evita publicar un hueco
        # por descuido.
        if not getattr(a, "sin_foto", False):
            p.append(BOLD.paths("FOTO DEL PONENTE AQUÍ", BOLD.tam_para_caja_alta(26), 1210, 560, BLANCO))
            p.append(REGULAR.paths("PNG con fondo transparente", REGULAR.tam_para_caja_alta(20), 1210, 610, BLANCO))
        else:
            p.extend(_panel_puntos(getattr(a, "punto", None) or []))

    # ---- barra inferior ----
    p.append(f'<rect x="0" y="{H-BARRA_H}" width="{CORTE:.0f}" height="{BARRA_H}" fill="{AZUL}"/>')
    p.append(f'<rect x="{CORTE:.0f}" y="{H-BARRA_H}" width="{W-CORTE:.0f}" height="{BARRA_H}" fill="{INK}"/>')

    # ---- logo ----
    p.append(inline(RAIZ / "logo" / "iavanza-lockup.svg", "lk-", MARGEN, LOGO_Y, LOGO_W))

    # ---- antetítulo + título ----
    # Se prueba de mayor a menor hasta que el bloque entero (título + regla + bajada)
    # deja de chocar con la fila de píldoras. Así un título largo no rompe la pieza.
    anchoTxt = CORTE - MARGEN - 16
    for cap in (TIT_CAP, 34, 32, 30, 28, 26, 24):
        tam, inter = XBOLD.tam_para_caja_alta(cap), cap * 1.5
        l_ante = repartir(a.antetitulo.upper(), XBOLD, tam, anchoTxt) if a.antetitulo else []
        l_tit  = repartir(a.titulo.upper(), XBOLD, tam, anchoTxt) if a.titulo else []
        capb   = cap * BAJ_CAP / TIT_CAP
        tamb   = BOLD.tam_para_caja_alta(capb)
        l_baj  = equilibrar(a.bajada, BOLD, tamb, anchoTxt) if a.bajada else []
        fin = (TIT_BASE + (len(l_ante) + len(l_tit) - 1) * inter) + 46 + 76 + (len(l_baj) - 1) * (capb * 1.53)
        if fin <= PILL_Y - 52:
            break
    if cap < TIT_CAP:
        print(f"  · el título es largo: bajé la caja alta de {TIT_CAP} a {cap:.0f} para que cuadre")

    # El arranque va EN AZUL y el resto en ink, igual que en los verticales (Piero, 2-ago-2026).
    # Antes era al revés —antetítulo en ink, título en azul—, que es como estaba la pieza de
    # referencia; se unificó para que el ojo entre siempre por el azul.
    y = TIT_BASE
    for l in l_ante:
        p.append(XBOLD.paths(l, tam, MARGEN, y, AZUL)); y += inter
    for l in l_tit:
        p.append(XBOLD.paths(l, tam, MARGEN, y, INK)); y += inter

    # ---- regla ----
    y_regla = y - inter + 46
    p.append(f'<rect x="{MARGEN}" y="{y_regla:.0f}" width="{REGLA_W}" height="{REGLA_ALTO}" fill="{AZUL}" rx="{REGLA_ALTO/2}"/>')

    # ---- bajada ----
    yb = y_regla + 76
    for l in l_baj:
        p.append(BOLD.paths(l, tamb, MARGEN, yb, INK)); yb += capb * 1.53

    # ---- píldoras ----
    x = MARGEN
    pills = []
    if a.fecha:     pills.append(("fecha", a.fecha.split("|")))
    if a.hora:      pills.append(("hora", a.hora.split("|")))
    if a.modalidad:
        icono = "modalidad" if a.modalidad.lower().startswith("onl") else "presencial"
        etiqueta = a.modalidad.upper() if "|" in a.modalidad else f"MODALIDAD|{a.modalidad.upper()}"
        pills.append((icono, etiqueta.split("|")))
    if a.lugar:     pills.append(("lugar", a.lugar.upper().split("|")))
    objetos = [Pildora(ic, [l.strip() for l in ln]) for ic, ln in pills]
    if objetos:
        disponible = CORTE - MARGEN - 24
        alto, gap = PILL_ALTO, PILL_GAP
        suma = sum(o.medir(alto)[0] for o in objetos)
        if suma + gap * (len(objetos) - 1) > disponible:      # no caben: encogen todas por igual
            alto = max(40.0, alto * (disponible - gap * (len(objetos) - 1)) / suma)
            gap = gap * alto / PILL_ALTO
            print(f"  · las píldoras no cabían: bajé el icono de {PILL_ALTO} a {alto:.0f}")
        # 40 es el piso: por debajo el texto no se lee. Si aun encogidas se pasan del corte,
        # el texto acabaría en ink sobre el panel azul, así que hay que decirlo.
        ancho_real = sum(o.medir(alto)[0] for o in objetos) + gap * (len(objetos) - 1)
        if ancho_real > disponible:
            print(f"  ⚠  las píldoras se salen {ancho_real - disponible:.0f} px hacia el panel azul.\n"
                  f"     Junta datos en una sola píldora de dos líneas o quita una: "
                  f"cuatro rara vez caben en 16:9.")
        base = PILL_Y + (PILL_ALTO - alto) / 2
        for o in objetos:
            g, w = o.svg(x, base, alto)
            p.append(g); x += w + gap

    # ---- logos de aliados ----
    x = MARGEN
    for ruta in (a.aliados or []):
        ruta = Path(ruta)
        if not ruta.is_absolute():
            ruta = RAIZ / ruta
        if not ruta.exists():
            print(f"  ⚠  no encuentro el logo de aliado: {ruta}"); continue
        if ruta.suffix.lower() == ".svg":
            import re as _re
            vb = _re.search(r'viewBox="([\d.\s-]+)"', ruta.read_text(encoding="utf-8")).group(1).split()
            w = ALIADOS_H * float(vb[2]) / float(vb[3])
            p.append(inline(ruta, f"al{x:.0f}-", x, ALIADOS_Y, w, ALIADOS_H))
        else:
            from PIL import Image
            iw, ih = Image.open(ruta).size
            w = ALIADOS_H * iw / ih
            p.append(f'<image href="{_imagen(ruta)}" x="{x}" y="{ALIADOS_Y}" width="{w:.0f}" height="{ALIADOS_H}"/>')
        x += w + 56

    # ---- banner del expositor ----
    if a.expositor:
        b = Banner(a.expositor, a.puesto or "", a.rol, a.variante_banner)
        alto = BANNER_W * b.H / b.W
        p.append(f'<svg x="{BANNER_X}" y="{BANNER_Y}" width="{BANNER_W}" height="{alto:.1f}" '
                 f'viewBox="0 0 {b.W} {b.H}" overflow="visible">{b.cuerpo()}</svg>')

    cab = ('<!-- GENERADO por flyer.py — flyer de evento IAvanza 1920x1080.\n'
           '     Texto en Archivo convertido a trazo. Autocontenido: la foto va empotrada.\n'
           '     Para cambiar algo, vuelve a correr flyer.py con otros textos. -->\n')
    return envolver("\n".join(p), W, H, f"IAvanza — {a.titulo or 'flyer de evento'}", cab)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "banner":
        nombre = sys.argv[2] if len(sys.argv) > 2 else "NOMBRE"
        puesto = sys.argv[3] if len(sys.argv) > 3 else ""
        var = "azul" if "--azul" in sys.argv else "claro"
        dest = RAIZ / "_salida" / f"banner-{nombre.lower().replace(' ', '-')}-{var}.svg"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(Banner(nombre, puesto, variante=var).svg(), encoding="utf-8")
        print(f"✓ {dest.relative_to(RAIZ)}")
        return

    ap = argparse.ArgumentParser(description="Flyer de evento IAvanza 16:9",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--antetitulo", default="", help="El arranque del titular, EN AZUL. Ej: «ÚLTIMA MILLA INTELIGENTE:»")
    ap.add_argument("--titulo", default="", help="El resto del titular, en ink. Se reparte solo; usa | para forzar salto")
    ap.add_argument("--bajada", default="", help="Una o dos líneas de apoyo, en ink")
    ap.add_argument("--fecha", default="", help="Ej: «AGOSTO|06 DE 2026»")
    ap.add_argument("--hora", default="", help="Ej: «7:00 P. M.»")
    ap.add_argument("--modalidad", default="", help="online | presencial | o tu propio texto con |")
    ap.add_argument("--lugar", default="", help="Sede del evento. Ej: «HOTEL CATALONIA|SANTO DOMINGO»")
    ap.add_argument("--expositor", default="", help="Nombre del ponente")
    ap.add_argument("--puesto", default="", help="Cargo del ponente")
    ap.add_argument("--rol", default="EXPOSITOR", help="Etiqueta de la pestaña (EXPOSITOR, PANELISTA, MODERA…)")
    ap.add_argument("--variante-banner", default="claro", choices=["claro", "azul"], dest="variante_banner")
    ap.add_argument("--cabeza", type=float, default=0.30,
                    help="Alto de la cabeza como fracción del alto del panel. 0.30 = plano medio")
    ap.add_argument("--foto-centro", type=float, default=None, dest="foto_centro",
                    help="Dónde cae el eje de la cabeza dentro del panel (0-1). 0.253 deja la "
                         # el %% es obligatorio: argparse interpola los help, y «% d» es una
                         # conversión válida, así que «63 % del» reventaba el --help entero
                         # con «%d format: a number is required, not dict».
                         "cara en el 63 %% del ancho del lienzo, como en el flyer de Puyadores")
    ap.add_argument("--coronilla", type=float, default=0.06,
                    help="A qué altura del panel cae la CORONILLA, en fracción. 0.06 es el de "
                         "siempre. Subirla baja la figura entera: con un headshot cortado al "
                         "pecho es lo que reparte el aire en vez de dejarlo todo debajo del "
                         "canto recto")
    ap.add_argument("--foto", default="", help="PNG del ponente recortado (fondo transparente)")
    ap.add_argument("--recorte-silueta", action="store_true",
                    help="Recorta la foto CON la silueta del rayo, terminando en su curva. "
                         "Avisa si el corte se lleva parte del rostro.")
    ap.add_argument("--sin-foto", action="store_true",
                    help="El evento va sin retrato del ponente: deja el panel limpio en vez "
                         "del rótulo «FOTO DEL PONENTE AQUÍ». Sin este flag, un flyer sin "
                         "--foto sale con el andamio a la vista, a propósito")
    ap.add_argument("--punto", action="append", metavar="ICONO:TEXTO",
                    help="Con --sin-foto, un punto de «lo que aprenderás» en el panel azul. "
                         "Repetible, hasta 4. Ej: --punto \"web:Publica una página|con URL "
                         "real\". El icono es un nombre de `ls iconos/` (web, chat, ia, "
                         "automatizar, idea, gratis…)")
    ap.add_argument("--aliados", default="", help="Logos separados por coma. SVG o PNG")
    ap.add_argument("--salida", default="_salida/flyer.svg")
    ap.add_argument("--png", action="store_true", help="Saca también el PNG")
    ap.add_argument("--plantilla", action="store_true", help="Genera el flyer en blanco, con textos de muestra")
    a = ap.parse_args()
    if a.png:                       # sin rsvg no hay PNG/PDF: mejor saberlo ya
        exige("rsvg-convert")

    if a.plantilla:
        a.antetitulo = a.antetitulo or "EL ARRANQUE VA EN AZUL:"
        a.titulo = a.titulo or "El título del evento va aquí y puede ocupar hasta tres líneas"
        a.bajada = a.bajada or "Una bajada corta que explique de qué va"
        a.fecha = a.fecha or "MES|00 DE 2026"
        a.hora = a.hora or "0:00 P. M."
        a.modalidad = a.modalidad or "online"
        a.expositor = a.expositor or "NOMBRE APELLIDO"
        a.puesto = a.puesto or "Cargo, Empresa"
        a.aliados = a.aliados or "co-marca/enlata-wordmark.svg"
        a.salida = "plantillas/flyer-evento--plantilla.svg"

    a.aliados = [s.strip() for s in a.aliados.split(",") if s.strip()]
    dest = Path(a.salida)
    if not dest.is_absolute():
        dest = RAIZ / dest
    def rotulo(p):
        """La salida puede caer fuera del design system: entonces se muestra entera."""
        try:
            return p.relative_to(RAIZ)
        except ValueError:
            return p

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(construir(a), encoding="utf-8")
    print(f"✓ {rotulo(dest)}  ({dest.stat().st_size//1024} KB)")
    if a.png:
        png = dest.with_suffix(".png")
        subprocess.run(["rsvg-convert", str(dest), "-w", str(W), "-o", str(png)], check=True)
        print(f"✓ {rotulo(png)}")
        if a.foto:
            cols, y = _canto_a_la_vista(png)
            if cols:
                print(f"  ⚠  CANTO RECTO A LA VISTA: {cols} columnas cortadas a la misma altura "
                      f"(y={y}), con azul liso debajo.\n"
                      f"     Lo veo en el PNG, no en el modelo: el generador coloca la figura por "
                      f"su silueta y no sabe que ESTA foto se corta en recto ahí (una fila de "
                      f"butacas, una mesa, el borde de un recorte). Usa otra foto o baja "
                      f"--cabeza.")
    auditoria.desde_generador([dest], f"flyer de evento 16:9 de IAvanza: «{a.titulo}»")


if __name__ == "__main__":
    main()
