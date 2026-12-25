/* reach */
{const g=RG('rw',()=>draw()),draw=()=>{const w=g(),L=-1/Math.log(w),P=[...Array(10)].map((_,i)=>[14+25*(i<5?i:9-i),i<5?13:47]);$('#rwv').textContent=f2(w);
 set('#rcg','0 0 128 66',mk('rcm',4)+P.slice(1).map((p,i)=>wire(P[i],p,8,'rcm',.9)).join('')+P.map((p,i)=>nd(p[0],p[1],8,{fill:'var(--pos)',op:.9*w**i,t:Math.round(100*w**i)+'%',fs:5,sw:.8})).join('')+lab(14,63,'9 joints away',5,'start').replace('x="14"','x="6"'));
 $('#rcx').textContent=`Persistence length: ${L<10?L.toFixed(1):Math.round(L)} joints. After 9 joints, ${Math.round(100*w**9)}% of the first neuron\u2019s influence is left.`};draw()}

