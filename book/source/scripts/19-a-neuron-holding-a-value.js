/* a neuron holding a value; null means covered */
nd=(x,y,v,r,fs,m,sw)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--pane)"/><circle cx="${x}" cy="${y}" r="${r}" fill="${v===null?'var(--soft)':col(v)}" fill-opacity="${v===null?1:Math.abs(v)<.005?0:op(v,m)}" stroke="var(--ink)" stroke-width="${sw}" ${v===null?'stroke-dasharray="4 3"':''}/><text x="${x}" y="${y+fs*.35}" font-size="${fs}" font-weight="600" text-anchor="middle" fill="var(--ink)">${v===null?'?':n0(v)}</text>`,
ln=(d,id,sw,x='')=>`<path d="${d}" fill="none" stroke="var(--ink)" stroke-width="${sw}" marker-end="url(#${id})" ${x}/>`,
set=(id,vb,h)=>{$(id).setAttribute('viewBox',vb);S($(id),h)};
const d1=()=>{const p=a(),q=b(),s=p+q;$('#lav').textContent=n0(p);$('#lbv').textContent=n0(q);
 [['a',p,q],['b',p-1,q+1],['c',p+.7,q-.7]].forEach(([k,u,v])=>set('#l1'+k,'0 0 120 90',mk('l1m'+k,7)+ln('M34 27L81 40','l1m'+k,1.6)+ln('M34 63L81 50','l1m'+k,1.6)+nd(19,22,u,15,11.5,4,1.3)+nd(19,68,v,15,11.5,4,1.3)+nd(99,45,s,17,11.5,4,3)));
 $('#l1x').textContent=`${n0(p)} and ${n0(q)} are sent, and ${n0(s)} is heard.`;
 $('#l1r').textContent=`Can the listener work out what was sent? No. It hears ${n0(s)} in all three networks, so the difference between them is lost for good.`};
const d2=()=>{const v=c(),z=v>0?v-1.5:v+1.5;$('#lcv').textContent=n0(v);
 [['a',v,''],['b',null,''],['c',z,'stroke-dasharray="4 3"']].forEach(([k,u,x])=>set('#l2'+k,'0 0 120 90',mk('l2m'+k,7)+ln('M36 40L85 26','l2m'+k,1.6,x)+ln('M36 50L85 64','l2m'+k,1.6,x)+nd(20,45,v,15,11.5,4,1.3)+nd(101,22,v,15,11.5,4,k==='b'?3:1.3)+nd(101,68,u,15,11.5,4,1.3)+(k==='c'?'<path d="M52 36L68 54M68 36L52 54" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"/>':'')));
 $('#l2x').textContent=`The other still says ${n0(v)}, so you know what is hidden.`;
 $('#l2r').textContent=`Can a receiver work out what was sent? Yes, either one alone can. The second copy of ${n0(v)} is no extra news.`};
const d3=()=>{const w=g(),x=Array.from({length:6},(_,t)=>w**t);$('#lwv').textContent=f2(w);
 set('#l3a','0 0 120 84',mk('l3ma',7)+ln('M50 43C14 4 106 4 70 43','l3ma',.5+1.6*w,w?'':'stroke-dasharray="4 3"')+nd(60,57,1,15,11.5,1.6,1.3)+`<text x="84" y="26" font-size="10" font-weight="600" fill="var(--ink)">\u00d7 ${n0(w)}</text>`);
 set('#l3b','0 0 126 30',mk('l3mb',3.4)+x.map((v,t)=>(t?ln(`M${11+21*(t-1)+7.8} 11H${11+21*t-8}`,'l3mb',.8,w?'':'stroke-dasharray="1.5 1.5"'):'')+nd(11+21*t,11,v,7.3,5.2,1.6,.6)+`<text x="${11+21*t}" y="27" font-size="4.8" text-anchor="middle" fill="var(--ink)">${t?'step '+t:'start'}</text>`).join(''));
 $('#l3x').textContent='Can the neuron work out where it started? '+(w===1?'Yes, at any later step. The wire hands it the same value every time.':w===0?'No. The wire carries nothing, so the value is gone after one step.':`Only for a while. After 5 steps ${Math.round(100*x[5])}% is left, and the fainter it gets, the more easily noise drowns it.`)};d1();d2();d3()}

