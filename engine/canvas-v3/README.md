# Motor canvas v3 (16-12-2026)
Cuatro mundos visuales hechos con canvas + música sintetizada. Son ejemplos, no plantillas: no repetir un mundo visual en 30 días.
- v1 medusa (respiración) · v2 ola de papel (cuenta de 15 min) · v3 cristal empañado (carta) · v4 cartel tipográfico (datos).
- Render: `node render.js vN.html salida.mp4 <segundos>` (Playwright + ffmpeg). Fuentes: npm @fontsource/fraunces, nunito y @fontsource-variable/archivo; caveat.ttf desde engine/fonts.
- Voz y música: `python3 mix.py vN` con audio/vN.mp3; los cortes de voz están en segs.json.
