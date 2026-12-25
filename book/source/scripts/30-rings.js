/* rings: how far the parts-minus-overlaps count is off */
{const g=RG('sw2',()=>draw()),gap=(w,n)=>{const h=[...Array(n)].map((_,k)=>w**k/(1-w**n)),c=j=>sum(h.map((v,k)=>v*h[(k+j)%n])),a=c(0),b=c(1);return-Math.log2(1-w**n)-n/2*Math.log2((a*a-b*b)/a)},draw=()=>{const w=g(),v=[...Array(9)].map((_,i)=>gap(w,i+4));$('#sw2v').textContent=f2(w);
 set('#sg','0 0 160 66',`<path d="M4 50H156" stroke="var(--mute)" stroke-width=".5"/>`+v.map((q,i)=>{const x=7+16.6*i,h=38*q/2.2;return`<rect x="${x}" y="${50-h}" width="12" height="${Math.max(h,.3)}" fill="var(--pos)"/>`+lab(x+6,50-h-2,f2(q),4.8)+lab(x+6,56.5,i+4,4.8)}).join('')+lab(80,64,'neurons in the ring',5));
 $('#sgx').textContent=`At strength ${n0(w)}, the count is off by ${f2(v[0])} bits for a ring of 4 and by ${f2(v[8])} for a ring of 12.`};draw()}}

