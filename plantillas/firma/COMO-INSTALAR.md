# Cómo poner esta firma en tu correo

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

En la carpeta `subir/` está **`enlata-firma.png`** (3 KB,
300×104 px, al doble de tamaño para que se vea nítido en pantallas retina).

Súbelo al sitio para que quede accesible en esta dirección exacta:

```
https://www.enlata.do/assets/img/firma/enlata-firma.png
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
| Nombre | Tu Nombre |
| Cargo | Tu cargo |
| Organización | Tu organización |
| Correo | nombre@ejemplo.org · hola@ejemplo.org |
| WhatsApp | 809-000-0000 |
| Web | ejemplo.org |
| Comunidad | — |
| LinkedIn | linkedin.com/in/tu-perfil |
