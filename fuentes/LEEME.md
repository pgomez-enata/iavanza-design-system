# Fuentes

Todo IAvanza se escribe en **Archivo**. Es la misma tipografía con la que está hecho el
logo, y es gratis (licencia OFL): se puede instalar, empaquetar y usar comercialmente sin
pagar nada.

Los subtítulos de los vídeos van en **Poppins**, también gratis.

## La licencia va con los archivos

- **[`OFL-Archivo.txt`](OFL-Archivo.txt)** — © 2020 The Archivo Project Authors
- **[`OFL-Poppins.txt`](OFL-Poppins.txt)** — © 2020 The Poppins Project Authors

Las dos son la **SIL Open Font License 1.1**, y la OFL obliga a que su texto viaje con los
archivos: sin eso, redistribuir la carpeta —o meterla en una skill— incumple la licencia. Aquí
faltaba, y se añadió el 7-ago-2026.

Salen de `github.com/google/fonts/ofl/{archivo,poppins}/OFL.txt`, no de una copia genérica de
la OFL: se eligió esa versión porque su línea de copyright es **exactamente** la que traen
dentro los TTF de esta carpeta, y se comprobó archivo por archivo (los 13 cuadran). El cuerpo
de las dos licencias es byte a byte el mismo.

Lo que la OFL sí permite y conviene saber: usarlas comercialmente, empaquetarlas y
**convertir el texto a trazo**, que es lo que hace todo este sistema. Lo que no: vender las
fuentes solas, ni publicar una versión modificada con el nombre reservado.

| Archivo | Para qué |
|---|---|
| `Archivo-VF.ttf` | La variable. La usan la página de referencia y los navegadores. |
| `Archivo-SemiExpanded-ExtraBold.ttf` | **La del logo.** wght 800 · wdth 112.5 |
| `Archivo-ExtraBold.ttf` | Titulares |
| `Archivo-Bold.ttf` | Destacados |
| `Archivo-Medium.ttf` | Texto con algo de peso |
| `Archivo-Regular.ttf` | Texto normal |
| `Poppins-*.ttf` | Subtítulos de vídeo (SemiBold es el estándar) |
| `_ArchivoSemiExpanded-ExtraBold.subset.ttf` | Recorte viejo sacado del PDF. Se conserva por trazabilidad; **no lo uses.** |

---

## ⚠️ Ahora mismo no tienes ninguna instalada en la Mac

Por eso, si abres un SVG de este sistema en Canva, Illustrator o Vista Previa, el texto se
ve en Helvetica en vez de en Archivo. Se parecen, pero no son la misma.

## Paso a paso: instalarlas

1. Abre en el Finder la carpeta `fuentes/` de este proyecto — la que contiene este mismo
   archivo. Si llegaste aquí desde el Finder, ya estás en ella.
2. Selecciona estos **tres** archivos (clic en el primero, y `⌘` + clic en los otros dos):
   - `Archivo-Regular.ttf`
   - `Archivo-ExtraBold.ttf`
   - `Archivo-SemiExpanded-ExtraBold.ttf`
3. Clic derecho sobre cualquiera de los tres → **Abrir**.
4. Se abre la app **Catálogo Tipográfico**. Abajo a la derecha hay un botón
   **«Instalar fuente»**. Dale.
5. Si te sale un aviso de validación (suele decir algo de «unusual glyph»), es normal en
   fuentes variables recortadas: dale **Continuar**.
6. Cierra y vuelve a abrir Canva / PowerPoint / Illustrator para que las vean.

Para los vídeos, repite con `Poppins-SemiBold.ttf`.

> **Nota:** el pipeline de vídeo **no** necesita que estén instaladas. FFmpeg las lee
> directamente de esta carpeta con `-fontsdir`. Instalarlas es sólo para que tú puedas
> escribir en la tipografía de la marca en Canva y compañía.

---

## Cómo se regeneran

Las cinco estáticas salen de la variable:

```bash
python3 build.py fuentes
```

Si quieres otro peso o ancho, añádelo al diccionario `quiere` dentro de `gen_fuentes()`
en `build.py`.
