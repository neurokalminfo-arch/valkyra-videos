---
name: valkyra-libreta
description: Estilo "libreta" para TikTok @neurokalm.oficial e Instagram @neurokalm (desde el 29-11-2026, decisión del usuario, a partir de un vídeo de referencia). Página de libreta de espiral, dibujos a lápiz con trama, objetos con cara, anotaciones a boli azul que se escriben solas y titular en negrita arriba con subrayador dorado. Todo se dibuja con código (engine/libreta/template.html).
---

# Valkyra · estilo LIBRETA (@neurokalm.oficial + Instagram @neurokalm)

Referencia: papel crema con renglones, margen rojo y espiral a la izquierda; dibujos de línea negra que "hierven" un poco (trazo doble), trama de rayas para las sombras, objetos cotidianos con ojos y boca (cigarro, taza, plato, mano, colgante, luna, zapatillas…), anotaciones a boli azul en letra a mano (Caveat) que se escriben con un boli que se mueve, círculos azules, cruces rojas, flechas discontinuas, pósits amarillos y subrayador dorado. Arriba, el titular en Inter negrita aparece palabra a palabra con la voz. Cambio de escena = página que entra desde la derecha. Música: marimba ligera (engine/libreta/audio.py). Voz Eva Dorado. 15–25 s, ritmo rápido.

## script.json
`"style": "libreta"`. Cada escena: `say`, `head` (titular; por defecto `say`; `*palabra*` = subrayador dorado, `~palabra~` = tachado rojo), `instant: true` en la escena 0 (titular completo desde el fotograma 0), `same: true` (sin pasar página), `cam: {z0, z1, cx, cy}`, `els`.
Zona de dibujo: y 600–1380 (el titular ocupa y 340–560). Anotaciones, pósits, `big` y `cta` siempre entre y 600 y 1380 y x < 920.
`els` (`at` = palabra en la que aparece; los objetos entran con un pequeño rebote):
- Objetos con cara (`face: smile|calm|sad|worry|o|sly|flat`, `faceAt: [palabra, cara]`, `s`, `rot`, `exit: palabra` = sale volando): `cig` (`lit`, `arms: true|"wave"`, `hat`, `lying`), `mug`, `plate`, `hand` (`hold: "hold"|"lips"`, `holdAt`, `glow`), `pendant` (`lips`, `glow`), `moon`, `door`, `shoes`, `phone` (móvil con cara en la pantalla; `buzz: true` = vibra, ondas azules y botón verde de llamada; añadido el 30-11-2026), `clock` (despertador rojo con campanas y cara en la esfera; las agujas giran despacio, `fast: true` = deprisa, `ring: true` = tiembla; añadido el 01-12-2026), `car` (coche azul de frente con la cara en el parabrisas; tiembla un poco con el motor en marcha, `idle: false` = quieto, `lights: true` = faros encendidos, `smoke: true` = humo saliendo de la ventanilla; añadido el 02-12-2026), `light` (semáforo con cara en la luz encendida: `on: red|amber|green`, `onAt: [palabra, color]` = cambia de color en esa palabra; añadido el 02-12-2026), `glass` (vaso de agua con cara, el agua ondula y suben burbujas; añadido el 04-12-2026), `window` (ventana abierta con nubes que pasan y líneas de aire azules; `open: false` = cerrada, `wind: false` = sin aire; añadido el 04-12-2026), `tv` (tele antigua con antenas y cara en la pantalla, que parpadea; `pause: true` = icono de pausa, `next: true` = barra roja de «siguiente capítulo»; añadido el 05-12-2026), `mandarin` (mandarina con hoja y cara; `peel: true` = un gajo abierto y la piel en espiral; añadido el 05-12-2026), `remote` (mando a distancia con botón rojo y cara; añadido el 05-12-2026), `kettle` (hervidor de agua con cara y vapor por el pitorro; `boil: true` = tiembla, luz roja y más vapor; añadido el 06-12-2026), `brush` (cepillo de dientes azul con pasta y cara en el mango; `foam: true` = burbujas de espuma que suben, `scrub: true` = se mueve como cepillando; añadido el 07-12-2026), `laptop` (portátil abierto con cara en la pantalla, renglones de documento y cursor que parpadea; `stuck: true` = rueda de carga azul girando, `done: true` = check verde; añadido el 08-12-2026), `moka` (cafetera italiana de metal con asa negra, cara en el depósito de arriba y vapor por el pitorro; `steam: false` = sin vapor; añadido el 09-12-2026). En `cig`, `shiver: true` = tirita de frío con bufanda roja y rayitas azules (06-12-2026); en `mug`, `tea: true` = infusión con bolsita (06-12-2026).
- `table` (`x, y, w`).
- Anotaciones: `note` (texto a boli, `color: blue|red|gold`, `size`, `rot`), `ring` (círculo azul: `x, y, w, h`), `cross` (X roja: `s`), `arrow` (`from, to, bend, dash, color`), `sticky` (pósit: `text` con `\n`, `w, h, size, rot`), `big` (palabra grande a mano con subrayador: `text, size, color`), `marks` (`text: "??"`), `hearts` (`n`), `cta` (pósits finales: `items: [{text, at}]`).
- `cover`: `{"title": ["línea", "con *subrayado*"], "t": segundo}`.

## Zona segura (obligatorio, 02-12-2026)
TikTok e Instagram tapan con sus botones: arriba hasta y≈280 (pestañas), abajo desde y≈1400 (usuario, texto del post, comentarios) y a la derecha x>940 entre y≈750 y 1400 (likes, compartir). Todo el texto y lo importante va entre y 300 y 1380 y entre x 80 y 920. El motor ya coloca ahí el texto de arriba/abajo; en los `els` no pongas textos, carteles ni CTA fuera de esa zona (los dibujos de decorado sí pueden salirse). Antes de renderizar, mira los fotogramas de prueba pensando en esa zona.

## Reglas
- Escena 0 = gancho: nombra el cigarro/tabaco/fumar y se lee entero desde el fotograma 0 (`instant: true`).
- Estructura: gancho que sorprende → el momento (objetos con cara) → "Hoy prueba esto:" + un truco concreto → la mano y el gesto nuevo → "Ese gesto puede ser Valkyra" → CTA (síguenos + guardar/compartir/comentar).
- Sin precios ni "promoción", sin promesas ni claims médicos; cifras solo de datos.md.
- Cambia cada día el momento y los objetos. Si hace falta un objeto nuevo, dibújalo en template.html con `inkStroke` + `hatch` + `face` y añádelo a `DRAW` y aquí.

## Flujo
1. `python3 engine/tts.py <ep>` · 2. `node engine/render.js <ep> --preview t1,t2,…` (uno al final de cada escena) y míralos · 3. `node engine/render.js <ep>` y `--cover`.
Ejemplo: `episodes/2026-11-29-sobremesa-libreta/script.json`.
