// Uso: node render.js episodes/<id> [--preview 2.5,8,14]
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const ep = path.resolve(process.argv[2]);
const prev = process.argv[3] === '--preview' ? process.argv[4].split(',').map(Number) : null;
const coverMode = process.argv[3] === '--cover';
let script = JSON.parse(fs.readFileSync(path.join(ep, 'script.json')));
let timing = JSON.parse(fs.readFileSync(path.join(ep, 'timing.json')));
if (coverMode && !['collage', 'comic', 'ilustrado', 'libreta', 'mudo'].includes(script.style)) { // portada: una sola escena con el texto de 'cover' (o la primera escena)
  const c = script.cover || script.scenes[0];
  const zone = c.zone !== undefined ? c.zone : { type: 'pendant' };
  script = { ...script, cover: true, scenes: [{ kicker: c.kicker, title: c.title, zone, bg: c.bg !== undefined ? c.bg : (script.account === 'oficial' ? { type: 'night' } : undefined) }] };
  timing = { scenes: [{ start: 0, end: 99, end_speech: 99, words: [] }], duration: 99 };
}
const FPS = 30, LEAD = 0.3, dur = timing.duration + LEAD;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.addInitScript(d => { window.DATA = d; }, { script, timing });
  const ilu = ['ilustrado', 'libreta', 'mudo'].includes(script.style); // plantilla propia + banda sonora propia (engine/<estilo>/audio.py)
  const collage = ['collage', 'comic'].includes(script.style); // los dos usan eventos + banda sonora de collage/audio.py
  await p.goto('file://' + path.join(__dirname, ilu ? script.style + '/template.html' : script.style === 'comic' ? 'comic/template.html' : collage ? 'collage/template.html' : 'template.html'));
  await p.evaluate(() => document.fonts.ready);
  if (ilu) await p.evaluate(() => window.READY);
  if (collage) { await p.evaluate(() => window.READY); fs.writeFileSync(path.join(ep, 'events.json'), JSON.stringify(await p.evaluate(() => window.EVENTS))); }
  if (coverMode) {
    await p.evaluate(c => { document.body.classList.add('cover'); render(c ? c : 20); }, ilu ? (script.cover && script.cover.t !== undefined ? script.cover.t : 1.5) : collage ? (script.cover && script.cover.t !== undefined ? script.cover.t : Math.min(3.6, timing.scenes[0].end_speech - 0.2)) : 0);
    await p.screenshot({ path: path.join(ep, 'cover.jpg'), type: 'jpeg', quality: 90 });
    await b.close(); console.log('ok', path.join(ep, 'cover.jpg')); return;
  }
  if (prev) {
    for (const t of prev) { await p.evaluate(t => render(t), t); await p.screenshot({ path: path.join(ep, `prev_${t}.jpg`), type: 'jpeg', quality: 85 }); }
    await b.close(); return;
  }
  const tmp = path.join(ep, 'video_tmp.mp4'), silent = path.join(ep, 'silent_tmp.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', script.style === 'mudo' ? '26' : '18', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.ceil(dur * FPS);
  for (let f = 0; f < N; f++) {
    await p.evaluate(t => render(t), f / FPS - LEAD);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  let voice = path.join(ep, 'voice.mp3');
  if (collage || ilu) { execFileSync('python3', [path.join(__dirname, ilu ? script.style : 'collage', 'audio.py'), ep, String(LEAD)], { stdio: 'inherit' }); voice = path.join(ep, 'mix_tmp.wav'); }
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', silent, '-i', voice, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-af', (collage || ilu) ? 'apad,loudnorm=I=-14:TP=-1.5:LRA=11' : `adelay=${LEAD * 1000}|${LEAD * 1000},apad,loudnorm=I=-14:TP=-1.5:LRA=11`, '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp]);
  fs.renameSync(tmp, path.join(ep, 'final.mp4')); fs.unlinkSync(silent); if (collage || ilu) fs.unlinkSync(voice);
  console.log('ok', path.join(ep, 'final.mp4'), dur.toFixed(1) + 's');
})();
