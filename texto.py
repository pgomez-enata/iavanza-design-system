#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
texto.py — convierte texto a trazo (paths SVG) usando Archivo.

¿Por qué? Porque un SVG con `<text font-family="Archivo">` sólo se ve bien si Archivo
está instalada en la máquina que lo abre, y el truco de incrustar la fuente en base64
con @font-face **no lo respeta el renderizador** (probado con rsvg el 1-ago-2026: cae a
Helvetica). Convirtiendo a trazo, la pieza se ve idéntica en cualquier parte y no depende
de nada — es lo mismo que hace el diseñador al exportar del Illustrator.

Incluye kerning real leído del GPOS de la fuente, así que los pares como «RO», «AV» o
«LL» quedan como los pensó el tipógrafo.

    from texto import Texto
    t = Texto("fuentes/Archivo-ExtraBold.ttf")
    t.ancho("BILLY ROMERO", 160)          -> ancho en unidades del lienzo
    t.paths("BILLY ROMERO", 160, x, y_baseline, "#FFFFFF")   -> '<path d="…"/>'
"""

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform


def _kerning(f):
    """Pares de kerning del GPOS. Devuelve {(glifo1, glifo2): ajuste en unidades/em}."""
    pares = {}
    if "GPOS" not in f:
        return pares
    tabla = f["GPOS"].table
    if not tabla or not tabla.LookupList:
        return pares
    for lookup in tabla.LookupList.Lookup:
        if lookup.LookupType != 2:          # 2 = PairPos (kerning por pares)
            continue
        for sub in lookup.SubTable:
            cov = getattr(sub, "Coverage", None)
            if cov is None:
                continue
            if sub.Format == 1:
                for g1, conjunto in zip(cov.glyphs, sub.PairSet):
                    for reg in conjunto.PairValueRecord:
                        v = getattr(reg.Value1, "XAdvance", 0) if reg.Value1 else 0
                        if v:
                            pares[(g1, reg.SecondGlyph)] = v
            elif sub.Format == 2:
                c1 = getattr(sub.ClassDef1, "classDefs", {}) or {}
                c2 = getattr(sub.ClassDef2, "classDefs", {}) or {}
                porclase = {}
                for i, r1 in enumerate(sub.Class1Record):
                    for j, r2 in enumerate(r1.Class2Record):
                        v = getattr(r2.Value1, "XAdvance", 0) if r2.Value1 else 0
                        if v:
                            porclase[(i, j)] = v
                if not porclase:
                    continue
                seg = set(cov.glyphs)
                for g1 in seg:
                    k1 = c1.get(g1, 0)
                    for g2, k2 in c2.items():
                        v = porclase.get((k1, k2))
                        if v:
                            pares[(g1, g2)] = v
                    # los glifos de clase 0 no aparecen en classDefs
                    v0 = porclase.get((k1, 0))
                    if v0:
                        for g2 in f.getGlyphOrder():
                            if g2 not in c2:
                                pares.setdefault((g1, g2), v0)
    return pares


class Texto:
    _cache = {}

    def __new__(cls, ruta):
        ruta = str(Path(ruta).resolve())
        if ruta not in cls._cache:
            obj = super().__new__(cls)
            obj._init(ruta)
            cls._cache[ruta] = obj
        return cls._cache[ruta]

    def _init(self, ruta):
        self.ruta = ruta
        self.f = TTFont(ruta)
        self.upem = self.f["head"].unitsPerEm
        self.capH = getattr(self.f["OS/2"], "sCapHeight", 686)
        self.cmap = self.f.getBestCmap()
        self.gs = self.f.getGlyphSet()
        self.hmtx = self.f["hmtx"]
        self.kern = _kerning(self.f)

    # ---- métricas -------------------------------------------------------
    def _glifos(self, txt):
        fb = self.f.getGlyphOrder()[0]
        return [self.cmap.get(ord(c), fb) for c in txt]

    def ancho_em(self, txt, tracking=0.0):
        """Ancho en unidades/em. `tracking` en unidades/em por letra."""
        gl = self._glifos(txt)
        total = 0
        for i, g in enumerate(gl):
            total += self.hmtx[g][0] + tracking
            if i + 1 < len(gl):
                total += self.kern.get((g, gl[i + 1]), 0)
        return total

    def ancho(self, txt, tam, tracking=0.0):
        return self.ancho_em(txt, tracking) * tam / self.upem

    def tam_para_caja_alta(self, alto_deseado):
        """Tamaño de fuente para que una mayúscula mida `alto_deseado`."""
        return alto_deseado * self.upem / self.capH

    # ---- trazo ----------------------------------------------------------
    def paths(self, txt, tam, x, y, color, tracking=0.0, extra=""):
        """Un solo <path> con todo el texto convertido a trazo.
        (x, y) = origen de la primera letra sobre la LÍNEA BASE."""
        esc = tam / self.upem
        gl = self._glifos(txt)
        d = []
        pluma = 0.0
        for i, g in enumerate(gl):
            pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.2f}")
            # el eje Y del SVG va hacia abajo: hay que voltear la fuente
            tr = Transform(esc, 0, 0, -esc, x + pluma * esc, y)
            self.gs[g].draw(TransformPen(pen, tr))
            trozo = pen.getCommands()
            if trozo:
                d.append(trozo)
            pluma += self.hmtx[g][0] + tracking
            if i + 1 < len(gl):
                pluma += self.kern.get((g, gl[i + 1]), 0)
        if not d:
            return ""
        return f'<path d="{" ".join(d)}" fill="{color}"{extra}/>'


if __name__ == "__main__":
    import sys
    raiz = Path(__file__).resolve().parent
    t = Texto(raiz / "fuentes" / "Archivo-ExtraBold.ttf")
    print(f"upem={t.upem} capHeight={t.capH} pares de kerning={len(t.kern)}")
    for s in ("BILLY ROMERO", "AVANZA", "MODALIDAD ONLINE", "Puesto ñÁÉÍ"):
        print(f"  «{s}»  ancho a 100px = {t.ancho(s, 100):.1f}")
    prueba = sys.argv[1] if len(sys.argv) > 1 else "BILLY ROMERO"
    tam = t.tam_para_caja_alta(110)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {t.ancho(prueba,tam)+80:.0f} 220" '
           f'width="{t.ancho(prueba,tam)+80:.0f}" height="220">'
           f'<rect width="100%" height="100%" fill="#fff"/>'
           f'{t.paths(prueba, tam, 40, 150, "#0572DD")}</svg>')
    (raiz / "_derivados" / "_prueba-texto.svg").write_text(svg, encoding="utf-8")
    print("→ _derivados/_prueba-texto.svg")
