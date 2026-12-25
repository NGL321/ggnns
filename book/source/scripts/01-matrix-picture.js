/* matrix picture: sender strip on top, receiver strip on the right */
function mat(el,{A,div=[],vals,names,onpick,strips=true,maxH=1.05}){
  const R=A.length,C=A[0].length,u=10,h=Math.min(u,maxH*C*u/R),m=amax(A),L=names?9:0,T=(names?8:0)+(strips?14:0),W=L+C*u+(strips?14:1),H=T+R*h+1;
  el.setAttribute('viewBox',`-.5 -.5 ${W} ${H}`);
  const cells=A.flatMap((r,i)=>r.map((w,j)=>w?`<rect x="${L+j*u}" y="${T+i*h}" width="${u}" height="${h}" fill="${col(w)}" fill-opacity="${op(w,m)}"/>`+(vals?`<text x="${L+j*u+u/2}" y="${T+i*h+6.6}" font-size="4.6" text-anchor="middle" font-weight="600" fill="var(--ink)">${n0(w)}</text>`:''):'')).join('');
  const lines=div.map(([d,a])=>a?`<path d="M${L} ${T+d*h}h${C*u}" />`:`<path d="M${L} ${T+d*h}h${C*u}M${L+d*u} ${T}v${R*h}"/>`).join('');
  const nm=names?names.map((n,i)=>`<text x="${L+i*u+5}" y="5.5" text-anchor="middle">${n}</text><text x="${L-2}" y="${T+i*h+6.6}" text-anchor="end">${n}</text>`).join(''):'';
  S(el,`<rect x="${L}" y="${T}" width="${C*u}" height="${R*h}" fill="var(--pane)" stroke="var(--ink)" stroke-width=".5"/><g>${cells}</g><g stroke="var(--ink)" stroke-width=".25" opacity=".55">${lines}</g><g font-size="4.6" fill="var(--ink)">${nm}</g><g class="st"></g><g class="mk" fill="none" stroke="var(--ink)" stroke-width="${Math.max(.8,C/30)}"></g>`);
  const st=el.querySelector('.st'),mk=el.querySelector('.mk');
  const o={state(x,y){const a=Math.max(1,...x.map(Math.abs)),b=Math.max(1,...y.map(Math.abs));
      const c=(X,Y,w,hh,v,q)=>`<rect x="${X}" y="${Y}" width="${w}" height="${hh}" fill="${col(v)}" fill-opacity="${op(v,q)}" stroke="var(--ink)" stroke-width=".25"/>`+(vals&&v?`<text x="${X+5}" y="${Y+6.6}" font-size="4.6" font-weight="600" text-anchor="middle" fill="var(--ink)">${n0(v)}</text>`:'');
      S(st,x.map((v,j)=>c(L+j*u,T-14,u,u,v,a)).join('')+y.map((v,i)=>c(L+C*u+3,T+i*h,u,h,v,b)).join(''))},
    row(i){S(mk,i<0?'':`<rect x="${L}" y="${T+i*h}" width="${C*u}" height="${h}"/>`)},cell(i,j){S(mk,`<rect x="${L+j*u}" y="${T+i*h}" width="${u}" height="${h}"/>`)}};
  if(onpick){const p=e=>{const b=el.getBoundingClientRect(),X=(e.clientX-b.left)/b.width*W-.5-L,Y=(e.clientY-b.top)/b.height*H-.5-T,i=Math.floor(Y/h),j=Math.floor(X/u);if(i>=0&&i<R&&j>=0&&j<C)onpick(i,j)};el.onpointerdown=p;el.onpointermove=e=>{if(e.pointerType==='mouse'||e.buttons)p(e)}}
  return o}

