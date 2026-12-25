/* graph picture */
function graph(el,{A,pos,H=70,r=5,vals,names,bend=0,arrows=true}){
  const m=amax(A),id=el.closest('[id]').id||el.id;el.setAttribute('viewBox',`0 0 100 ${H}`);
  const mk=['pos','neg'].map(k=>`<marker id="${id}${k}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="3.4" markerHeight="3.4" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--${k})"/></marker>`).join('');let e='';
  A.forEach((row,v)=>row.forEach((w,u)=>{if(!w)return;const[x1,y1]=pos[u],[x2,y2]=pos[v];let d;
    if(u===v){const cx=50,cy=H/2,q=Math.hypot(x1-cx,y1-cy)||1,ux=(x1-cx)/q,uy=(y1-cy)/q,k=r*3.2,sx=-uy,sy=ux;d=`M${x1+ux*r*.7+sx*r*.7} ${y1+uy*r*.7+sy*r*.7}C${x1+ux*k+sx*k*.7} ${y1+uy*k+sy*k*.7} ${x1+ux*k-sx*k*.7} ${y1+uy*k-sy*k*.7} ${x1+ux*r*.75-sx*r*.75} ${y1+uy*r*.75-sy*r*.75}`}
    else{const L=Math.hypot(x2-x1,y2-y1),ux=(x2-x1)/L,uy=(y2-y1)/L,mx=(x1+x2)/2-uy*bend,my=(y1+y2)/2+ux*bend,t=(a,b,c,dd)=>{const q=Math.hypot(c-a,dd-b);return[a+(c-a)/q*r,b+(dd-b)/q*r]},p=t(x1,y1,mx,my),z=t(x2,y2,mx,my);d=`M${p}Q${mx} ${my} ${z}`}
    e+=`<path data-e="${v}-${u}" data-u="${u}" d="${d}" stroke="${col(w)}" stroke-width="${.4+1.1*Math.abs(w)/m}" ${arrows?`marker-end="url(#${id}${w>0?'pos':'neg'})"`:''}/>`}));
  S(el,`<defs>${mk}</defs><g fill="none">${e}</g><g>${pos.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--pane)" stroke="var(--ink)" stroke-width=".6"/><circle class="v" cx="${x}" cy="${y}" r="${r-.3}"/>${vals?`<text class="t" x="${x}" y="${y+1.6}" text-anchor="middle" font-size="4.6" font-weight="600" fill="var(--ink)"></text>`:''}${names?`<text x="${x}" y="${y-r-2}" text-anchor="middle" font-size="4.2" fill="var(--ink)">${names[i]}</text>`:''}`).join('')}</g>`);
  const V=[...el.querySelectorAll('.v')],Tx=[...el.querySelectorAll('.t')],P=[...el.querySelectorAll('[data-e]')];
  return{state(x){const q=Math.max(1,...x.map(Math.abs));V.forEach((c,i)=>{c.setAttribute('fill',col(x[i]));c.setAttribute('fill-opacity',op(x[i],q))});Tx.forEach((t,i)=>t.textContent=n0(x[i]));P.forEach(p=>p.setAttribute('opacity',Math.abs(x[p.dataset.u])>.005?1:.3))},
    mark(k){P.forEach(p=>p.setAttribute('opacity',p.dataset.e===k?1:.12))}}}

