---
name: valkyra-italia
description: Cuenta italiana de Valkyra en TikTok (la antigua @neurokalm.oficial, marca Metricool 7796202). 1 publicación al día entre las 18:00 y las 21:00 (Madrid), alternando reel y carrusel, en italiano cercano, con el estilo ilustrado de @calma.valkyra.
---

# Valkyra Italia (TikTok, desde el 02-12-2026, decisión del usuario)

- **Cuenta:** TikTok de la marca Metricool **"neurokalm cuenta principal" (blogId 7796202)**, providers SOLO `[{"network":"tiktok"}]` (el usuario la cambia de @neurokalm.oficial a una cuenta de Valkyra en italiano). El Instagram @neurokalm de esa marca NO entra aquí: sigue con su vídeo libreta en español.
- **Ritmo:** 1 publicación al día, alternando **reel** un día y **carrusel** el siguiente (mira la última carpeta `episodes/*-it`, campo `"type"`, y haz el otro). Hora distinta cada día entre las 18:00 y las 20:55, distinta de la de ayer.
- **Estilo:** el ilustrado de @calma.valkyra (`engine/ilustrado/`). Se parte del vídeo ilustrado de HOY (`episodes/AAAA-MM-DD-*-ilustrado`; si no hay, el último): mismo momento, mismos dibujos, adaptado al italiano.
- **Idioma y tono:** italiano de Italia, cercano y natural, como una amiga que te da un truco ("tu", "ti va", "prova"). Nada de tono de venta ni "compra ora", ni precios, ni "promo", ni promesas o claims médicos. No traduzcas palabra por palabra: reescribe para que suene italiano. Cifras solo de `datos.md` (NHS / Società Americana contro il Cancro), citando la fuente.
- **Valkyra:** solo al final, en una frase suave que invita a descubrirla en el link in bio ("Se ti va di avere qualcosa tra le mani in quei momenti, Valkyra è nel link in bio."). Varía la frase cada día.
- **Zona segura:** igual que los demás estilos (texto entre y 300 y 1380, x < 920).

## Reel (`"type": "reel"`)
Carpeta `episodes/AAAA-MM-DD-<momento>-it/`. Copia el `script.json` del ilustrado de hoy y cambia: `"lang": "it"`, `"voice_id": "fQmr8dTaOQq116mo2X7F"` (Samanta, voz femenina italiana, cálida; ya está en la cuenta de ElevenLabs), `"type": "reel"`, `"source": "<id del ilustrado>"`, cada `say`/`caption` en italiano (≤ 60 caracteres por escena), y **todas las palabras de `at`, `faceAt`, `poseAt`, `glowAt`** por la palabra italiana que se dice en esa escena; los `text` y `pill` también en italiano. La última escena: "Valkyra" + pastillas `SEGUICI` y `LINK IN BIO`. Caption, hashtags (#smetteredifumare #senzafumo #vogliadifumare …), `cover` y `tiktok_title` en italiano. Luego `python3 engine/tts.py <ep>`, fotogramas de prueba, `node engine/render.js <ep>` y `--cover`. Ejemplo: `episodes/2026-12-02-panni-it/`.

## Carrusel (`"type": "carrusel"`)
Carpeta `episodes/AAAA-MM-DD-<momento>-it/` con `script.json` = `{"type": "carrusel", "style": "ilustrado", "lang": "it", "slides": [...], "caption", "hashtags", "tiktok_title"}`. 5–7 diapositivas: 1) gancho grande con `text` (2 líneas, y≈430) que nombra la sigaretta/il fumo; 2) por qué pasa; 3–4) el truco en pasos cortos; 5) el gesto con el ciondolo; última) final negro con el colgante, "Valkyra" y una pastilla `LINK IN BIO`. Cada diapositiva es una escena congelada del ilustrado (`bg`, `cam` con `z0 = z1`, `els` sin `at`), con su frase en `caption` (máx. ~70 caracteres; sale grande y encendida abajo). Render: `node engine/carrusel.js <ep>` → `slide_01.jpg…`; míralas todas. Ejemplo: `engine/italia/ejemplo-carrusel.json`.

## Publicar
Commit + push; usa las URL raw con el SHA del commit (`https://raw.githubusercontent.com/neurokalminfo-arch/valkyra-videos/<sha>/episodes/<id>/…`) y comprueba con curl que dan 200.
- Reel: `createScheduledPost` blogId 7796202, providers `[tiktok]`, media = final.mp4, `videoThumbnailUrl` = cover.jpg, `tiktokData: {title, privacyOption: PUBLIC_TO_EVERYONE, isAigc: true}`.
- Carrusel: igual pero media = la lista de URL de `slide_XX.jpg` en orden, sin `videoThumbnailUrl`, `tiktokData: {title, privacyOption: PUBLIC_TO_EVERYONE, photoCoverIndex: 0, autoAddMusic: true}`.
- `draft: false`, `autoPublish: true`, texto = caption + hashtags. Comprueba con `getScheduledPosts` (7796202) que queda con `draft: false`.
