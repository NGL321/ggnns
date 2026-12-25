/* chapter 3: joining blocks */
{const mk=(id,s)=>`<defs><marker id="${id}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="${s}" markerHeight="${s}" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--ink)"/></marker></defs>`,
set=(id,vb,h)=>{$(id).setAttribute('viewBox',vb);S($(id),h)},
nd=(x,y,r,o={})=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--pane)"/><circle cx="${x}" cy="${y}" r="${r}" fill="${o.fill||'var(--pane)'}" fill-opacity="${o.op??1}" stroke="var(--ink)" stroke-width="${o.sw||r*.12}"/>`+(o.t!=null?`<text x="${x}" y="${y+(o.fs||r)*.35}" font-size="${o.fs||r}" font-weight="600" text-anchor="middle" fill="var(--ink)">${o.t}</text>`:''),
wire=(a,b,r,id,sw=1.5,x='')=>{const q=Math.hypot(b[0]-a[0],b[1]-a[1]),u=(b[0]-a[0])/q,v=(b[1]-a[1])/q;return`<path d="M${a[0]+u*(r+1)} ${a[1]+v*(r+1)}L${b[0]-u*(r+1.5)} ${b[1]-v*(r+1.5)}" stroke="var(--ink)" stroke-width="${sw}" fill="none" marker-end="url(#${id})" ${x}/>`},
hl=(P,c,w)=>`<path d="M${ST.hull(P).join('L')}Z" fill="${c}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" opacity=".28"/>`,
C3=['var(--pos)','var(--neg)','var(--blk)'],lab=(x,y,t,s=8,a='middle')=>`<text x="${x}" y="${y}" font-size="${s}" font-weight="600" text-anchor="${a}" fill="var(--ink)">${t}</text>`;
