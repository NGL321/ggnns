/* colors for what a listener does */
const KC={relay:'var(--neg)',mixer:'var(--pos)',keeper:'var(--blk)',switch:'var(--swi)'},pie=(x,y,r,ks,sw=.8,dash='')=>{const n=ks.length,p=t=>[x+r*Math.sin(t*2*Math.PI),y-r*Math.cos(t*2*Math.PI)];return`<circle cx="${x}" cy="${y}" r="${r}" fill="${n===1?KC[ks[0]]:'var(--pane)'}"/>`+(n>1?ks.map((k,i)=>`<path d="M${x} ${y}L${p(i/n)}A${r} ${r} 0 0 1 ${p((i+1)/n)}Z" fill="${KC[k]}"/>`).join(''):'')+`<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="var(--ink)" stroke-width="${sw}" ${dash}/>`};

