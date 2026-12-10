---
name: valkyra-mudo
description: Estilo "cine mudo" para el TikTok @valkyra.oficial (desde el 29-11-2026, decisión del usuario, a partir de un vídeo de referencia). Película antigua en blanco y negro: telón de rayas, foco de luz, grano y parpadeo, mimos de cara blanca, un cigarro con bigote, intertítulo arriba que se escribe con la voz y un solo color, el dorado del colgante. Voz de hombre (Carlos). Todo se dibuja con código (engine/mudo/template.html).
---

# Valkyra · estilo CINE MUDO (TikTok @valkyra.oficial)

Referencia: escenario con telón gris de rayas y un foco que cae desde arriba, suelo oscuro, viñeta fuerte, grano, parpadeo, rayas y polvo de película, marco negro redondeado. Arriba, un intertítulo (caja negra con doble marco y esquinas art déco) en serif: lo dicho en blanco, lo que viene atenuado, `*palabra*` en dorado. Personajes: mimos con túnica negra, cara blanca y labios rojos (`who: "el"` con bombín y `moustache`, o `"ella"` con melena), y el cigarro gruñón con bigote. El único color fuerte es el dorado del colgante (y la brasa del cigarro). Piano de salón y ruido de proyector (engine/mudo/audio.py). Voz Carlos (`"account": "oficial"`). 18–25 s.

## script.json
`"style": "mudo"`, `"account": "oficial"`. Cada escena: `say`, `caption` (opcional), `instant: true` en la escena 0 (intertítulo completo desde el fotograma 0), `same: true` (sin corte), `bg: {spotX, warm (0–1, luz más cálida), dark (0–1)}`, `cam: {z0, z1, cx, cy}`, `els`.
Zona de juego: el intertítulo ocupa y 300–540; los carteles (`card`) se bajan solos si lo pisan. Personajes y objetos con los pies en el suelo (y≈1560; pueden quedar tapados por abajo, son decorado); carteles y CTA entre y 600 y 1380.
`els` (`at` = palabra en la que aparece; `faceAt`/`poseAt: [palabra, valor]`; `exit: palabra` = sale por la derecha; `moveTo: [x, y]` + `moveAt`):
- `mime` · `x, y, s, who: el|ella, moustache, face: neutral|smile|o|sad|calm|serious, pose: rest|wave|up|point|hold|lips, collar, glow / glowAt`.
- `cig` · `face: grumpy|angry|sad|scared|sly|happy`, `moustache: false` para quitarlo.
- `box` (caja negra que se abre en `openAt` y sube el colgante con brillo), `pendant` (colgante grande), `cup`, `glass`, `clock` (`ringAt`, `ringFor`), `busstop` (poste de parada de autobús con señal redonda "BUS" y panel de horarios; pies en y=1560, mide ~720 px de alto a s=1; desde el 01-12-2026), `door` (puerta de despacho con letrero blanco, por defecto "REUNIÓN", cambiable con `label`; pies en y=1560, 380×760 px a s=1; desde el 02-12-2026), `desk` (mesa de oficina con portátil abierto y tres líneas en pantalla; `tickAt: palabra` dibuja un visto blanco en la pantalla; pies en y=1560, 560×560 px a s=1; desde el 03-12-2026), `stairs` (escalera de cinco peldaños que sube hacia la derecha, con barandilla; pies en y=1560, 450×620 px a s=1; desde el 04-12-2026), `cart` (carrito de la compra de rejilla con barra de pan y bultos dentro, asa a la derecha; pies en y=1560, ~480×560 px a s=1; desde el 05-12-2026), `bag` (bolsa de papel de la compra con barra de pan asomando; pies en y=1560, 240×360 px a s=1; desde el 05-12-2026), `dog` (perro de perfil mirando a la derecha, gris con mancha clara, lengua roja y collar, mueve la cola; `flip: true` lo gira; `leash: [dx, dy]` dibuja la correa desde el collar hasta ese punto (en coordenadas del perro, relativas a sus pies y escaladas con `s`: punto de la mano = ((xMano − x)/s, (yMano − y)/s); con un mimo en `pose: point` la mano está en (x + 270·s, y − 330·s) del mimo); pies en y=1560, ~420×360 px a s=1; desde el 06-12-2026), `snack` (mesita alta de bar redonda con un plato y una manzana encima y un vaso de agua al lado; pies en y=1560, ~390×600 px a s=1; desde el 07-12-2026), `phone` (móvil gigante de atrezo sobre un pie, con un sobre de correo en la pantalla y un globo con número (`badge`, por defecto "3"); `buzzAt: palabra` lo hace vibrar con rayas a los lados durante `buzzFor` s (1,6 por defecto); pies en y=1560, 300×620 px a s=1; desde el 08-12-2026), `window` (ventana de atrezo sobre un pie, con contraventanas de lamas cerradas; `openAt: palabra` las abre y entra la luz: cielo claro con sol blanco, nube, tejados y un haz de luz hasta el suelo; `open: true` = abierta desde el principio; pies en y=1560, 380×820 px a s=1; desde el 09-12-2026), `gate` (verja de la puerta del colegio: dos pilares, barrotes con punta y arco con letrero blanco, por defecto "COLEGIO", cambiable con `label`; pies en y=1560, ~500×820 px a s=1; desde el 10-12-2026), `bench` (banco de parque de listones con respaldo; pies en y=1560, ~480×440 px a s=1; desde el 10-12-2026).
- `card` (cartel con marco: `text, w, h, size, font: serif|italic, color: gold, strike: palabra` = tachado rojo, `ghost` + `solidAt`), `big` (texto grande dorado, p. ej. "Valkyra"), `cta` (`items: [{text, at}]`).
- `cover`: `{"title": ["línea", "con *dorado*"], "t": segundo}`.

## Zona segura (obligatorio, 02-12-2026)
TikTok e Instagram tapan con sus botones: arriba hasta y≈280 (pestañas), abajo desde y≈1400 (usuario, texto del post, comentarios) y a la derecha x>940 entre y≈750 y 1400 (likes, compartir). Todo el texto y lo importante va entre y 300 y 1380 y entre x 80 y 920. El motor ya coloca ahí el texto de arriba/abajo; en los `els` no pongas textos, carteles ni CTA fuera de esa zona (los dibujos de decorado sí pueden salirse). Antes de renderizar, mira los fotogramas de prueba pensando en esa zona.

## Reglas
- Escena 0 = gancho: nombra el cigarro/tabaco/fumar/piti.
- Estructura: gancho que sorprende → el momento → un truco concreto en carteles → la caja que se abre con algo dorado → "Valkyra" al final → CTA (síguenos + guardar/compartir/comentar).
- Franja de 9 a 13 h: momentos de mañana (despertar, primer café, camino al trabajo, pausa de media mañana, antes de comer).
- Tono de chico, informal y directo (segunda persona, "piti" vale). Sin precios ni "promoción", sin promesas ni claims médicos; cifras solo de datos.md.
- Cambia cada día el momento, los objetos y las poses. Objeto nuevo → dibújalo en template.html (plano, en grises; solo el dorado tiene color) y documéntalo aquí.

## Flujo
1. `python3 engine/tts.py <ep>` · 2. `node engine/render.js <ep> --preview t1,t2,…` y míralos · 3. `node engine/render.js <ep>` y `--cover`.
Ejemplo: `episodes/2026-11-30-primer-cigarro-mudo/script.json`.
