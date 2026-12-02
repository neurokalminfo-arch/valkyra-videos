// Carrusel de imágenes con el estilo ilustrado (o el que diga script.style): una imagen 1080x1920 por diapositiva.
// Uso: node engine/carrusel.js episodes/<id>   -> slide_01.jpg, slide_02.jpg… en la carpeta del episodio.
// script.json: {"type": "carrusel", "style": "ilustrado", "slides": [{caption, bg, cam, els}, …]}
// Cada diapositiva es una escena congelada: todo visible y el texto de abajo (caption) entero encendido.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ep = path.resolve(process.argv[2]);
const script = JSON.parse(fs.readFileSync(path.join(ep, 'script.json')));
const slides = script.slides;
const scenes = slides.map((s, i) => ({ capSize: 78, ...s, say: s.caption || s.say || '', cam: s.cam || { z0: 1, z1: 1 } }));
const timing = { scenes: scenes.map((s, i) => { const st = i * 2; const words = (s.say.replace(/\*/g, '').match(/[\p{L}\p{N}]+/gu) || []).map(w => [w, st]); return { start: st, end: st + 2, end_speech: st + 1, words }; }) };
timing.duration = slides.length * 2;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.addInitScript(d => { window.DATA = d; }, { script: { ...script, scenes }, timing });
  await p.goto('file://' + path.join(__dirname, (script.style || 'ilustrado') + '/template.html'));
  await p.evaluate(() => window.READY);
  for (let i = 0; i < slides.length; i++) {
    await p.evaluate(t => render(t), i * 2 + 1.5);
    const f = path.join(ep, `slide_${String(i + 1).padStart(2, '0')}.jpg`);
    await p.screenshot({ path: f, type: 'jpeg', quality: 90 });
    console.log('ok', f);
  }
  await b.close();
})();
