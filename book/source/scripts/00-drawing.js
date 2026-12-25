{
const $=s=>document.querySelector(s), S=(e,h)=>e.innerHTML=h, f2=v=>(Math.abs(v)<.005?0:v).toFixed(2).replace('-','\u2212'), n0=v=>String(+v.toFixed(2)).replace('-','\u2212');
const col=v=>v>=0?'var(--pos)':'var(--neg)', op=(v,m)=>v?Math.min(1,.12+.88*Math.abs(v)/m):0;
const zeros=(r,c)=>Array.from({length:r},()=>Array(c).fill(0)), mul=(A,x)=>A.map(r=>r.reduce((s,w,j)=>s+w*x[j],0));
const amax=A=>Math.max(1e-9,...A.flat().map(Math.abs)), sum=a=>a.reduce((s,v)=>s+v,0);
document.querySelectorAll('[data-tex]').forEach(e=>{window.katex?katex.render(e.dataset.tex,e,{displayMode:true,throwOnError:false}):e.textContent=e.dataset.tex});

