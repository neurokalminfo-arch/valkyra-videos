// node render.js page.html out.mp4 dur [t1,t2 stills] | range
const {spawn}=require('child_process');const path=require('path');
let pw;try{pw=require('playwright')}catch(e){pw=require('/opt/node22/lib/node_modules/playwright')}
(async()=>{const [,,page,out,dur,stills]=process.argv;
const b=await pw.chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve(page));await p.evaluate(()=>window.ready);
const shot=t=>p.evaluate(t=>{draw(t);return document.querySelector('canvas').toDataURL('image/jpeg',0.93).slice(23)},t);
if(stills){for(const t of stills.split(',')){require('fs').writeFileSync(`${process.env.D||"f"}/${path.basename(page,'.html')}_${String(t).padStart(5,'0')}.jpg`,Buffer.from(await shot(+t),'base64'))}await b.close();return}
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30',out+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
const N=Math.round(dur*30),t0=Date.now();
for(let i=0;i<N;i++){const buf=Buffer.from(await shot(i/30),'base64');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300==0)console.log(i,N,((Date.now()-t0)/1000).toFixed(0)+'s')}
ff.stdin.end();ff.on('close',c=>{if(c==0)require('fs').renameSync(out+'.tmp.mp4',out);b.close();console.log('done',c)})})();
