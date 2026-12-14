---
name: valkyra-3d
description: Estilo 3D con Blender/Python (bpy + Cycles por código) para TODAS las cuentas de Valkyra desde el 12-12-2026 (decisión del usuario): TikTok @calma.valkyra (vídeos y carruseles), TikTok @valkyra.oficial, Instagram @neurokalm y el TikTok italiano. Bodegón 3D de un momento del día (taza, cenicero, cigarro que se apaga, móvil, llaves…) y el colgante de Valkyra modelado en oro, con luz y cámara animadas; textos en la zona segura.
---

# Valkyra · estilo 3D (Blender/Python)

**Decisión del usuario (09-12-2026 en el proyecto, confirmada el 12-12-2026): todos los vídeos y carruseles de las 4 cuentas se hacen en 3D con Blender/Python.** Nada de estilos 2D (ilustrado, libreta, cine mudo, cómic, collage): esos motores quedan solo como referencia.

## Instalación (en cada sesión)
`pip install --break-system-packages bpy` (Blender 5.3 como módulo de Python; tarda ~1 min). Render con **Cycles CPU** (EEVEE no funciona sin GPU).

## Flujo de un vídeo
1. `script.json` con `"style": "3d"` (formato abajo).
2. Voz: `python3 engine/tts.py <ep>` (ELEVENLABS_API_KEY solo como variable de entorno) → `voice.mp3` + `timing.json`.
3. Música bajo la voz: `python3 engine/ilustrado/audio.py <ep> 0` (calma, italia, libreta: piano cálido) o `python3 engine/mudo/audio.py <ep> 0` (oficial) → `mix_tmp.wav`.
4. Fotogramas de prueba: `python3 engine/blender3d/scene3d.py <ep> --preview t1,t2,…` (uno por escena, ~8 s cada uno) → `preview_XX.png`. Míralos: objetos enteros (nada cortado en los bordes), objetos entre y≈35 % y 60 % de la altura (arriba va el título, abajo los subtítulos), nada importante a la derecha (x > 85 %), el colgante bien visible.
5. Render: `python3 engine/blender3d/scene3d.py <ep> --frames` (7,5 fps, 540x960, ~8 s por fotograma con 2 núcleos: un vídeo de 26 s ≈ 25–30 min; lánzalo en segundo plano con `nohup … &` y sigue). Si se corta, al relanzarlo continúa donde iba (salta los fotogramas ya hechos).
6. Portada: `python3 engine/blender3d/scene3d.py <ep> --cover` (fotograma `cover.t`, 810x1440).
7. Montaje: `python3 engine/blender3d/compose.py <ep>` → interpola a 30 fps, escala a 1080x1920, pone títulos y subtítulos palabra a palabra, fundidos cortos, audio a −14 LUFS → `final.mp4` y `cover.jpg`. Mira 4–5 fotogramas del `final.mp4` (`ffmpeg -ss T -i final.mp4 -frames:v 1 x.jpg`).
8. No subas `frames3d/` ni `preview_*.png` al repositorio (están en `.gitignore`).

## Flujo de un carrusel (@calma.valkyra lunes, miércoles, viernes y domingo; italiano en días de carrusel)
`"type": "carrusel"`, `"slides": [...]` con los mismos campos que una escena (sin `say`; `caption` = frase de abajo). `python3 engine/blender3d/scene3d.py <ep> --slides` (~1 min por diapositiva, 810x1440, 24 muestras) y `python3 engine/blender3d/compose.py <ep> --slides` → `slide_XX.jpg`. Mira TODAS las diapositivas.

## script.json
```json
{"account": "calma|oficial|libreta|italia", "style": "3d", "type": "video|carrusel", "topic", "pillar", "hook", "cta",
 "scenes": [{"say": "texto de la voz", "title": ["línea 1", "línea con *acento*"],
   "set": {"sky": "morning|day|dusk|night|rain", "winX": 1.25, "wall": "#hex", "wall2": "#hex", "table": "#hex", "cloth": "#hex", "window": true},
   "cam": {"orbit": [-8, 0], "dist": [2.7, 2.45], "h": 1.2, "target": [0, 0.1, 0.05], "lens": 62},
   "props": [{"t": "cup", "x": -0.42, "y": 0.05}, {"t": "cig", "x": 0.38, "y": -0.15, "z": 0.06, "rot": 25, "off": "palabra"}]}],
 "caption", "hashtags", "tiktok_title", "cover": {"title": ["…"], "t": 2.5}}
```
- **Paleta por cuenta** (`account`, o `palette` para forzar otra): calma = crema/terracota/salvia, luz cálida; italia = crema/oliva/limón; libreta (Instagram @neurokalm) = azul papel y madera clara; oficial = noche azul oscura, luz ámbar y contraluz cian.
- **set**: pared, zócalo, mesa grande (la cámara no debe ver su borde) y ventana con cielo emisivo (`sky`; `rain` = tarde gris con gotas y regueros en el cristal). `"type": "end"` = fondo negro para el cierre (pon `pills`, p. ej. `["SÍGUENOS", "GUÁRDALO"]`, y `"captions": false`; el motor escribe "Valkyra" en dorado y las pastillas).
- **cam**: órbita (grados, de→a durante la escena), distancia, altura sobre el objetivo, `target` (x, y, z) y `lens` (sensor horizontal de 36 mm). Buenos valores: plano general de mesa `lens 62, dist 2.7→2.45, h 1.25, target z 0.05`; plano medio `lens 72, dist 1.9→1.7, h 0.7, target z 0.15`; colgante de cerca `lens 72, dist 1.35→1.2, h 0.25, target z 0.45`; cierre `lens 80, dist 1.05→0.98, h 0.05, target z 0.55`.
- **props** (coordenadas en metros sobre la mesa, x izquierda→derecha −0.6…0.6, y delante→detrás −0.3…0.8; `rot` en grados, `s` escala): `cup` (taza de café con plato, `color`), `mug` (taza alta de té, `color`), `ashtray` (cenicero), `cig` (cigarro con brasa encendida; `off` = palabra en la que la brasa se apaga), `pack` (paquete de tabaco sin marca, `color`), `pendant` (colgante Valkyra: barra de oro con el orificio calibrado arriba, anilla y cadena; `glow` = palabra en la que se enciende su luz o `true`; `rise` = palabra en la que sube y gira; `spin` = giro continuo en rad/s), `toast` (plato con tostada de tomate), `phone` (móvil, `down: true` = pantalla apagada), `glass` (vaso de agua), `plant` (maceta con planta, `color`), `candle` (vela encendida con luz), `sphere` (esfera que "respira", ciclo de 4 s, `color`, `r`), `keys` (llavero), `notebook` (libreta con boli, `color`), `spray` (pulverizador de limpieza sin marca, `color`, `liquid`, `cap`, `trigger`; mide ~0,45 de alto), `sponge` (esponja amarilla con estropajo verde, `color`, `color2`), `lamp` (lámpara de mesilla con pantalla que da luz cálida, `color` de la base, `on: false` = apagada), `vermut` (vaso bajo de vermut con hielo, rodaja de naranja y aceituna pinchada; `color` del vermut), `olives` (cuenco de aceitunas con palillo, `color` del cuenco), `bowl` (bol con pipas para picar, con alguna pipa suelta en la mesa; `color` del bol, `fill`, `seed`; diámetro ~0,4), `laptop` (portátil abierto con teclado y pantalla encendida; `color` de la carcasa, `screen` color de la pantalla, `on: false` = apagada, `tilt` grados de la tapa hacia atrás; mide 0,6 × 0,42 y ~0,4 de alto), `tissues` (caja de pañuelos de papel con un pañuelo asomando; `color` de la caja, `color2` de la franja; mide 0,34 × 0,18 y ~0,23 de alto), `teapot` (tetera de cerámica con tapa, pitorro y asa; `color` del cuerpo, `knob` color del pomo; ~0,34 de alto y ~0,45 de ancho con pitorro y asa).
- En un carrusel no hay voz: `in`, `off` y `glow` con cualquier palabra se aplican ya hechos (la brasa sale apagada con `off`); usa `glow: true` para el colgante encendido.
- Animación de cualquier objeto: `in` = palabra en la que aparece (crece y baja), `out` = palabra en la que desaparece, `spin`.
- Escenas: 6–8, una idea por escena, el gancho en la 1 (título grande que nombra el tabaco), el gesto con el colgante (lo que calmaba era la calada larga, no el humo; el orificio calibrado marca ese ritmo) y el cierre `end` con la CTA.
- Si hace falta un objeto o decorado nuevo, modélalo en `scene3d.py` (función `mk_<nombre>` con primitivas, base en z=0) y añádelo a esta lista.

## Textos (compose.py)
Títulos en Poppins Bold mayúsculas, blancos con `*acento*` en el color de la cuenta, y≈330 (`titleY`, `titleSize`). Subtítulos palabra a palabra en caja translúcida a y≈1180 (`capY`): la palabra dicha resaltada, las siguientes atenuadas. Todo dentro de la zona segura (y 300–1380, x 80–920). Nunca tapes el colgante con texto: si un plano lo pone a esa altura, mueve la cámara.

Ejemplo: `episodes/2026-12-12-terraza-sabado-3d/` (TikTok @valkyra.oficial, primer vídeo 3D).
