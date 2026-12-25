/* laplacian, building a switch, arrays and hypernetworks */
{const mk=(id,s=5)=>`<defs>${['pos','neg','ink','swi'].map(k=>`<marker id="${id}${k}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="${s}" markerHeight="${s}" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--${k})"/></marker>`).join('')}</defs>`,
set=(id,vb,h)=>{$(id).setAttribute('viewBox',vb);S($(id),h)},
tx=(x,y,t,s=6,a='middle')=>`<text x="${x}" y="${y}" font-size="${s}" font-weight="600" text-anchor="${a}" fill="var(--ink)">${t}</text>`,
nd=(x,y,r,t,o={})=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--pane)"/><circle cx="${x}" cy="${y}" r="${r}" fill="${o.f||'var(--pane)'}" fill-opacity="${o.q??1}" stroke="var(--ink)" stroke-width="1.1"/>`+(t==null?'':tx(x,y+(o.s||6)*.35,t,o.s||6)),
wr=(id,a,b,r1,r2,k='ink',w=1.2,x='')=>{const q=Math.hypot(b[0]-a[0],b[1]-a[1]),u=(b[0]-a[0])/q,v=(b[1]-a[1])/q;return`<path d="M${a[0]+u*r1} ${a[1]+v*r1}L${b[0]-u*(r2+.8)} ${b[1]-v*(r2+.8)}" stroke="var(--${k})" stroke-width="${w}" fill="none" marker-end="url(#${id}${k})" ${x}/>`},
vf=(v,m)=>({f:col(v),q:op(v,m)}),press=(id,k,v)=>document.querySelectorAll(id+' button').forEach(b=>b.setAttribute('aria-pressed',b.dataset[k]===String(v)));
