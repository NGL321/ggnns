/* growing: bits shown, computed once for each size (chain, sheet, everyone) */
{const T=[[1.094,1.392,1.466,1.474,1.474],[.694,1.437,2.18,2.924,3.667],[.326,.82,1.178,1.374,1.374]],Z=[1,4,9,16,25],nm=['chain','sheet','fully connected network'];let w=1;const g=RG('gwn',()=>draw());
const draw=()=>{const k=g(),m=Z[k],q=k+1;let P,I,B,L='',r;$('#gwv').textContent=m;
 if(w===0){r=3.9;P=[...Array(41)].map((_,i)=>{const y=Math.floor(i/7),x=i%7;return[8+14*(y%2?6-x:x),8+16.5*y]});const s=20-Math.floor(m/2);I=i=>i>=s&&i<s+m;B=i=>i===s-1||i===s+m;L='M'+P.join('L')}
 else if(w===1){r=3.5;P=[...Array(81)].map((_,i)=>[6+11*(i%9),6+11*Math.floor(i/9)]);const s=4-Math.floor(q/2),d=i=>{const x=i%9,y=Math.floor(i/9),f=t=>Math.max(s-t,t-(s+q-1),0);return f(x)+f(y)};I=i=>d(i)===0;B=i=>{const v=d(i);return v===1||v===2};for(let i=0;i<9;i++)L+=`M6 ${6+11*i}H94M${6+11*i} 6V94`}
 else{r=2.7;P=[...Array(41)].map((_,i)=>{const a=i/41*2*Math.PI-Math.PI/2;return[50+45*Math.cos(a),50+45*Math.sin(a)]});I=i=>i<m;B=i=>i>=m;P.forEach((a,i)=>P.slice(i+1).forEach(b=>L+=`M${a}L${b}`))}
 const nb=P.filter((_,i)=>B(i)).length;
 set('#gwg','0 0 100 100',`<path d="${L}" fill="none" stroke="var(--ink)" stroke-width="${w===2?.25:.7}" opacity="${w===2?.3:.6}"/>`+P.map((p,i)=>`<circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="${I(i)?'var(--ink)':B(i)?'var(--blk)':'var(--pane)'}" stroke="var(--ink)" stroke-width=".6"/>`).join(''));
 set('#gwc','0 0 120 78',`<path d="M6 62H116" stroke="var(--mute)" stroke-width=".5"/>`+Z.map((z,i)=>{const v=T[w][i]/z,h=46*v/1.1,x=10+21.5*i;return`<rect x="${x}" y="${62-h}" width="16" height="${h}" fill="${i===k?'var(--blk)':'var(--soft)'}" stroke="var(--ink)" stroke-width="${i===k?.9:.4}"/>`+lab(x+8,62-h-2.5,f2(v),5.6)+lab(x+8,70,z,5.6)}).join('')+lab(61,77,'inside neurons',5.4));
 $('#gwx').textContent=`${m} inside, ${nb} on the boundary. The boundary shows ${f2(T[w][k])} bits in all, or ${f2(T[w][k]/m)} for each inside neuron.`+(w===2?' There is no outside left.':'');
 document.querySelectorAll('#gwb button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.w===w));ST.gw=w+''};
$('#gwb').onclick=e=>{const q=e.target.dataset.w;if(q){w=+q;draw()}};ST.setGw=q=>{w=+q;draw()};draw()}

