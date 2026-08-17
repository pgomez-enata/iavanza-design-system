# Cómo enviar estos correos

Siete correos de la convocatoria GEW 2026, con el sistema de diseño de IAvanza.
No hace falta saber programar para usarlos.

| | Para qué | Archivo |
|---|---|---|
| **A** | Acuse de recibo (el correo principal — se envía apenas completan el formulario) | `correo-A-acuse` |
| **B** | Actividad aprobada | `correo-B-aprobada` |
| **C** | Falta información (condicionada) | `correo-C-falta-info` |
| **D** | Lista de espera | `correo-D-lista-espera` |
| **E** | No incluida en esta edición | `correo-E-no-incluida` |
| **F** | Recordatorio de materiales (T-21 días) | `correo-F-materiales` |
| **G** | Cierre post-evento | `correo-G-cierre` |

Más `H-whatsapp.txt`, que es para pegar en WhatsApp y no es un correo.

---

## 1. Míralos antes de nada

Abre **`_previsualizacion.html`** con doble clic. Salen los siete seguidos, rellenos con
datos de ejemplo, para que veas cómo le llegan a la persona.

## 2. Plantilla y vista previa: no las confundas

En la carpeta principal están las **plantillas**: llevan los huecos `{NOMBRE}`,
`{FECHA}`, etc. sin rellenar. **Son las que se envían.**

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
5. Busca en el texto pegado las palabras entre llaves dobles —`{{NOMBRE}}`,
   `{{FECHA}}`— y sustitúyelas por los datos reales. **Si queda alguna, se ve.**
   Eso es a propósito: es preferible que salte a la vista antes de darle a enviar.
   Los enlaces `{{LINK_TDR}}`, `{{LINK_CARPETA}}` y `{{LINK_CIERRE}}` también hay que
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
