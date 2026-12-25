/* energy, one term per neuron */
{const g=RG('eh',()=>draw()),P=[[16,18],[16,66],[60,18],[60,66],[104,42]],E=[[0,2,1],[1,2,1],[0,3,1],[1,3,-1],[2,4,2],[3,4,1]],nm=['x1','x2','h1','h2','y'],draw=()=>{const h=g(),x=[1,.5,h,.5,3.5],e=x.map((v,i)=>.5*(v-E.filter(q=>q[1]===i).reduce((s,q)=>s+q[2]*x[q[0]],0))**2),t=sum(e);$('#ehv').textContent=n0(h);
 set('#eg','0 0 120 86',mk('egm',5)+hl([0,1,2].map(i=>P[i]),C3[0],24)+hl([2,3,4].map(i=>P[i]),C3[1],20)+E.map(([u,v])=>wire(P[u],P[v],9,'egm',1.1)).join('')+P.map((p,i)=>nd(p[0],p[1],9,{t:n0(x[i]),fs:7,sw:i===2?2.4:1})+lab(p[0],p[1]-11,nm[i],5.5)).join(''));
 set('#eb','0 0 120 74',[...nm.map((n,i)=>[n,e[i],i===2||i===4]),['total',t,2]].map(([n,v,k],i)=>{const y=3+12*i,W=Math.min(72,v*8);return lab(17,y+7,n,6,'end')+`<rect x="21" y="${y}" width="${W}" height="9" fill="${k===2?'var(--ink)':k?'var(--blk)':'var(--soft)'}" stroke="var(--ink)" stroke-width=".5"/>`+lab(24+W,y+7,f2(v),6,'start')}).join(''));
 $('#ex').textContent=`Total energy ${f2(t)}. Only two terms move with h1: its own, and that of y, which listens to it. `+(Math.abs(h-1.5)<.01?'At 1.5 both are zero, so h1 is content here.':'')};draw()}

