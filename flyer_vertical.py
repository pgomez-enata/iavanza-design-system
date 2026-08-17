#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
flyer_vertical.py — el flyer de evento de IAvanza en vertical: historia, retrato y cuadrado.

Es la misma pieza que arma flyer.py (16:9) en formato alto, y su composición NO es una
invención: está medida sobre las tarjetas del IA Lab en Finanzas, que son las piezas reales de
IAvanza y las que Piero dio por buenas (`04 Marca/linkedin_ia_lab_finanzas/artes/`).

    columna de texto a la izquierda, sobre blanco
        logo · título en UN párrafo de dos colores (el arranque en azul, el resto en ink)
        regla azul · bajada · filas de datos (icono + dos líneas), apiladas
        wordmark de Enlata al pie
    silueta del rayo a la derecha, sangrando por arriba y por la derecha
        con su segundo tono y la trama de puntos detrás
    foto del ponente ENCIMA de la silueta, sin recortar
    banner del expositor solapando la foto
    barra azul/ink al pie

La versión anterior giraba la curva del sistema un cuarto de vuelta y metía el panel azul
abajo, con las píldoras en dos columnas. A Piero no le gustaba, y con razón: esa forma no
existe en la marca y el bloque azul de abajo no se parece a ninguna pieza real.

    python3 flyer_vertical.py --formato retrato \\
      --antetitulo "GOBERNANZA CORPORATIVA" --titulo "y nivelación en inteligencia artificial" \\
      --bajada "Marcos de gobernanza y fundamentos de IA para finanzas" \\
      --fecha "AGOSTO|10 DE 2026" --hora "6:00 P. M. A|8:00 P. M." --modalidad online \\
      --expositor "PIERO GÓMEZ" --puesto "Facilitador en IA aplicada" \\
      --foto ~/piero-recortado.png --png

Formatos: historia (1080×1920) · retrato (1080×1350) · cuadrado (1080×1080).
Los saltos de línea se fuerzan con « | ». Sin él, el texto se reparte solo.
"""

import argparse, subprocess, sys
from pathlib import Path

import auditoria
from entorno import exige
from piezas import (Pildora, Banner, envolver, inline, repartir, equilibrar, zona_segura,
                    silueta_rayo, silueta_borde, PRIM, ROLE, XBOLD, BOLD)
from flyer import _imagen

RAIZ = Path(__file__).resolve().parent

FORMATOS = {"historia": (1080, 1920), "retrato": (1080, 1350), "cuadrado": (1080, 1080)}

# ── anatomía, medida sobre la tarjeta aprobada (1279×1600) ────────────────────────────────
# Todo en fracciones del lienzo, para que las mismas proporciones valgan en los tres formatos.
# Entre paréntesis, el valor en px de la tarjeta del que sale cada uno.
ANAT = dict(
    margen      = 0.0667,   # del ancho. El diseñador dejó 0.051; se mantiene la regla del
                            # sistema (6,7 %), que es la que cumplen todas las demás piezas.
    logo        = 0.361,    # ancho del lockup ÷ W  (462 px). Más grande que el 22 % de los
                            # lienzos genéricos: en vertical el logo aguanta más peso.
    logo_y      = 0.1081,   # (173)
    tit_cap     = 0.0200,   # caja alta MÁXIMA del título (32). Encoge si el texto es largo.
    tit_inter   = 1.5625,   # × caja alta (50/32)
    aire_logo   = 0.0544,   # del pie del logo al alto de la primera línea (87)
    aire_regla  = 0.0310,   # del pie del título a la regla (50)
    regla_ancho = 0.2635,   # (337)
    regla_alto  = 0.00625,  # (10)
    aire_bajada = 0.0344,   # de la regla a la bajada (55)
    baj_cap     = 0.0150,   # caja alta de la bajada (24)
    baj_inter   = 1.53,
    aire_filas  = 0.0940,   # de la bajada a la primera fila de datos (150)
    fila_icono  = 0.0537,   # alto del icono de la fila (86)
    fila_paso   = 0.0869,   # de una fila a la siguiente (139)
    enlata      = 0.0506,   # alto del wordmark de Enlata (81)
    enlata_y    = 0.8719,   # (1395)
    barra       = 0.0244,   # alto de la barra del pie (39)
    corte       = 0.498,    # dónde parte la barra azul→ink (637). El mismo del 16:9.
)

# Dónde va la silueta en cada formato: alto · derecha · arriba, en fracciones del lienzo.
# `retrato` son los números de la tarjeta, ajustados por mínimos cuadrados contra la imagen
# real (error medio 3 px). Los otros dos se derivan de ahí:
#   · cuadrado — el lienzo es más corto, así que la forma se agranda un poco para que la masa
#     azul siga llegando al 52 % del ancho.
#   · historia — la forma se agranda hasta 1.13 del alto y sangra 85 % por la derecha, para
#     que la muesca siga cayendo al 18 % del alto (como en la tarjeta) y el canto del asta
#     pase por x=586 a la altura de la última fila de datos. A 9:16 el asta se come 917 px de
#     ancho de arriba abajo —su pendiente es fija—, así que la columna de texto se estrecha
#     hacia el pie y el generador mide el ancho útil renglón a renglón.
SIL = {
    "retrato":  dict(alto=0.895, derecha=1.187, arriba=-0.006),
    "cuadrado": dict(alto=1.010, derecha=1.196, arriba=-0.058),
    "historia": dict(alto=1.133, derecha=1.850, arriba=-0.050),
}
# Plano de la foto por formato, en fracciones del LIENZO (antes eran del panel, que ya no
# existe). Sale de medir la tarjeta: la coronilla en y=170 y la cabeza de 730 a 1074, o sea
# alto 0.21 del lienzo y EJE en el 70 % del ancho —no en el 59 %, como puse al principio de
# ojo—. Ahí está la diferencia entre que el titular conviva con la cara o se la coma.
# CENTRO no se toca: son los números de la tarjeta y desde que `encuadrar()` mide bien el eje
# (3-ago-2026) valen literalmente —la cara sale en el 70,5 % del ancho—. Lo que había que
# quitar eran los `--foto-centro` de los generar.sh, que compensaban a mano el eje malo.
CABEZA    = {"retrato": 0.21, "cuadrado": 0.24, "historia": 0.15}
# ⚠️ RECALIBRADO el 13-ago-2026 (Piero: «recalibra el encuadre a 0.80 y que el recorte sea el
# defecto»). Con el recorte activo la figura tiene que caber DENTRO de la silueta, y con el
# 0,705 de antes el corte se comía la cara. Los valores son el MÍNIMO medido que la deja
# intacta, comprobado con la caja de cara de Vision sobre el render:
#     retrato   0,80  (a 0,78 asoma 6 px)
#     cuadrado  0,86  (a 0,82 asoma 5 px)
#     historia  se queda en 0,700 — ver RECORTE, abajo.
# ⚠️ OJO: el diseñador pone la cara en 0,652-0,719 según sus artes (medido con Vision), o sea MÁS a la
# izquierda que esto. Que a él no se le coma la cara con ese encuadre y a nosotros sí apunta a
# que la silueta no está donde la suya, no a que el encuadre estuviera mal. No pude medir su
# silueta de forma fiable, así que queda abierto.
# ⚠️ 13-ago-2026: estos valores estuvieron un rato en 0,80 y 0,86 para que el recorte no se
# comiera la cara. Era una constante SOBREAJUSTADA A UNA FOTO: con la de Piero (3,34 alturas de
# cabeza, brazo extendido) hacía falta empujar; con la del caso 1 (1,55, un busto) el recorte ni
# toca la figura y el 0,80 sólo servía para sacarle el hombro por el canto derecho —medido: con
# 0,705 le quedaban 58 px de aire, con 0,80 tocaba el borde en 139 px de alto—. Así que el
# encuadre vuelve al de la tarjeta y el empuje se calcula por foto: ver `centro_seguro`.
CENTRO    = {"retrato": 0.705, "cuadrado": 0.705, "historia": 0.700}

# En qué formatos el recorte va POR DEFECTO. Historia se queda fuera con su motivo medido:
# necesitaría centro 0,94 para no comerse la cara, y a ese valor la figura se sale por el canto
# derecho y la pieza queda desequilibrada (visto el 13-ago-2026). El 16:9 tampoco entra: entre
# comerse la cara (0,45 → asoma 65 px) y montarse con el texto (0,55) no hay hueco.
# Se fuerza con --recorte-silueta y se quita con --sin-recorte.
RECORTE   = {"retrato": True, "cuadrado": True, "historia": False}

# FUNDIDO INFERIOR, para fotos que no dan el plano (un busto, una foto de perfil de LinkedIn).
# Una foto de busto no llega al pie del lienzo y deja su canto recto flotando a media altura.
# Las tres salidas que NO valen, medidas el 13-ago-2026 con la foto del caso 1 (1,65 alturas de
# cabeza) y descartadas:
#   · ampliarla hasta que sangre por abajo → la cabeza sale al 43-54 % del alto del lienzo y la
#     figura mide 1143 px de ancho en un lienzo de 1080: la cara se come la pieza y el texto le
#     caería encima, que es lo único que no se puede hacer;
#   · bajarla hasta que la barra del pie le tape el canto → la coronilla se va al 58-74 % del
#     alto: la cabeza acaba en el tercio de abajo, sobre el banner;
#   · meterla en un círculo → lo rechazó Piero el 13-ago-2026: no se encierran caras en una
#     forma que no es de la marca. Ver DECISIONES.md nº 12.
# Lo que queda es disolver el canto: la figura se funde en la masa azul con el mismo mecanismo
# de degradado que ya usa la trama de puntos (`silueta_rayo(fundido=…)`). El valor es la LARGURA
# del fundido en alturas de cabeza, contada hacia arriba desde el canto de la foto.
FUNDIDO   = 0.60
# Cuando la figura SÍ se esconde detrás del banner pero le sobresale un hombro por la derecha,
# sólo hay que disolver ese trozo: un fundido corto basta y deja el traje entero a la vista.
FUNDIDO_RESTO = 0.30
CORONILLA = {"retrato": 0.106, "cuadrado": 0.120, "historia": 0.300}

# Cuántos puntos de «lo que aprenderás» aguanta un vertical. MEDIDO el 8-ago-2026 en los tres
# formatos, con 3 filas de datos: con 2 puntos los tres salen sin un solo aviso; con 3, el
# título se aplasta a 10-12 px de caja alta (ilegible en un teléfono) y el bloque de texto
# sigue sin caber por 123-135 px. El 16:9 aguanta 4 porque allí los puntos van en el panel de
# al lado y no le quitan alto a la columna. Ver DESIGN.md, «El flyer de evento sin foto».
PUNTOS_MAX = 2

BANNER = 0.556          # ancho del banner ÷ W. En la tarjeta es 0.289, pero a ese tamaño el
                        # rótulo «EXPOSITOR» sale a 4,5 pt en un teléfono. Ver DESIGN.md §4.2.
ALIADOS_H = 0.0506      # el wordmark de Enlata, al pie de la columna, como en la tarjeta

# Los px que la interfaz de la plataforma tapa. Sale de `tokens.zona_segura`, que es su ÚNICA
# declaración: aquí había un 300 abajo mientras la auditoría exigía 400, y el flyer de historia
# acabó con contenido en y=1521 cuando el límite del auditor es 1520. La silueta y la barra SÍ
# pueden sangrar bajo la interfaz —son color—, pero ningún CONTENIDO puede caer ahí.
SEGURO = {f: zona_segura(*wh) for f, wh in FORMATOS.items()}


def _palabras_mixtas(azul, ink):
    """La frase entera como lista de (palabra, es_azul, salto_forzado_antes).

    El « | » corta la línea, igual que en el resto del sistema (`piezas.repartir`). Puesto al
    final del arranque azul —«CONVERSACIÓN ABIERTA:|»— deja el antetítulo en su propio renglón.
    El salto queda pendiente entre las dos partes, así que un « | » al final del azul también
    corta antes de la primera palabra del ink.
    """
    # En mayúsculas, como en la tarjeta y como en el 16:9: el titular de un flyer va en caja
    # alta. El cuerpo y la bajada, nunca (ver DESIGN.md, «Lo que no se dice»).
    fuera, salto = [], False
    for txt, es_azul in ((azul, True), (ink, False)):
        for i, bloque in enumerate((txt or "").upper().split("|")):
            if i:
                salto = True
            for w in bloque.split():
                fuera.append((w, es_azul, salto))
                salto = False
    return fuera


def _repartir_mixto(palabras, fnt, tam, ancho):
    lineas, actual = [], []
    for w, es_azul, salto in palabras:
        if actual and (salto or fnt.ancho(" ".join(p for p, _ in actual) + " " + w, tam) > ancho):
            lineas.append(actual); actual = []
        actual.append((w, es_azul))
    if actual:
        lineas.append(actual)
    return lineas


def parrafo_mixto(azul, ink, fnt, tam, ancho):
    """Reparte «azul + ink» como UN solo párrafo y devuelve [[(txt, es_azul)], ...] por línea.

    Es como escribe el diseñador el titular: la frase arranca en azul y sigue en ink sin
    cambiar de cuerpo ni de renglón. Con dos bloques separados —lo que hacía este script—
    el antetítulo parecía otra cosa y no parte de la misma oración.

    El corte NO se deja al azar del ancho. Se prueba primero **partir donde cambia el color**, que
    es como lo escribe el diseñador en la tarjeta: «GOBERNANZA CORPORATIVA» en su renglón y
    «y nivelación en inteligencia artificial» debajo. Se acepta si no cuesta un renglón más.

    Después, con ese corte ya fijo, se EQUILIBRA el resto a la manera de `piezas.equilibrar`
    —estrechando la caja poco a poco y quedándose con el reparto más parejo que no añada
    renglones—, pero midiendo lo parejo como la diferencia entre la línea más larga y la más
    corta, no «que la última lleve más palabras»: ese criterio es para texto centrado y aquí deja
    la primera línea corta y parte la frase azul en dos.

    Los dos pasos hacen falta. Sin el primero, «CONVERSACIÓN ABIERTA: SE VALE / TODO» en historia;
    sin el segundo, «GOBERNANZA CORPORATIVA / Y NIVELACIÓN EN INTELIGENCIA / ARTIFICIAL».
    """
    palabras = _palabras_mixtas(azul, ink)
    if not palabras:
        return []
    base = _repartir_mixto(palabras, fnt, tam, ancho)
    if len(base) < 2 or any(s for _, _, s in palabras):
        return base                      # una línea, o el corte lo eligió quien escribió

    # Paso 1: el corte donde cambia el color, si no cuesta un renglón más.
    cambio = [(w, a, s or (i > 0 and a != palabras[i - 1][1]))
              for i, (w, a, s) in enumerate(palabras)]
    pru = _repartir_mixto(cambio, fnt, tam, ancho)
    if len(pru) == len(base):
        palabras, base = cambio, pru

    # Paso 2: equilibrar lo que quede libre, sin tocar los cortes ya fijos.
    def nota(lineas):
        anchos = [fnt.ancho(" ".join(w for w, _ in l), tam) for l in lineas]
        return (max(anchos) - min(anchos), -anchos[0])

    mejor, mejor_nota = base, nota(base)
    for i in range(1, 21):               # 0.98 → 0.60 del ancho, de 2 en 2 %
        pru = _repartir_mixto(palabras, fnt, tam, ancho * (1 - 0.02 * i))
        if len(pru) != len(base):        # estrechar más ya añade renglón: hasta aquí
            break
        if nota(pru) < mejor_nota:
            mejor, mejor_nota = pru, nota(pru)
    return mejor


def pintar_mixto(lineas, fnt, tam, x, y, inter, azul, ink):
    """Pinta el párrafo de dos colores. Cada palabra se coloca por su propio avance."""
    fuera, yy = [], y
    for linea in lineas:
        xx = x
        for i, (w, es_azul) in enumerate(linea):
            fuera.append(fnt.paths(w, tam, xx, yy, azul if es_azul else ink))
            xx += fnt.ancho(w + (" " if i < len(linea) - 1 else ""), tam)
        yy += inter
    return "\n".join(fuera), yy - inter


def filas_datos(a):
    """Los datos del evento, uno por fila: icono + dos líneas. Sin píldora de fondo, como en
    las piezas del diseñador. En vertical se apilan; sólo el 16:9 los pone en línea."""
    filas = []
    if a.fecha:     filas.append(("fecha", a.fecha.split("|")))
    if a.hora:      filas.append(("hora", a.hora.split("|")))
    if a.modalidad:
        icono = "modalidad" if a.modalidad.lower().startswith("onl") else "presencial"
        etiqueta = a.modalidad.upper() if "|" in a.modalidad else f"MODALIDAD|{a.modalidad.upper()}"
        filas.append((icono, etiqueta.split("|")))
    if a.lugar:     filas.append(("lugar", a.lugar.upper().split("|")))
    fuera = [Pildora(ic, [l.strip() for l in ln]) for ic, ln in filas]

    # ── modelo SIN FOTO: los puntos de «lo que aprenderás», detrás de los datos.
    # En vertical no hay panel —la silueta va a la derecha y el texto en columna—, así que el
    # hueco que deja la foto que falta cae DEBAJO de las filas de datos, no al lado. Por eso
    # los puntos entran aquí como filas más: heredan el encaje contra el borde del azul, el
    # encogido común y el aviso de desborde que ya tienen los datos. Van en BOLD y no en XBOLD
    # para que el dato del evento siga pesando más que el beneficio.
    # Ver DESIGN.md, «El flyer de evento sin foto del ponente».
    if getattr(a, "sin_foto", False):
        dados = getattr(a, "punto", None) or []
        if len(dados) > PUNTOS_MAX:
            print(f"  · {len(dados)} puntos para un vertical: entran {PUNTOS_MAX}. Fuera queda "
                  f"«{'», «'.join(s.partition(':')[2].replace('|', ' ') for s in dados[PUNTOS_MAX:])}».")
            dados = dados[:PUNTOS_MAX]
        for spec in dados:
            icono, _, txt = spec.partition(":")
            icono, txt = icono.strip(), txt.strip()
            if not txt:
                print(f"  ⚠  el punto «{spec}» no trae texto; formato: icono:Texto del punto")
                continue
            if not (RAIZ / "iconos" / f"{icono}.svg").exists():
                print(f"  ⚠  no existe el icono «{icono}»: mira `ls iconos/` y usa el nombre base.")
                continue
            fuera.append(Pildora(icono, [l.strip() for l in txt.split("|")], peso=700))
    return fuera


def construir(a, W, H, formato):
    AZUL, INK, BLANCO = ROLE["primario"], PRIM["ink"], PRIM["blanco"]
    sil, seg = SIL[formato], SEGURO[formato]
    M = ANAT["margen"] * W
    # El CONTENIDO vive en la banda que no tapa la interfaz. En retrato y cuadrado esa banda
    # es el lienzo entero; en historia son 1351 px, casualmente el alto de retrato, así que
    # las mismas fracciones dan la misma composición dentro de la banda. Las medidas de
    # cuerpo también salen de Hc: si salieran del lienzo, en historia el texto vendría
    # dimensionado para 1920 px dentro de un hueco de 1351 y no cabría.
    y0, Hc = seg[0], H - seg[0] - seg[1]

    # ---- silueta del rayo ----
    # La foto va entre la silueta y el resto, así que se arma en tres capas: la foto no se
    # puede colocar hasta saber hasta dónde llega el texto, y el texto no se puede pintar
    # debajo de la foto. Se ensamblan al final.
    defs, silueta, tram_sil = silueta_rayo(W, H, **sil, pref="sil")
    borde = silueta_borde(W, H, **sil)
    fondo = [f'<rect width="{W}" height="{H}" fill="{BLANCO}"/>',
             f'<defs>{defs}</defs>', silueta]
    if getattr(a, "recorte_silueta", False):
        recortar = True
    elif getattr(a, "sin_recorte", False):
        recortar = False
    else:
        recortar = RECORTE.get(formato, False)
    recortar = bool(recortar and getattr(a, "foto", None)
                    and not getattr(a, "sin_foto", False))
    if not recortar:
        fondo.append(tram_sil)               # como siempre: la trama, debajo de la foto
    p = []                                   # todo lo que va ENCIMA de la foto

    # ---- barra del pie ----
    barra_h = ANAT["barra"] * Hc
    p.append(f'<rect x="0" y="{H-barra_h:.0f}" width="{ANAT["corte"]*W:.0f}" '
             f'height="{barra_h:.0f}" fill="{AZUL}"/>')
    p.append(f'<rect x="{ANAT["corte"]*W:.0f}" y="{H-barra_h:.0f}" '
             f'width="{W-ANAT["corte"]*W:.0f}" height="{barra_h:.0f}" fill="{INK}"/>')

    # ---- logo ----
    logo_w = ANAT["logo"] * W
    logo_h = logo_w * 315.04 / 1711.84                      # el aspecto real de su viewBox
    logo_y = y0 + ANAT["logo_y"] * Hc
    p.append(inline(RAIZ / "logo" / "iavanza-lockup.svg", "lk-", M, logo_y, logo_w))
    # Hasta dónde llega la tinta de la columna, franja por franja: (x_derecha, y_alto, y_bajo).
    # La foto se coloca respetando estas franjas, no un único canto: el titular puede convivir
    # con la cabeza —arriba y a la derecha— y son los hombros los que no deben tocarlo.
    ocupado = [(M + logo_w, logo_y, logo_y + logo_h)]

    # ---- el bloque de texto ----
    # El ancho útil de cada renglón lo manda la silueta: el texto llega hasta donde empieza
    # el azul, menos un aire. Se calcula por línea, no una vez, porque el canto es diagonal.
    aire_sil = 0.030 * W
    def ancho_en(y):
        return max(0.30 * W, min(borde(y), W - M) - M - aire_sil)

    tope_filas = y0 + ANAT["enlata_y"] * Hc - ANAT["aire_filas"] * Hc * 0.6
    y_tit0 = logo_y + logo_h + ANAT["aire_logo"] * Hc

    for k in range(9):                                      # baja la caja alta hasta que quepa
        cap = ANAT["tit_cap"] * Hc * (1 - 0.07 * k)
        tam = XBOLD.tam_para_caja_alta(cap)
        inter = cap * ANAT["tit_inter"]
        lineas = parrafo_mixto(a.antetitulo, a.titulo, XBOLD, tam, ancho_en(y_tit0 + 2 * inter))
        y_fin_tit = y_tit0 + max(0, len(lineas) - 1) * inter
        y_regla = y_fin_tit + ANAT["aire_regla"] * Hc
        capb = max(ANAT["baj_cap"] * Hc, 22)
        tamb = BOLD.tam_para_caja_alta(capb)
        l_baj = equilibrar(a.bajada, BOLD, tamb, ancho_en(y_regla + 3 * capb)) if a.bajada else []
        y_baj = y_regla + ANAT["aire_bajada"] * Hc + capb
        y_filas = ((y_baj + (len(l_baj) - 1) * capb * ANAT["baj_inter"]) if l_baj else y_regla) \
            + ANAT["aire_filas"] * Hc
        filas = filas_datos(a)
        alto_filas = max(0, len(filas) - 1) * ANAT["fila_paso"] * Hc + ANAT["fila_icono"] * Hc
        if y_filas + alto_filas <= tope_filas:
            break
    if k:
        print(f"  · el título es largo: bajé la caja alta a {cap:.0f} ({100-7*k:.0f}%) para que cuadre")
    if y_filas + alto_filas > tope_filas:
        print(f"  ⚠  el bloque de texto no cabe: sobran {y_filas + alto_filas - tope_filas:.0f} px "
              f"con el título ya en {cap:.0f}.\n"
              f"     Junta dos datos en una fila de dos líneas o acorta la bajada.")

    g, _ = pintar_mixto(lineas, XBOLD, tam, M, y_tit0, inter, AZUL, INK)
    p.append(g)
    for i, linea in enumerate(lineas):
        base = y_tit0 + i * inter
        ocupado.append((M + XBOLD.ancho(" ".join(w for w, _ in linea), tam), base - cap, base))
    regla_h = ANAT["regla_alto"] * Hc
    p.append(f'<rect x="{M:.0f}" y="{y_regla:.0f}" width="{ANAT["regla_ancho"]*W:.0f}" '
             f'height="{regla_h:.1f}" fill="{AZUL}" rx="{regla_h/2:.1f}"/>')
    ocupado.append((M + ANAT["regla_ancho"] * W, y_regla, y_regla + regla_h))
    yb = y_baj
    for l in l_baj:
        p.append(BOLD.paths(l, tamb, M, yb, INK))
        ocupado.append((M + BOLD.ancho(l, tamb), yb - capb, yb))
        yb += capb * ANAT["baj_inter"]

    # ---- filas de datos ----
    # `usado` es hasta dónde llega la tinta de la columna: sirve para colocar la foto sin que
    # se monte encima. Cuenta el logo, cada renglón del titular y de la bajada, y la regla.
    usado = max(M + logo_w, M + ANAT["regla_ancho"] * W)
    for linea in lineas:
        usado = max(usado, M + XBOLD.ancho(" ".join(w for w, _ in linea), tam))
    for l in l_baj:
        usado = max(usado, M + BOLD.ancho(l, tamb))
    # Las filas encogen todas por igual si alguna llega al azul, como las píldoras del 16:9.
    # El piso es el 74 % del icono nominal: por debajo el dato deja de leerse en un teléfono.
    #
    # ⚠️ El límite se mide en el punto MÁS ESTRECHO de la banda que ocupa la fila, no al pie.
    # Hasta el 8-ago-2026 esto era `borde(fy + ico)`, y en la zona donde el asta baja el borde
    # del azul se corre a la derecha con la altura —en retrato, de x=469 en y=880 a x=592 en
    # y=1100—, así que medir al pie devolvía el punto más PERMISIVO: la primera línea de la
    # fila se montaba sobre el azul y el aviso no saltaba. Medido: 249 px de tinta pegada al
    # azul en la fila 903 de retrato, con el generador callado.
    def limite(fy, alto):
        ys = list(range(int(fy), int(fy + alto) + 1, 8)) + [int(fy + alto)]
        return min(borde(y) for y in ys)

    ico = ANAT["fila_icono"] * Hc
    peor = 1.0
    for i, o in enumerate(filas):
        fy = y_filas + i * ANAT["fila_paso"] * Hc
        cabe = limite(fy, ico) - 12 - M
        peor = min(peor, cabe / max(1.0, o.medir(ico)[0]))
    if peor < 1.0:
        ico *= max(0.74, peor)
        print(f"  · las filas de datos no cabían: bajé el icono a {ico:.0f} "
              f"({ico / (ANAT['fila_icono'] * Hc) * 100:.0f}%)")
    for i, o in enumerate(filas):
        fy = y_filas + i * ANAT["fila_paso"] * Hc
        g, ancho = o.svg(M, fy, ico)
        p.append(g)
        usado = max(usado, M + ancho)
        ocupado.append((M + ancho, fy, fy + ico))
        if M + ancho > limite(fy, ico) - 12:
            print(f"  ⚠  la fila «{' '.join(o.lineas)}» llega al azul de la silueta aun encogida: "
                  f"acórtala o parte el texto en dos líneas.")

    # ---- wordmark de Enlata al pie de la columna ----
    x = M
    alto_enlata = ANAT["enlata"] * Hc
    # Nunca por encima de la última fila de datos: en historia el tope de abajo lo manda la
    # interfaz y el wordmark se subía justo encima de «MODALIDAD ONLINE».
    ya = max(y0 + ANAT["enlata_y"] * Hc, y_filas + alto_filas + 0.03 * Hc)
    ya = min(ya, H - barra_h - 0.02 * Hc - alto_enlata - seg[1])
    for ruta in (a.aliados or []):
        ruta = Path(ruta)
        if not ruta.is_absolute():
            ruta = RAIZ / ruta
        if not ruta.exists():
            print(f"  ⚠  no encuentro el logo de aliado: {ruta}"); continue
        alto = alto_enlata
        if ruta.suffix.lower() == ".svg":
            import re as _re
            vb = _re.search(r'viewBox="([\d.\s-]+)"', ruta.read_text(encoding="utf-8")).group(1).split()
            w = alto * float(vb[2]) / float(vb[3])
            p.append(inline(ruta, f"al{x:.0f}-", x, ya, w, alto))
        else:
            from PIL import Image
            iw, ih = Image.open(ruta).size
            w = alto * iw / ih
            p.append(f'<image href="{_imagen(ruta)}" x="{x:.0f}" y="{ya:.0f}" '
                     f'width="{w:.0f}" height="{alto:.0f}"/>')
        ocupado.append((x + w, ya, ya + alto))
        x += w + 0.05 * W
        usado = max(usado, x)

    # ---- banner del expositor, solapando la foto ----
    # El banner es lo único que puede tapar el canto de una foto de busto, pero NO tapa desde
    # su techo: arriba sólo está la pestaña de «EXPOSITOR», que es estrecha, y la placa ancha
    # arranca más abajo. Se guardan los dos números porque sirven para cosas distintas:
    #   banner_y    — techo de la caja: por encima de esto tiene que quedar la BARBILLA;
    #   banner_tapa — desde dónde la placa cubre TODO el ancho del banner, contando la esquina
    #                 redondeada de la derecha (y=251,88 de 635,81 en el vector del diseñador).
    # Medido el 13-ago-2026: usando el techo, la foto asomaba 250 px de ancho por debajo de él
    # en los tres formatos, justo al lado de la pestaña. El aviso decía que estaba tapada.
    banner_y = banner_tapa = banner_x1 = banner_x2 = None
    if a.expositor:
        b = Banner(a.expositor, a.puesto or "", a.rol, a.variante_banner)
        bw = BANNER * W
        bh = bw * b.H / b.W
        bx = W - bw - 0.055 * W
        by = min(y0 + 0.75 * Hc, H - barra_h - 0.04 * Hc - bh - seg[1])
        p.append(f'<svg x="{bx:.0f}" y="{by:.1f}" width="{bw:.0f}" height="{bh:.1f}" '
                 f'viewBox="0 0 {b.W} {b.H}" overflow="visible">{b.cuerpo()}</svg>')
        banner_y = by
        banner_tapa = by + 251.88 / b.H * bh
        banner_x1, banner_x2 = bx, bx + bw

    # ---- foto del ponente: encima de la silueta, debajo de todo lo demás y sin recortar ----
    # Se coloca AL FINAL porque hasta aquí no se sabe hasta dónde llega la tinta de la columna.
    foto = []
    if a.foto:
        from encuadre import encuadrar
        cabeza = a.cabeza if a.cabeza else CABEZA[formato]
        centro = a.foto_centro if a.foto_centro else CENTRO[formato]
        coronilla = a.coronilla if a.coronilla else CORONILLA[formato]

        # ---- la cabeza no sube al titular ----
        # Regla de Piero, 13-ago-2026: «la cabeza no debe llegar a la frase». El número no es de
        # ojo: sale de las dos piezas que eligió entre las 21 de casos-de-foto. En la que le
        # gustó —plano corto en cuadrado— la coronilla cae 6 px POR DEBAJO de la línea de base
        # del último renglón del titular; en la que mandó corregir —brazos cruzados en retrato—
        # estaba 233 px POR ENCIMA, con la cabeza a la altura de todo el bloque de texto.
        # Así que el suelo de la coronilla es esa línea de base. Con --coronilla manda el número
        # que den: es un ajuste a mano y no se pisa.
        # El suelo NO es la línea de base pelada, y esto se pagó dos veces:
        #   · AIRE_TIT son 8 px, el aire que tenía la pieza que eligió Piero (6 px). Hasta el
        #     16-ago-2026 estaba puesto en la CONDICIÓN pero no en el RESULTADO, así que la
        #     coronilla caía clavada en y=583 en las tres piezas de historia que lo medí.
        #   · Y encima de la coronilla dura hay la PLUMA del recorte, que se ve multiplicada por
        #     la escala: la foto del panel va ampliada 2,94× y sus 2 px de pluma son 6 px sobre
        #     el titular. Por eso el suelo depende de la escala y no es un número fijo.
        AIRE_TIT = 8
        _m0 = encuadrar(a.foto, (0, 0, W, H), cabeza=cabeza, centro=centro,
                        coronilla=coronilla)[4]
        pluma = _m0["coronilla"] - _m0["coronilla_suave"]      # px de la FOTO, no del lienzo

        def piso_de(e):
            """La y más alta donde puede caer la coronilla dura con esa escala."""
            return y_fin_tit + AIRE_TIT + pluma * e

        if not a.coronilla and coronilla * H < piso_de(_m0["escala"]):
            piso0 = piso_de(_m0["escala"])
            print(f"  · la cabeza llegaba al titular: bajo la coronilla del "
                  f"{100*coronilla:.1f} % al {100*piso0/H:.1f} % del alto (y={piso0:.0f}), "
                  f"que es donde acaba el último renglón más {AIRE_TIT} px de aire y "
                  f"{pluma*_m0['escala']:.0f} px de pluma del recorte")
            coronilla = piso0 / H
            _m0 = encuadrar(a.foto, (0, 0, W, H), cabeza=cabeza, centro=centro,
                            coronilla=coronilla)[4]   # cambia `cabezas_visibles`, y de ahí es_busto

        # ---- una foto de busto se BAJA, y si con eso queda pequeña, además CRECE ----
        # Bajarla es la salida del sistema, no un invento: está medida el 10-ago-2026 (635
        # combinaciones de cabeza × centro × coronilla) y publicada en las cuatro piezas de
        # Puyadores. Lo que faltaba era que el generador la calculara solo: hasta hoy había que
        # darle el número a mano, foto por foto. Con la del caso 1 salen 0,403 · 0,307 · 0,371.
        # El 16-ago-2026 Piero le añadió el segundo movimiento: «un poco más grande la imagen y
        # mejor ajustada». Un busto bajado a su tamaño de siempre queda pequeño en un lienzo de
        # historia —la cabeza medía el 15 % del alto y la figura 446 px de 1080— y con el canto
        # justo al filo de la pastilla. Ahora la figura CRECE mientras el banner siga pudiendo
        # esconderle el canto ENTERO, que es el límite de verdad. Cuatro topes la paran, los
        # cuatro duros:
        #   · la coronilla no sube al titular (regla del 13-ago);
        #   · la barbilla no cruza el techo del banner, que se dibuja ENCIMA de la foto;
        #   · el canto cabe entero entre los dos cantos de la pastilla;
        #   · la figura no se monta con ninguna franja de texto.
        # Si ninguna talla mayor esconde el canto entero, se queda la de siempre y se avisa del
        # sobrante — que es exactamente lo que llevan las piezas ya publicadas.
        AIRE = 24                                 # aire mínimo entre la tinta del texto y la figura
        es_busto = _m0["alto"] / _m0["alto_cabeza"] < _m0["cabezas_visibles"] - 0.15
        # `tapado` = el canto no se va a leer, sea porque lo bajamos o porque ya caía debajo de
        # la placa. Distinguir las dos cosas importa: si el canto YA estaba tapado no hay nada
        # pendiente, y tratarlo como pendiente aplicaba el fundido que Piero descartó. Salía con
        # la foto de plano medio de Piero en cuadrado e historia (13-ago-2026).
        tapado = bajada = False
        if es_busto and banner_y is not None and not a.coronilla:
            from encuadre import canto_izquierdo as _canto_izq
            TAPA = 8                              # px que el canto entra por debajo de la placa
            AIRE_CARA = 0.03 * H
            c0 = _m0.get("cara")
            largo = _m0["perfil_y1"] - _m0["coronilla"]       # de la coronilla al canto recto
            def _baja(cab_p):
                """A qué altura hay que dejar la coronilla con esa cabeza, o None si no cabe.

                Devuelve (escala, y de la coronilla, y de la barbilla). None quiere decir que
                a esa talla la figura se sale por arriba —el titular— o por abajo —el rostro
                debajo del banner—, que son los dos topes que no dependen de dónde esté a lo
                ancho.
                """
                e = cab_p * H / _m0["alto_cabeza"]
                cor_y = banner_tapa + TAPA - largo * e
                if cor_y < piso_de(e):                        # se metería en el titular
                    return None
                # ⚠️ Bajar la figura mete la cara hacia el banner, y el banner se dibuja ENCIMA
                # de la foto: si la barbilla cruza su techo, el rótulo tapa el rostro. Regla
                # permanente de Piero, y aquí el orden de dibujado la rompería en silencio.
                barb = (cor_y + (c0["y"] + c0["alto"] - _m0["coronilla"]) * e) if c0 else None
                if barb is not None and barb > banner_y - AIRE_CARA:
                    return None
                return e, cor_y, barb

            # ── 1 · ¿hay una talla MAYOR que además esconda el canto entero? ────────────────
            # Crecer sólo vale si el resultado es mejor en todo: el canto entero detrás de la
            # pastilla, el rostro entero dentro de la silueta si la pieza recorta, y ninguna
            # franja de texto tocada. Si algo de eso falla, esa talla no se prueba siquiera.
            crecida = None
            for k in range(20, 0, -1):            # 200 % → 105 % de la cabeza, de 5 en 5
                cab_p = cabeza * (1 + 0.05 * k)
                plan = _baja(cab_p)
                if not plan:
                    continue
                e, cor_y, barb = plan
                # el canto entero entre los dos cantos de la pastilla. Se permite correr la
                # figura a la IZQUIERDA lo justo para conseguirlo, nunca a la derecha.
                fx_p = min(W * centro - _m0["eje_cabeza"] * e,
                           banner_x2 - 2 - _m0["canto_der"] * e)
                if fx_p + _m0["canto_izq"] * e < banner_x1 + 2:
                    continue
                fy_p = cor_y - _m0["coronilla"] * e
                izq_p = _canto_izq(_m0, fx_p, fy_p, e)
                if any(min(izq_p(y) for y in range(int(ya_), int(yb_) + 1, 6)) < x_der + AIRE
                       for x_der, ya_, yb_ in ocupado):
                    continue
                # ⚠️ correr la figura a la izquierda la saca de la silueta, y en los verticales
                # la silueta RECORTA: el rostro no se taparía, desaparecería. Es el mismo
                # peligro que vigila el bloque del recorte más abajo, sólo que aquí hay que
                # verlo antes, porque aquel corre la figura a la derecha y desharía esto.
                if recortar and c0:
                    cs = silueta_borde(W, H, **sil)
                    cx0 = fx_p + c0["x"] * e
                    cy0, cy1 = fy_p + c0["y"] * e, fy_p + (c0["y"] + c0["alto"]) * e
                    if any(cx0 < cs(y) for y in range(int(cy0), int(cy1) + 1, 4)):
                        continue
                crecida = (cab_p, e, cor_y, fx_p, barb)
                break

            # ── 2 · y si no la hay, la de siempre: bajar sin tocar el tamaño ni el eje ──────
            plan0 = _baja(cabeza)
            if crecida:
                cab_p, e, cor_y, fx_p, barb = crecida
                cen_p = (fx_p + _m0["eje_cabeza"] * e) / W
                print(f"  · es un busto de {largo/_m0['alto_cabeza']:.1f} cabezas: crezco la "
                      f"cabeza del {100*cabeza:.1f} % al {100*cab_p:.1f} % del alto y llevo el "
                      f"eje de la cara del {100*centro:.1f} % al {100*cen_p:.1f} % del ancho — "
                      f"es lo más grande que el banner todavía le puede tapar el canto entero")
                print(f"  · bajo la coronilla del {100*coronilla:.1f} % al {100*cor_y/H:.1f} % "
                      f"del alto (y={cor_y:.0f}) para que su canto recto acabe detrás del banner"
                      + (f" ({banner_y - barb:.0f} px de aire bajo la barbilla)"
                         if barb is not None else ""))
                cabeza, coronilla, centro = cab_p, cor_y / H, cen_p
                tapado = bajada = True
            elif plan0 is None:
                print(f"  ⚠️  no bajo la figura: para esconder el canto detrás del banner el "
                      f"rostro acabaría debajo del rótulo, o la coronilla se metería en el "
                      f"titular.")
            elif plan0[1] <= coronilla * H:
                tapado = True                     # el canto ya cae debajo de la placa
            else:
                print(f"  · la foto da {largo/_m0['alto_cabeza']:.1f} cabezas y aquí se verían "
                      f"{_m0['cabezas_visibles']:.1f}: bajo la coronilla del {100*coronilla:.1f} % "
                      f"al {100*plan0[1]/H:.1f} % del alto para que su canto recto acabe detrás "
                      f"del banner ({banner_y - plan0[2]:.0f} px de aire bajo la barbilla)")
                coronilla = plan0[1] / H
                tapado = bajada = True

        if recortar and not a.foto_centro:
            # Empujar la figura a la derecha SÓLO lo justo para que el recorte no se lleve el
            # rostro, igual que el texto corre la foto lo justo para no montarse. Un valor fijo
            # castiga a las fotos que no lo necesitan. Tope 0,88: pasado ahí la cara queda
            # pegada al canto y ya no hay nada que corregir solo.
            canto_sil = silueta_borde(W, H, **sil)
            paso, tope = 0.02, 0.88
            probar = centro
            while probar <= tope:
                _fx, _fy, _fw, _fh, _fm = encuadrar(a.foto, (0, 0, W, H), cabeza=cabeza,
                                                    centro=probar, coronilla=coronilla)
                c = _fm.get("cara")
                if not c:
                    break
                _e = _fm["escala"]
                cx0 = _fx + c["x"] * _e
                cy0, cy1 = _fy + c["y"] * _e, _fy + (c["y"] + c["alto"]) * _e
                if not any(cx0 < canto_sil(y) for y in range(int(cy0), int(cy1) + 1, 4)):
                    break
                probar += paso
            if probar > centro:
                if probar > tope:
                    print(f"  ⚠️⚠️  ni empujando la figura al {100*tope:.0f} % del ancho cabe el "
                          f"rostro dentro de la silueta: el recorte se lo llevaría. Usa "
                          f"--sin-recorte con esta foto, o una de plano más compacto.")
                    probar = centro
                else:
                    print(f"  · recorte: moví el eje de la cara del {100*centro:.1f} % al "
                          f"{100*probar:.1f} % del ancho, lo justo para que el corte no toque "
                          f"el rostro")
            centro = probar
        fx, fy, fw, fh, fm = encuadrar(a.foto, (0, 0, W, H), cabeza=cabeza, centro=centro,
                                       coronilla=coronilla)
        esc = fm["escala"]
        fig_izq = fx + fm["tinta_izq"] * esc
        print(f"  · foto: cabeza {fm['alto_cabeza'] * esc:.0f} px "
              f"({cabeza*100:.0f}% del alto), se ve hasta {fm['cabezas_visibles']:.1f} cabezas")
        # ⚠️ Si la FOTO no llega a las cabezas que la composición enseña, su borde inferior se
        # ve DENTRO de la pieza como un canto recto, con la forma azul vacía debajo. Pasó con
        # el caso 1 (`1-busto.png`), que es un busto: tiene 1,65 cabezas de alto y la composición pide
        # 4,3. El dato ya se calculaba y no se comparaba con nada.
        tiene = fm["alto"] / fm["alto_cabeza"]
        # El canto suelto se cura BAJANDO la figura. El fundido es el recurso de repuesto para
        # cuando eso no se puede: sin banner no hay nada detrás de lo que esconderlo, y con la
        # coronilla puesta a mano manda el número que dieron.
        pendiente = es_busto and not tapado
        fundir = (getattr(a, "fundido", None) if getattr(a, "fundido", None) is not None
                  else (FUNDIDO if pendiente else 0.0))
        if getattr(a, "sin_fundido", False):
            fundir = 0.0
        if pendiente:
            print(f"  ⚠️  la foto sólo tiene {tiene:.1f} cabezas de alto y aquí se ven "
                  f"{fm['cabezas_visibles']:.1f}: su borde inferior queda A LA VISTA, cortado "
                  f"en recto, con la forma vacía debajo."
                  + (f"\n     No se puede esconder detrás del banner, así que le pongo el "
                     f"fundido inferior ({fundir:.2f} cabezas) para disolverlo en el azul. Lo "
                     f"bueno de verdad es una foto de medio cuerpo."
                     if fundir else
                     "\n     Va SIN fundido porque me lo pediste: el canto se va a ver."))
        # Si la figura se monta con la columna, se corre a la derecha lo justo, igual que
        # encogen las píldoras o el nombre del banner: encajar solo y decir qué se hizo. El
        # tope es el EJE DE LA CABEZA: pasado el 82 % del ancho la cara queda pegada al borde
        # y ya no hay nada que corregir automáticamente. En la tarjeta el eje está en el 70 %.
        # Cuánto hay que correr la figura para que ninguna franja de texto la toque.
        from encuadre import canto_izquierdo
        izq = canto_izquierdo(fm, fx, fy, esc)
        hueco, culpable = 0.0, None
        for x_der, ya_, yb_ in ocupado:
            canto = min(izq(y) for y in range(int(ya_), int(yb_) + 1, 6))
            if x_der + AIRE - canto > hueco:
                hueco, culpable = x_der + AIRE - canto, (ya_, yb_)
        if hueco > 0:
            eje = centro * W + hueco
            if eje <= 0.82 * W:
                fx += hueco
                print(f"  · moví la foto {hueco:.0f} px a la derecha: se montaba con el texto")
            else:
                # ENCOGER. Regla de Piero, 13-ago-2026: «la foto no debe estar por detrás de
                # los textos». Correrla no siempre alcanza —con la foto de brazo extendido
                # faltaban 258 px en retrato y 186 en historia— y hasta hoy la pieza se
                # entregaba con la figura por debajo del texto. Una figura más pequeña es un
                # compromiso; una figura debajo del texto es un defecto.
                base = cabeza
                arreglado = False
                for paso in range(1, 13):          # 95 % → 40 % de la cabeza
                    cab2 = base * (1 - 0.05 * paso)
                    _fx, _fy, _fw, _fh, _fm = encuadrar(a.foto, (0, 0, W, H), cabeza=cab2,
                                                        centro=centro, coronilla=coronilla)
                    _e = _fm["escala"]
                    _izq = canto_izquierdo(_fm, _fx, _fy, _e)
                    _h = 0.0
                    for x_der, ya_, yb_ in ocupado:
                        canto = min(_izq(y) for y in range(int(ya_), int(yb_) + 1, 6))
                        _h = max(_h, x_der + AIRE - canto)
                    if _h <= 0 or centro * W + _h <= 0.82 * W:
                        fx, fy, fw, fh, fm, esc = _fx, _fy, _fw, _fh, _fm, _e
                        if _h > 0:
                            fx += _h
                        cabeza = cab2
                        arreglado = True
                        print(f"  · encogí la cabeza al {100-5*paso:.0f} % ({cab2:.3f} del "
                              f"alto) y la moví {_h:.0f} px: correrla no bastaba para que la "
                              f"foto no quedara por detrás del texto")
                        break
                if not arreglado:
                    print(f"  ⚠  la figura se monta con el texto entre y={culpable[0]:.0f} y "
                          f"y={culpable[1]:.0f} y no despeja ni encogiendo la cabeza al 40 %.\n"
                          f"     Esta foto no sirve para este formato: usa una de postura más "
                          f"compacta (un brazo extendido ensancha mucho la silueta).")
        # ---- el banner tapa el canto, pero sólo por donde LLEGA ----
        # Si la figura es más ancha que el banner, el trozo de hombro que asoma por su derecha
        # se queda con el canto recto a la vista. Medido el 13-ago-2026 con el plano aprobado de
        # Puyadores (cabeza 0,25): 49 px en retrato y 62 en cuadrado, con el corte bien visible
        # al lado de la pastilla. Ese sobrante se disuelve; lo que queda detrás del banner da
        # igual cómo se funda, porque no se ve.
        # ⚠️ NO se funde solo. Piero rechazó el fundido para esta misma foto el 10-ago-2026:
        # «sale PEOR, el desvanecido se ve como una banda gris fantasma cruzando el traje», y
        # eligió el canto limpio sabiendo que la figura no llega al pie. Las cuatro piezas
        # publicadas de Puyadores llevan este mismo sobrante. Así que se AVISA y se deja elegir.
        if bajada and banner_x2 is not None:
            # el canto, no la tinta global: lo que se ve cortado en recto es la última franja
            # de la figura. Con la tinta global esto cantaba 10 px de sobrante en piezas que
            # tenían el canto entero escondido (medido el 16-ago-2026 en historia y retrato).
            der = fx + fm["canto_der"] * esc
            if der > banner_x2 + 2:
                print(f"  · la figura sobresale {der - banner_x2:.0f} px por la derecha del "
                      f"banner y ahí su canto recto se ve. Es lo mismo que llevan las piezas "
                      f"publicadas de Puyadores, así que lo dejo. Con --fundido "
                      f"{FUNDIDO_RESTO} se disuelve, a cambio de una banda de degradado que "
                      f"cruza el traje.")

        # ---- fundido inferior ----
        # El canto recto de una foto de busto no se tapa ni se encierra: se DISUELVE. Mismo
        # degradado que la trama de puntos, en coordenadas del lienzo para que el largo del
        # fundido sea el medido y no dependa de la caja de la imagen.
        mascara = ""
        if fundir > 0:
            largo = fundir * fm["alto_cabeza"] * esc
            y_fin = fy + fh                      # el canto de la foto
            y_ini = max(fy, y_fin - largo)
            mascara = ' mask="url(#fot-fundido)"'
            foto.append(
                f'<defs><linearGradient id="fot-baja" gradientUnits="userSpaceOnUse" '
                f'x1="0" y1="{y_ini:.0f}" x2="0" y2="{y_fin:.0f}">'
                f'<stop offset="0" stop-color="#fff" stop-opacity="1"/>'
                f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<mask id="fot-fundido" maskUnits="userSpaceOnUse" x="0" y="0" '
                f'width="{W}" height="{H}">'
                f'<rect x="0" y="0" width="{W}" height="{y_ini:.0f}" fill="#fff"/>'
                f'<rect x="0" y="{y_ini:.0f}" width="{W}" height="{y_fin-y_ini:.0f}" '
                f'fill="url(#fot-baja)"/></mask></defs>')
            print(f"  · fundido inferior: {y_fin-y_ini:.0f} px, de y={y_ini:.0f} a "
                  f"y={y_fin:.0f}, para que el canto de la foto no se lea como un corte")
        img = (f'<image href="{_imagen(a.foto)}" x="{fx:.0f}" y="{fy:.0f}" '
               f'width="{fw:.0f}" height="{fh:.0f}"{mascara}/>')
        if recortar and fm.get("cara"):
            # ⚠️ EL RECORTE PUEDE COMERSE LA CARA. Regla permanente de Piero: nada tapa un
            # rostro. Aquí no se «tapa», se RECORTA, que es peor: desaparece. Medido el
            # 13-ago-2026 con la foto de Piero y el encuadre por defecto, el recorte se llevaba
            # el 14 % del rostro en retrato, el 33 % en cuadrado y el 74,8 % en historia.
            # Se comprueba la caja de cara de Vision contra el canto de la silueta, franja por
            # franja: si el rostro asoma por la izquierda del canto, ese trozo se pierde.
            c = fm["cara"]
            cx0 = fx + c["x"] * esc
            cy0, cy1 = fy + c["y"] * esc, fy + (c["y"] + c["alto"]) * esc
            canto_sil = silueta_borde(W, H, **sil)
            fuera = [y for y in range(int(cy0), int(cy1) + 1, 4) if cx0 < canto_sil(y)]
            if fuera:
                perdido = max(canto_sil(y) - cx0 for y in fuera)
                print(f"  ⚠️⚠️  EL RECORTE SE COME LA CARA: el rostro asoma {perdido:.0f} px "
                      f"por la izquierda del canto de la silueta, entre y={fuera[0]} y "
                      f"y={fuera[-1]}.\n"
                      f"      Con --recorte-silueta ese trozo DESAPARECE. Sube --foto-centro "
                      f"para meter la figura dentro de la forma, o no uses el recorte con "
                      f"esta foto.")
        if recortar:
            # El canto de la figura sigue la CURVA del rayo. La regla vieja decía «sin
            # recortar» porque un canto RECTO le cortaba el brazo en seco; el de la forma es
            # curvo, y es lo que hacen las 9 piezas de el diseñador que se midieron el 13-ago-2026.
            foto.append(f'<g clip-path="url(#sil-recorte)">{img}</g>')
            foto.append(tram_sil)            # los puntos caen SOBRE la chaqueta
        else:
            foto.append(img)

    cab = ('<!-- GENERADO por flyer_vertical.py — flyer de evento IAvanza en vertical.\n'
           '     Composición medida en las tarjetas del IA Lab en Finanzas.\n'
           '     Texto en Archivo convertido a trazo. Autocontenido: la foto va empotrada. -->\n')
    return envolver("\n".join(fondo + foto + p), W, H,
                    f"IAvanza — {a.titulo or 'flyer de evento'}", cab)


def main():
    ap = argparse.ArgumentParser(description="Flyer de evento IAvanza en vertical",
                                 epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--formato", default="historia", choices=list(FORMATOS))
    ap.add_argument("--antetitulo", default="", help="El arranque del titular, EN AZUL y en la "
                                                    "misma frase que --titulo. Las líneas se "
                                                    "reparten solas y parejas; con | fuerzas el corte")
    ap.add_argument("--titulo", default="", help="Cómo sigue el titular, en ink. Admite | igual")
    ap.add_argument("--bajada", default="")
    ap.add_argument("--fecha", default="", help="Ej: «AGOSTO|18 DE 2026»")
    ap.add_argument("--hora", default="", help="Ej: «9:00 P. M.»")
    ap.add_argument("--modalidad", default="", help="online | presencial | tu propio texto con |")
    ap.add_argument("--lugar", default="", help="Sede. Ej: «SANTO DOMINGO»")
    ap.add_argument("--expositor", default="")
    ap.add_argument("--puesto", default="")
    ap.add_argument("--rol", default="EXPOSITOR")
    ap.add_argument("--variante-banner", default="claro", choices=["claro", "azul"], dest="variante_banner")
    ap.add_argument("--cabeza", type=float, default=0.0,
                    help="Alto de la cabeza ÷ alto del LIENZO. 0 = el de cada formato (0.26 en retrato)")
    ap.add_argument("--foto-centro", type=float, default=0.0, dest="foto_centro",
                    help="Dónde cae el eje de la cabeza, en fracción del ancho. 0 = el de cada formato")
    ap.add_argument("--coronilla", type=float, default=0.0,
                    help="A qué altura cae la CORONILLA, en fracción del alto. 0 = el de cada "
                         "formato (0.300 en historia, 0.106 en retrato, 0.120 en cuadrado). "
                         "Bajarla mete la figura debajo del titular, donde la columna de texto "
                         "es más estrecha y por tanto cabe más grande: con un headshot es la "
                         "única forma de agrandarlo sin que se salga por la derecha")
    ap.add_argument("--foto", default="", help="PNG del ponente recortado (fondo transparente)")
    ap.add_argument("--fundido", type=float, default=None, metavar="CABEZAS",
                    help="Largo del fundido inferior de la foto, en alturas de cabeza. Con una "
                         f"foto de busto se pone solo en {FUNDIDO} para que el canto recto se "
                         "disuelva en el azul en vez de quedar flotando. Súbelo si el corte "
                         "todavía se lee.")
    ap.add_argument("--sin-fundido", action="store_true",
                    help="Deja el canto de la foto tal cual, sin disolverlo. Con una foto que "
                         "llega al pie del lienzo no hace falta fundido y esto no cambia nada.")
    ap.add_argument("--sin-recorte", action="store_true",
                    help="Quita el recorte donde va por defecto (retrato y cuadrado): la "
                         "figura vuelve a ir encima de la silueta y sin recortar.")
    ap.add_argument("--recorte-silueta", action="store_true",
                    help="Recorta la foto CON la silueta del rayo, terminando en su curva de "
                         "abajo. Es lo que hacen las piezas del diseñador (9 medidas el "
                         "13-ago-2026). Sin el flag, la figura va encima y sin recortar.")
    ap.add_argument("--sin-foto", action="store_true",
                    help="El evento va sin retrato del ponente. En vertical no hay rótulo de "
                         "andamio que apagar, pero este flag es el que enciende los --punto")
    ap.add_argument("--punto", action="append", metavar="ICONO:TEXTO",
                    help="Con --sin-foto, un punto de «lo que aprenderás» como fila extra "
                         "debajo de los datos. Repetible. Ej: --punto \"web:Publica una "
                         "web|con URL real\". El icono sale de `ls iconos/`")
    ap.add_argument("--aliados", default="", help="Logos separados por coma. SVG o PNG")
    ap.add_argument("--salida", default="")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--plantilla", action="store_true",
                    help="Genera el flyer en blanco, con textos de muestra (como flyer.py)")
    a = ap.parse_args()
    if a.png:                       # sin rsvg no hay PNG/PDF: mejor saberlo ya
        exige("rsvg-convert")

    if a.plantilla:
        # El titular de muestra enseña la regla de los dos colores: arranca en azul y sigue
        # en ink dentro de la misma oración.
        a.antetitulo = a.antetitulo or "EL ARRANQUE VA EN AZUL"
        a.titulo = a.titulo or "y la frase sigue en ink hasta donde haga falta"
        a.bajada = a.bajada or "Una bajada corta que explique de qué va"
        a.fecha = a.fecha or "MES|00 DE 2026"
        a.hora = a.hora or "0:00 P. M."
        a.modalidad = a.modalidad or "online"
        a.expositor = a.expositor or "NOMBRE APELLIDO"
        a.puesto = a.puesto or "Cargo, Empresa"
        a.aliados = a.aliados or "co-marca/enlata-wordmark.svg"
        a.salida = f"plantillas/flyer-vertical--{a.formato}.svg"

    a.aliados = [s.strip() for s in a.aliados.split(",") if s.strip()]
    W, H = FORMATOS[a.formato]
    dest = Path(a.salida or f"_salida/flyer-{a.formato}.svg")
    if not dest.is_absolute():
        dest = RAIZ / dest

    def rotulo(p):
        try:
            return p.relative_to(RAIZ)
        except ValueError:
            return p

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(construir(a, W, H, a.formato), encoding="utf-8")
    print(f"✓ {rotulo(dest)}  ({dest.stat().st_size//1024} KB, {W}×{H})")
    if a.png:
        png = dest.with_suffix(".png")
        subprocess.run(["rsvg-convert", str(dest), "-w", str(W), "-o", str(png)], check=True)
        print(f"✓ {rotulo(png)}")

    auditoria.desde_generador([dest], f"flyer de evento de IAvanza en vertical "
                                      f"({a.formato}, {W}x{H}), con foto del ponente")


if __name__ == "__main__":
    main()
