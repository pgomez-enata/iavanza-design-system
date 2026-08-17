# Sistema de diseño IAvanza

El sistema de diseño de **IAvanza** y de la co-marca **Enlata × IAvanza**, completo: los
tokens, las tipografías, los logotipos, los generadores de cada pieza y una auditoría de
marca que corre sola en cada cosa que se produce.

No es una guía de estilo en PDF. Es un motor: escribes un guion en texto y sale el flyer,
el carrusel, el deck, el certificado o el correo, con la marca ya puesta y ya comprobada.

```bash
python3 build.py doctor      # ¿tengo lo que hace falta?
python3 build.py             # regenera el sistema entero
python3 flyer.py --plantilla # un flyer de ejemplo para ver la forma
```

## Qué trae

| | |
|---|---|
| **Fuente de verdad** | `tokens/tokens.json` — un solo fichero. Todo lo demás se genera de ahí |
| **Especificación** | [`DESIGN.md`](DESIGN.md) — la larga, con el por qué de cada decisión |
| **Por dónde empezar** | [`LEEME.md`](LEEME.md) |
| **Qué hay y dónde** | [`INVENTARIO.md`](INVENTARIO.md) |
| **Lo que está sin cerrar** | [`DECISIONES.md`](DECISIONES.md) |
| **Auditoría** | `auditoria.py` — 14 reglas duras, corre en cada pieza |

## Instalarlo como plugin de Claude Code

Dentro de Claude Code:

```
/plugin marketplace add pgomez-enata/iavanza-design-system
/plugin install iavanza@enlata
```

A partir de ahí pides «un flyer para el taller del jueves» y sale del sistema. Para
actualizarlo, `/plugin marketplace update enlata`.

Si prefieres tenerlo como carpeta y editarlo:

```bash
git clone https://github.com/pgomez-enata/iavanza-design-system.git ~/.claude/skills/iavanza
```

Se carga solo en la sesión siguiente, y lo que edites es lo que usa.

## Usarlo para TU marca

Está pensado para eso. Cambia `tokens/tokens.json` —los colores, las tipografías, los
formatos— sustituye el contenido de `logo/` por el tuyo, y corre `python3 build.py`. Los
generadores no tienen ni un color a mano: todos leen de los tokens.

Tu contacto va en `tokens/contacto.local.json` (copia el `.ejemplo` que está al lado). Ese
fichero no entra en git, así que cada persona tiene el suyo.

## Licencia

**El código y la documentación: MIT.** Cógelo y haz lo que quieras.

**La marca: no.** Los logotipos de Enlata y de IAvanza que están en `logo/`, `co-marca/` y
`overlays/` son marcas de la Fundación Enlata. Están aquí para que el sistema funcione y se
pueda auditar, no para que se usen en material de terceros ni para producir piezas que
parezcan de la Fundación. Lee [`LICENSE`](LICENSE), que lo dice con precisión.

Las tipografías (Archivo y Poppins) son SIL Open Font License 1.1, con su licencia al lado
en `fuentes/`.

## Lo que este repo NO trae

- **El contacto real.** Está con valores de ejemplo.
- **Los nombres de las personas** de cada comunidad. Son voluntarios y nadie les preguntó.
- **Las secciones de Fotografía y Co-marca son propuestas**, no norma cerrada: las escribió
  Claude a partir de lo que ya se hacía y el diseñador de la marca aún no las ha revisado.

---

1155 ficheros · generado con `python3 empaquetar.py` desde el taller.
