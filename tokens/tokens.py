"""GENERADO por build.py desde tokens.json — NO EDITAR A MANO."""

AZUL = "#0262E5"
AZUL_VECTOR = "#0572DD"
INK = "#353535"
GRIS_VELO = "#F3F4F4"
GRIS_CLARO = "#E8EFEF"
CIAN = "#71DFE2"
SLATE = "#3F566D"
BLANCO = "#FFFFFF"
NEGRO = "#000000"
GRIS_LEGACY = "#DBDBDB"

PRIMARIO = "#0262E5"
SOBRE_PRIMARIO = "#FFFFFF"
TEXTO = "#353535"
TEXTO_SUAVE = "#3F566D"
SUPERFICIE = "#FFFFFF"
SUPERFICIE_CLARA = "#E8EFEF"
VELO = "#F3F4F4"
ACENTO = "#71DFE2"
BORDE = "#E8EFEF"

COMUNIDADES = {
    "design": "#CF5BE8",
    "social": "#FF5B5C",
    "automate": "#F2CA06",
    "desarrolla": "#652FC1",
    "datos": "#02B57E",
    "maker": "#FB9800",
    "finance": "#20A03F",
    "jci": "#183170",
    "safety": "#00BBDA",
    "legal": "#02665C",
    "human": "#EF0582",
    "teachers": "#CA5B0E",
    "puyadores": "#0262E5"
}
DIVISIONES  = {
    "human": "#FF5B5C",
    "data": "#02B57E",
    "content": "#CF5BE8",
    "legal": "#02665C",
    "business": "#FB9800",
    "finance": "#20A03F",
    "develop": "#652FC1",
    "safety": "#00BBDA",
    "automate": "#F2CA06",
    "testers": "#EF0707",
    "trainers": "#183170"
}
VIDEO       = {
    "lienzo_vertical": [
        1080,
        1920
    ],
    "zona_segura_arriba_px": 269,
    "zona_segura_abajo_px": 400,
    "subtitulo_color": "#FFFFFF",
    "subtitulo_contorno": "#000000",
    "marca_agua": "overlays/watermark-1080x1920.png",
    "endcard": "overlays/endcard-1080x1920.png",
    "endcard_fondo": "primario",
    "endcard_cta": "ÚNETE A LA COMUNIDAD"
}

def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
