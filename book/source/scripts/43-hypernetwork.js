/* hypernetwork */
{const N=['x1','x2','z','s1','s2','h1','h2','p1','p2','p3','p4','y1','y2'],B=zeros(13,13),b=Array(13).fill(0),V=[[1,1],[2,-1]],U=[[1,1],[1,-1]],e=(v,u,w)=>B[N.indexOf(v)][N.indexOf(u)]=w;
e('s1','z',1);e('s2','z',-1);b[4]=1;[0,1].forEach(c=>{[0,1].forEach(u=>e('h'+(c+1),'x'+(u+1),V[c][u]));[1,-1].forEach((q,i)=>{const p='p'+(2*c+i+1);e(p,'h'+(c+1),q);e(p,'s'+(c+1),5);b[N.indexOf(p)]=-5;[0,1].forEach(v=>e('y'+(v+1),p,q*U[v][c]))})});
let z=0;const run=()=>{let x=Array(13).fill(0);const I=b.map((v,i)=>v+(i===0?2:i===1?1:i===2?z:0));for(let t=0;t<6;t++)x=mul(B,x).map((v,i)=>i>6&&i<11?relu(v+I[i]):v+I[i]);return x};
const M=mat($('#hym'),{A:B,vals:1,names:N,div:[[2],[5],[7],[11]],onpick(i,j){M.cell(i,j);const w=B[i][j];$('#hyx').textContent=w?`${N[j]} sends to ${N[i]} with weight ${n0(w)}.`:`${N[j]} has no connection to ${N[i]}.`}});
const draw=()=>{const x=run(),v=n=>x[N.indexOf(n)],o=[v('s1'),v('s2')],Y=[24,96],X={x:14,h:54,s:92,y:146},W=[0,1].map(i=>[0,1].map(j=>sum([0,1].map(c=>U[i][c]*o[c]*V[c][j]))));press('#hyb','z',z);M.state(x,x);M.row(-1);
set('#hyg','0 8 164 104',mk('hy',4.6)+Y.flatMap((a,u)=>Y.map((q,c)=>wr('hy',[X.x,a],[X.h,q],9,9,V[c][u]>0?'pos':'neg',.5+.6*Math.abs(V[c][u])))).join('')+Y.map((a,c)=>`<path d="M${X.h+9} ${a}H${X.s}" stroke="var(--ink)" stroke-width="1.2"/>`+Y.map((q,i)=>`<g opacity="${o[c]?1:.18}">${wr('hy',[X.s,a],[X.y,q],3,9,U[i][c]>0?'pos':'neg',1.1)}</g>`).join('')).join('')
+wr('hy',[62,60],[90,48],8,7,'swi')+wr('hy',[62,60],[90,72],8,7,'swi')+`<path d="M92 41V30M92 79V90" stroke="var(--swi)" stroke-width="1.2" stroke-dasharray="3 2"/>`
+nd(62,60,8,n0(z),{f:'var(--swi)',q:.7*z,s:6.4})+[48,72].map((q,c)=>nd(92,q,7,n0(o[c]),{f:'var(--swi)',q:.7*o[c],s:6})).join('')+Y.map((a,c)=>`<circle cx="${X.s}" cy="${a}" r="5" fill="${o[c]?'var(--swi)':'var(--pane)'}" stroke="var(--swi)" stroke-width="1.6"/>`).join('')
+Y.map((a,i)=>nd(X.x,a,9,n0(v('x'+(i+1))),{...vf(v('x'+(i+1)),4),s:6.6})+nd(X.h,a,9,n0(v('h'+(i+1))),{...vf(v('h'+(i+1)),4),s:6.6})+nd(X.y,a,9,n0(v('y'+(i+1))),{...vf(v('y'+(i+1)),4),s:6.6})).join(''));
const r=q=>q.map(n0).join(' and ');$('#hyx').textContent=`Only ${z?'the upper':'the lower'} path is open. From input to output the weights are now ${r(W[0])} for the first output, ${r(W[1])} for the second, so it says ${n0(v('y1'))} and ${n0(v('y2'))}.`};
ST.setHz=v=>{ST.hz=z=+v;draw()};$('#hyb').onclick=ev=>{const v=ev.target.dataset.z;if(v!=null)ST.setHz(v)};ST.setHz(0)}}

