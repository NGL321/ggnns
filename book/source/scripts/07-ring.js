/* ring */
const RN=24,ringA=s=>Array.from({length:RN},(_,v)=>Array.from({length:RN},(_,u)=>(-4+8*Math.cos((v-u)*2*Math.PI/RN-s))/RN));
{let A=ringA(0),x=Array(RN).fill(0),cue=0,left=8,tm,M,G,sk=0;const pos=x.map((_,k)=>{const a=k/RN*2*Math.PI-Math.PI/2;return[50+42*Math.cos(a),50+42*Math.sin(a)]}),phi=z=>Math.tanh(Math.max(0,z));
const inb=()=>x.map((_,k)=>.2+(left>0?Math.exp(4*(Math.cos((k-cue)*2*Math.PI/RN)-1)):0)),nx=()=>{const b=inb();return mul(A,x).map((z,k)=>phi(z+b[k]))};
const top=()=>x.indexOf(Math.max(...x)),build=()=>{M=mat($('#ringm'),{A})},gr=()=>{const t=top();G=graph($('#ringg'),{A:A.map((r,v)=>r.map((w,u)=>u===t&&v!==t?w:0)),pos,H:100,r:4.6,arrows:false})};
const draw=()=>{const q=Math.max(.6,...x);gr();document.querySelectorAll('#ringg .v').forEach((c,i)=>{c.setAttribute('fill','var(--pos)');c.setAttribute('fill-opacity',op(x[i]<.01?0:x[i],q))});document.querySelectorAll('#ringg [data-e]').forEach(p=>p.setAttribute('opacity',.45));
 const n=nx(),z=v=>v<.01?0:v/q;M.state(x.map(z),n.map(z));M.row(-1);$('#rread').textContent=left>0?'Input on: placing the bump.':sk===0?'Input off. The bump stays where it was put.':`Input off. The bump travels ${sk>0?'clockwise':'counterclockwise'}.`};
const step=()=>{x=nx();if(left>0)left--;draw()},run=on=>{clearInterval(tm);tm=on?setInterval(step,170):0;$('#rplay').textContent=on?'Pause':'Play'};
for(let k=0;k<12;k++){x=nx();if(left>0)left--}build();draw();$('#rplay').onclick=()=>run(!tm);
$('#skew').oninput=e=>{sk=Math.abs(+e.target.value)<.005?0:+e.target.value;$('#skewv').textContent=f2(sk);A=ringA(sk);build();draw()};
$('#ringg').onpointerdown=e=>{const b=$('#ringg').getBoundingClientRect(),X=(e.clientX-b.left)/b.width-.5,Y=(e.clientY-b.top)/b.height-.5;cue=(Math.round((Math.atan2(Y,X)+Math.PI/2)/(2*Math.PI)*RN)+RN)%RN;left=12;x=x.map(()=>0);draw();if(!tm)run(true)};
const io=new IntersectionObserver(es=>{const v=es[0].isIntersecting;if(!v&&tm){run(false);io.was=1}else if(v&&(io.was||io.was===undefined)){run(!matchMedia('(prefers-reduced-motion:reduce)').matches);io.was=0}});io.observe($('#rg'))}

