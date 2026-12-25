/* shapes */
{let w='straight';const N=RG('shn',()=>draw()),circ=(n,R=30)=>[...Array(n)].map((_,i)=>{const a=i/n*2*Math.PI-Math.PI/2;return[60+R*1.25*Math.cos(a),39+R*Math.sin(a)]});
const draw=()=>{const m=N(),ringy=w==='ring'||w==='cross',n=ringy?m:m+1;let P,E;
 if(w==='straight'){P=[...Array(n)].map((_,i)=>[60+(i-(n-1)/2)*Math.min(20,104/(n-1)),39+(i%2?9:-9)]);E=P.slice(1).map((_,i)=>[i,i+1])}
 else if(w==='branched'){P=[...Array(n)].map((_,i)=>{const d=Math.floor(Math.log2(i+1)),k=i+1-2**d;return[120*(k+.5)/2**d,8+21*d]});E=P.slice(1).map((_,i)=>[i>>1,i+1])}
 else{P=circ(n);E=w==='ring'?P.map((_,i)=>[i,(i+1)%n]):P.flatMap((_,i)=>P.flatMap((_,j)=>i===j?[]:[[i,j]]))}
 const A=zeros(n,n);E.forEach(([u,v],i)=>A[v][u]=(w==='cross'?.1:.5)+.03*(i%5));const D=eye(n).map((r,i)=>r.map((x,j)=>x-A[i][j])),C=ST.cliq(mm(tp(D),D).map(r=>r.map(x=>Math.abs(x)>1e-9))),b=C.length,both=(u,v)=>A[v][u]&&A[u][v];
 $('#shv').textContent=m;set('#shg','0 -1 120 80',mk('shm',3.6)+C.map((c,i)=>hl(c.map(v=>P[v]),C3[b>3&&w==='ring'&&i===b-1&&i%3===0?1:i%3],12-2*(i%3))).join('')+E.map(([u,v])=>{if(both(u,v)){if(u>v)return'';const[a,c]=[P[u],P[v]];return`<path d="M${a}L${c}" stroke="var(--ink)" stroke-width=".6"/>`}return wire(P[u],P[v],3.8,'shm',.8)}).join('')+P.map(p=>nd(p[0],p[1],3.8,{sw:.7})).join(''));
 $('#shx').textContent=`${m} listeners, ${b===1?'1 monomer':b+' monomers'}. `+(b===1?(w==='cross'?'Everyone is linked to everyone, so they have fused.':m===2?'Two neurons that hear each other can\u2019t be divided.':'Three in a ring are all linked, so they have fused.'):w==='ring'?'It can be divided, but there is no loose end.':'Each listener is still a monomer of its own.');
 document.querySelectorAll('#shb button').forEach(q=>q.setAttribute('aria-pressed',q.dataset.w===w));ST.sh=w};
$('#shb').onclick=e=>{const q=e.target.dataset.w;if(q){w=q;draw()}};ST.setSh=q=>{w=q;draw()};draw()}

