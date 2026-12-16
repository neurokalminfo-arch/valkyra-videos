const C=document.createElement('canvas');C.width=1080;C.height=1920;document.body.appendChild(C);const X=C.getContext('2d');
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,TAU=Math.PI*2;
const eo=x=>1-Math.pow(1-cl(x),3);
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const mc=(a,b,k)=>{a=hx(a);b=hx(b);return '#'+a.map((v,i)=>Math.round(mix(v,b[i],cl(k))).toString(16).padStart(2,'0')).join('')};
