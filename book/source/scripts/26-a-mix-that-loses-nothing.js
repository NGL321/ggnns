/* a mix that loses nothing */
{const a=RG('ma',()=>draw()),b=RG('mb',()=>draw()),draw=()=>{const p=a(),q=b(),y=p+q,z=p+2*q,v=(x,y0,t,m)=>nd(x,y0,14,{fill:col(t),op:Math.abs(t)<.005?0:op(t,m),t:n0(t),fs:11,sw:1.4});$('#mav').textContent=n0(p);$('#mbv').textContent=n0(q);
 set('#mg','0 0 170 104',mk('mgm',6)+[[[24,24],[146,24],1],[[24,24],[146,80],1],[[24,80],[146,24],1],[[24,80],[146,80],2]].map(([s,t,w])=>wire(s,t,14,'mgm',1.1*w)).join('')+[[85,20,1],[56,34,1],[56,75,1],[85,93,2]].map(([x,y0,t])=>`<circle cx="${x}" cy="${y0-3}" r="6" fill="var(--bg)" fill-opacity="0"/>`+lab(x,y0,'\u00d7 '+t,7.5)).join('')+v(24,24,p,6)+v(24,80,q,6)+v(146,24,y,9)+v(146,80,z,9));
 $('#mx').textContent=`The listeners hear ${n0(y)} and ${n0(z)}. Working back: sender 1 is 2 \u00d7 ${y<0?'('+n0(y)+')':n0(y)} \u2212 ${z<0?'('+n0(z)+')':n0(z)} = ${n0(p)}, and sender 2 is ${n0(z)} \u2212 ${y<0?'('+n0(y)+')':n0(y)} = ${n0(q)}.`};draw()}

