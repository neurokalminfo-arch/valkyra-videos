---
name: valkyra-ilustrado
description: Estilo "ilustrado" para el TikTok @calma.valkyra (desde el 29-11-2026, decisión del usuario, a partir de un vídeo de referencia). Ilustración plana y cálida, personajes redondos, salón de rayas o ciudad de noche, brillo dorado del colgante y subtítulos en serif cursiva palabra a palabra. Todo se dibuja con código (engine/ilustrado/template.html).
---

# Valkyra · estilo ILUSTRADO (TikTok @calma.valkyra)

Referencia: ilustración plana (sin contorno), colores apagados y cálidos (morado, terracota, salvia, azul noche), franjas negras arriba y abajo (de cine), cámara que se acerca despacio, y subtítulos en **Instrument Serif cursiva** a la altura y≈1330 (nunca más abajo: lo tapa el texto de la app): la palabra dicha en blanco, las que vienen atenuadas y `*palabra*` en dorado. El colgante es una barra dorada que brilla. Música de piano suave sintetizada (engine/ilustrado/audio.py) bajo la voz de Eva Dorado.

## script.json
`"style": "ilustrado"`. Cada escena: `say`, `caption` (opcional, con `*dorado*`), `bg`, `cam`, `els`.
- `bg.type`: `room` (salón: `dusk` atardecer en la ventana, `sofa`, `sofaX`, `plant`, `winX`), `city` (balcón con ciudad: `dusk`, `moonX`), `kitchen` (cocina de azulejos crema: `night` = ventana con ciudad y luna, `winX`; armarios altos salvia `cabinets: false`/`cabC`; lámpara colgante `lampX`/`lamp: false`; `wall`), `office` (oficina por la tarde: pared verde azulada, ventanal con sol bajo y nubes, reloj de pared `hour`/`min`/`clockX`/`clock: false`, estantería con libros, haz de luz; `winX`), `terrace` (terraza al atardecer de invierno: cielo turquesa a melocotón con sol bajo, nubes y pájaros `birds: false`, tejados bajos con chimeneas y antenas, barandilla de hierro oscura `rail` color, suelo de barro, geranio en maceta `gerX`/`geranium: false`, `sunX`), `terrace` (terraza al atardecer de invierno: cielo turquesa a melocotón con sol bajo `sunX`, nubes y pájaros `birds: false`, tejados bajos con chimeneas y antenas, barandilla de hierro oscura `rail` = color, suelo de barro, geranio en maceta `gerX`/`geranium: false`), `street` (calle de noche, 04-12-2026: cielo añil con luna `moonX`, edificios al fondo con ventanas encendidas, fachada lila a la izquierda `facade`/`facadeW` con portal iluminado `portalX`, farola con haz de luz `lampX`/`lamp: false`, acera y tres contenedores verde/amarillo/azul `binsX`/`bins: false`), `end` (negro, para el cierre con el colgante).
- `cam`: `z0`→`z1` (zoom), `cx`/`cy` (o `cx0`/`cx1`, `cy0`/`cy1`) = punto del dibujo que queda en el centro. Escenas seguidas con el mismo `bg` se ven como un plano continuo; si cambia el `bg` hay fundido a negro.
- `els` (coordenadas del lienzo 1080x1920; la persona se ancla por la base del cuerpo):
  - `person` · `who: "ella"|"el"`, `x, y, s`, `top` (color del jersey), `face: smile|calm|sad|worry|o|flat`, `pose: rest|hold|lips` (hold = colgante en la mano; lips = colgante a los labios), `collar`, `glow` (0–1) o `glowAt` (palabra), `faceAt: [palabra, cara]`, `poseAt: [palabra, pose]`, `look: -1|1`.
  - `desk` (mesa de trabajo en primer plano con portátil y papeles; tapa a la persona sentada de cintura para abajo: `x, y` = borde de la mesa, `w`, `lx` = posición del portátil; ponla DESPUÉS de la persona en `els`), `stove` (encimera de cocina en primer plano con olla roja humeante y cuchara de madera, como `desk`: `x, y`, `w`, `px` = posición de la olla, `pot` color, `bx` cuenco de verduras o `bowl: false`, `color` del mueble; ponla DESPUÉS de la persona), `clothesline` (cuerda de tender con ropa y pinzas que se mece: `x0, x1, y, sag`, `items: [{c: color, k: shirt|towel|sock|dress}]`; ponla ANTES de la persona), `bag` (bolsa de basura negra que cuelga y se mece: `x, y` = nudo, `s`; ponla DESPUÉS de la persona con el nudo en su mano derecha ≈ `x+135, y-20`), `keys` (llavero dorado y plateado que aparece con un pequeño rebote y brillo: `x, y` = anilla, `s`, `at`, `glow: false`), `cat` (gato negro sentado con ojos amarillos y cola que se mueve: `x, y` = base, `s`, `color`; queda bien encima de un contenedor, p. ej. `x: 775, y: 1232`), `basket` (cesto de mimbre con ropa doblada en el suelo: `x, y, s`), `blanket` (manta en el regazo), `mug` (taza humeante), `thought` (bocadillo de pensamiento con un cigarro, `at`), `breath` (ondas de aire al exhalar, `at`), `heart`, `pendant` (colgante grande con brillo, para el cierre), `text` (serif cursiva grande: `text, x, y, size, a, color: "gold"`), `pill` (botón: `text`, `fill: "line"` = solo borde).
  - `at` = palabra de la voz en la que aparece.
- `cover`: `{"title": ["línea", "con *dorado*"], "t": segundo}` (el título se pinta encima del fotograma `t`; los `text` de escena se ocultan en la portada).

## Zona segura (obligatorio, 02-12-2026)
TikTok e Instagram tapan con sus botones: arriba hasta y≈280 (pestañas), abajo desde y≈1400 (usuario, texto del post, comentarios) y a la derecha x>940 entre y≈750 y 1400 (likes, compartir). Todo el texto y lo importante va entre y 300 y 1380 y entre x 80 y 920. El motor ya coloca ahí el texto de arriba/abajo; en los `els` no pongas textos, carteles ni CTA fuera de esa zona (los dibujos de decorado sí pueden salirse). Antes de renderizar, mira los fotogramas de prueba pensando en esa zona.

## Reglas
- Se entiende a la primera que hablamos de dejar de fumar (voz y subtítulo de la escena 1).
- Historia corta en 6–8 escenas, 20–30 s: un momento reconocible → las ganas (bocadillo con cigarro) → el gesto (colgante a los labios, respirar despacio) → cierre cálido → final negro con el colgante, "Valkyra" en dorado y la CTA (síguenos + guárdalo/compártelo/comenta).
- Sin precios, sin "promoción", sin promesas ni claims médicos.
- Cambia cada día el momento, los fondos, el color del jersey y los objetos. Si hace falta un fondo u objeto nuevo, dibújalo en template.html (plano, sin contorno, con degradados suaves) y añádelo aquí.

## Flujo
1. `python3 engine/tts.py <ep>` (ELEVENLABS_API_KEY solo como variable de entorno).
2. `node engine/render.js <ep> --preview t1,t2,…` (uno al final de cada escena) y míralos.
3. `node engine/render.js <ep>` → final.mp4 · `node engine/render.js <ep> --cover` → cover.jpg.
Ejemplo: `episodes/2026-11-29-domingo-tarde-ilustrado/script.json`.
