{
const $=s=>document.querySelector(s), S=(e,h)=>e.innerHTML=h, f2=v=>(Math.abs(v)<.005?0:v).toFixed(2).replace('-','\u2212'), n0=v=>String(+v.toFixed(2)).replace('-','\u2212');
const col=v=>v>=0?'var(--pos)':'var(--neg)', op=(v,m)=>v?Math.min(1,.12+.88*Math.abs(v)/m):0;
const zeros=(r,c)=>Array.from({length:r},()=>Array(c).fill(0)), mul=(A,x)=>A.map(r=>r.reduce((s,w,j)=>s+w*x[j],0));
const amax=A=>Math.max(1e-9,...A.flat().map(Math.abs)), sum=a=>a.reduce((s,v)=>s+v,0);
document.querySelectorAll('[data-tex]').forEach(e=>{window.katex?katex.render(e.dataset.tex,e,{displayMode:true,throwOnError:false}):e.textContent=e.dataset.tex});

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

/* graph picture */
function graph(el,{A,pos,H=70,r=5,vals,names,bend=0,arrows=true}){
  const m=amax(A),id=el.closest('[id]').id||el.id;el.setAttribute('viewBox',`0 0 100 ${H}`);
  const mk=['pos','neg'].map(k=>`<marker id="${id}${k}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="3.4" markerHeight="3.4" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--${k})"/></marker>`).join('');let e='';
  A.forEach((row,v)=>row.forEach((w,u)=>{if(!w)return;const[x1,y1]=pos[u],[x2,y2]=pos[v];let d;
    if(u===v){const cx=50,cy=H/2,q=Math.hypot(x1-cx,y1-cy)||1,ux=(x1-cx)/q,uy=(y1-cy)/q,k=r*3.2,sx=-uy,sy=ux;d=`M${x1+ux*r*.7+sx*r*.7} ${y1+uy*r*.7+sy*r*.7}C${x1+ux*k+sx*k*.7} ${y1+uy*k+sy*k*.7} ${x1+ux*k-sx*k*.7} ${y1+uy*k-sy*k*.7} ${x1+ux*r*.75-sx*r*.75} ${y1+uy*r*.75-sy*r*.75}`}
    else{const L=Math.hypot(x2-x1,y2-y1),ux=(x2-x1)/L,uy=(y2-y1)/L,mx=(x1+x2)/2-uy*bend,my=(y1+y2)/2+ux*bend,t=(a,b,c,dd)=>{const q=Math.hypot(c-a,dd-b);return[a+(c-a)/q*r,b+(dd-b)/q*r]},p=t(x1,y1,mx,my),z=t(x2,y2,mx,my);d=`M${p}Q${mx} ${my} ${z}`}
    e+=`<path data-e="${v}-${u}" data-u="${u}" d="${d}" stroke="${col(w)}" stroke-width="${.4+1.1*Math.abs(w)/m}" ${arrows?`marker-end="url(#${id}${w>0?'pos':'neg'})"`:''}/>`}));
  S(el,`<defs>${mk}</defs><g fill="none">${e}</g><g>${pos.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--pane)" stroke="var(--ink)" stroke-width=".6"/><circle class="v" cx="${x}" cy="${y}" r="${r-.3}"/>${vals?`<text class="t" x="${x}" y="${y+1.6}" text-anchor="middle" font-size="4.6" font-weight="600" fill="var(--ink)"></text>`:''}${names?`<text x="${x}" y="${y-r-2}" text-anchor="middle" font-size="4.2" fill="var(--ink)">${names[i]}</text>`:''}`).join('')}</g>`);
  const V=[...el.querySelectorAll('.v')],Tx=[...el.querySelectorAll('.t')],P=[...el.querySelectorAll('[data-e]')];
  return{state(x){const q=Math.max(1,...x.map(Math.abs));V.forEach((c,i)=>{c.setAttribute('fill',col(x[i]));c.setAttribute('fill-opacity',op(x[i],q))});Tx.forEach((t,i)=>t.textContent=n0(x[i]));P.forEach(p=>p.setAttribute('opacity',Math.abs(x[p.dataset.u])>.005?1:.3))},
    mark(k){P.forEach(p=>p.setAttribute('opacity',p.dataset.e===k?1:.12))}}}

/* stepping network: x <- phi(Ax+b) */
function net(id){const box=$('#'+id),g=box.querySelector('.g'),m=box.querySelector('.m'),rd=box.querySelector('.read'),pb=box.querySelector('[data-a=play]');let c,G,M,x,t,tm;
  const nx=()=>mul(c.A,x).map((z,i)=>c.phi(z+c.b(t)[i])),draw=()=>{G.state(x);M.state(x,nx());M.row(-1);rd.textContent=c.say(t,x)};
  const stop=()=>{clearInterval(tm);tm=0;pb.textContent='Play'},step=()=>{if(t>=c.T){stop();return}x=nx();t++;draw();if(t>=c.T)stop()},reset=()=>{x=c.x0.slice();t=0;draw()};
  box.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{const a=b.dataset.a;if(a==='play'){if(tm)return stop();if(t>=c.T)reset();tm=setInterval(step,900);pb.textContent='Pause'}else{stop();if(a==='reset'||t>=c.T)reset();else step()}});
  return{load(o){stop();c={phi:Math.tanh,...o};G=graph(g,c);M=mat(m,{...c,onpick(i,j){M.cell(i,j);const w=c.A[i][j];if(w)G.mark(i+'-'+j);else G.state(x);rd.textContent=w?`${c.nm(j)} sends to ${c.nm(i)} with weight ${n0(w)}.`:`${c.nm(j)} has no connection to ${c.nm(i)}.`}});reset()}}}

const relu=z=>Math.max(0,z);
const HA=[[0,0,0,0,0],[0,0,0,0,0],[1,1,0,0,0],[1,-1,0,0,0],[0,0,2,1,0]],HN=['x1','x2','h1','h2','y'];
net('hero').load({A:HA,phi:relu,b:()=>[0,0,0,0,0],x0:[1,2,0,0,0],T:3,vals:1,names:HN,nm:i=>HN[i],div:[[2],[4]],r:7,pos:[[14,20],[14,52],[50,20],[50,52],[86,36]],
  say:t=>['The input is loaded: 1 and 2.','The hidden layer holds 3 and 0. Its second neuron got 1 \u2212 2 = \u22121, and its response (ReLU) cuts anything negative to 0.','The output is 2 \u00d7 3 + 1 \u00d7 0 = 6.','The pulse has left. Nothing flows back, so the network is silent again.'][t]});

/* three kinds of A(x) */
{const F=[[0,1,0,.5],[.8,0,-.6,0],[0,-1,0,.7],[.5,.6,0,0]],K=[['Fixed connections','Nothing moves. This is a network with a linear response.'],['Whole rows switch','The response turns a receiver on or off, which silences or restores its row. MLPs, CNNs and plain RNNs live here: the weights stay fixed.'],['Every entry changes','Attention recomputes each connection from the values at both ends. LSTM gates rescale their connections too.']];
S($('#kinds'),K.map(([a,b],i)=>`<div><svg id="k${i}" role="img" aria-label="${a}"></svg><p><strong>${a}.</strong> ${b}</p></div>`).join(''));
const go=()=>{const s=+$('#att').value,x=[1,s,-.5,.8],z=mul(F,x),at=x.map(a=>{const e=x.map(b=>Math.exp(1.6*a*b)),q=sum(e);return e.map(v=>v/q)});$('#attv').textContent=f2(s);
  [F,F.map((r,i)=>z[i]>0?r:r.map(()=>0)),at].forEach((A,i)=>mat($('#k'+i),{A:i===1&&!A.flat().some(Boolean)?zeros(4,4):A,strips:false}))};$('#att').oninput=go;go()}

/* MLP / RNN */
const RW=[[.6,-.9,0],[.9,.6,.3],[0,.5,-.4]],MW=[[[.9,-.5,.4],[.2,.8,-.7],[-.6,.3,.9]],[[-.4,.9,.6],[.7,-.8,.2],[.5,.4,-.9]],[[.8,.3,-.6],[-.9,.5,.4],[.3,-.7,.8]]];
const stack=W=>{const A=zeros(12,12);W.forEach((B,k)=>B.forEach((r,i)=>r.forEach((w,j)=>A[3*k+3+i][3*k+j]=w)));return A};
const MA=stack(MW),UA=stack([RW,RW,RW]),inp=[1.2,0,-1,.4],lay=[0,1,2,3].flatMap(k=>[0,1,2].map(i=>[11+26*k,13+25*i])),D3=[[3],[6],[9]];
{const ub=[0,1,2,3].flatMap(k=>[inp[k],0,0]),mb=[1.2,-.6,.9,...Array(9).fill(0)],n=net('ax');
let h=[0,0,0],fold=[],u=Array(12).fill(0);for(let k=0;k<4;k++){h=mul(RW,h).map((z,i)=>Math.tanh(z+(i?0:inp[k])));fold.push(...h);u=mul(UA,u).map((z,i)=>Math.tanh(z+ub[i]))}const df=Math.max(...fold.map((v,i)=>Math.abs(v-u[i])));
const O={mlp:{A:MA,b:()=>mb,x0:Array(12).fill(0),T:4,pos:lay,H:76,div:D3,nm:i=>`Layer ${1+(i/3|0)}, neuron ${i%3+1}`,say:t=>['Three different blocks, one per pair of layers. Press Play to send an input down the river.','Layer 1 has its input.','Layer 2 is ready.','Layer 3 is ready.','Layer 4 is ready. Four steps, four layers.'][t]},
 unr:{A:UA,b:()=>ub,x0:Array(12).fill(0),T:4,pos:lay,H:76,div:D3,nm:i=>`Moment ${1+(i/3|0)}, neuron ${i%3+1}`,say:t=>t<4?['The same block three times. Each column of neurons is one moment.','Moment 1 is final.','Moment 2 is final.','Moment 3 is final.'][t]:`All four moments are final. Largest difference from the folded RNN: ${df<1e-12?0:df.toExponential(1)}.`},
 fold:{A:RW,b:t=>[inp[Math.min(t,3)]*(t<4),0,0],x0:[0,0,0],T:4,pos:[[50,16],[78,60],[22,60]],H:80,r:6,bend:7,nm:i=>`Neuron ${i+1}`,say:t=>t?`Moment ${t} of 4. The same three neurons are reused, and the input changes with time.`:'One block, looping onto itself. The river has become an eddy.'}};
$('#axtabs').onclick=e=>{const k=e.target.dataset.t;if(!k)return;document.querySelectorAll('#axtabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===k));n.load(O[k])};n.load(O.mlp)}

/* Hopfield */
const PT=['#####..#....#....#....#..','#...#.#.#...#...#.#.#...#','#....#....#....#....#####'].map(p=>[...p].map(c=>c==='#'?1:-1)),PN=['T','X','L'],HW=zeros(25,25);
PT.forEach(p=>p.forEach((a,i)=>p.forEach((b,j)=>{if(i!==j)HW[i][j]+=a*b/25})));
{let x,E,i,tm,quiet;const en=()=>-.5*sum(mul(HW,x).map((z,k)=>z*x[k])),M=mat($('#hopm'),{A:HW,div:[[5],[10],[15],[20]]}),ps=x=>x.map((_,k)=>{const a=k/25*2*Math.PI-Math.PI/2;return[50+44*Math.cos(a),50+44*Math.sin(a)]}),G=graph($('#hopg'),{A:HW.map((r,v)=>r.map((w,u)=>u<v?w:0)),pos:ps(Array(25).fill(0)),H:100,r:3.4,arrows:false});
const sg=(z,o)=>z>1e-9?1:z<-1e-9?-1:o,ord=Array.from({length:25},(_,k)=>k*7%25);
const draw=(row=-1)=>{S($('#hopimg'),x.map((v,k)=>`<rect data-k="${k}" x="${k%5*20+1}" y="${(k/5|0)*20+1}" width="18" height="18" rx="2" fill="${v>0?'var(--pos)':'var(--bg)'}" stroke="var(--ink)" stroke-width="${k===row?2:.6}" style="cursor:pointer"/>`).join(''));M.state(x,mul(HW,x).map((z,k)=>sg(z,x[k])));M.row(row);G.state(x);document.querySelectorAll('#hopg [data-e]').forEach(p=>p.setAttribute('opacity',row<0?.25:(p.dataset.e.split('-').includes(String(row))?.9:.06)));
  const w=$('#hope').clientWidth||400,h=200,lo=-13.5,hi=2,X=k=>34+k*(w-46)/Math.max(25,E.length-1),Y=e=>12+(hi-e)/(hi-lo)*(h-40);$('#hope').setAttribute('viewBox',`0 0 ${w} ${h}`);S($('#hope'),`<g font-size="13" fill="var(--mute)">${[0,-5,-10].map(e=>`<path d="M34 ${Y(e)}H${w-10}" stroke="var(--soft)"/><text x="28" y="${Y(e)+4}" text-anchor="end">${n0(e)}</text>`).join('')}<text x="${w-10}" y="${h-6}" text-anchor="end">updates</text></g><path d="M${E.map((e,k)=>X(k)+' '+Y(e)).join('L')}" fill="none" stroke="var(--pos)" stroke-width="2.5"/><circle cx="${X(E.length-1)}" cy="${Y(E.at(-1))}" r="4.5" fill="var(--pos)"/>`)};
const say=()=>{const k=PT.findIndex(p=>p.every((v,j)=>v===x[j]));$('#hread').textContent=quiet>=25?(k>=0?`Settled on ${PN[k]}. No neuron wants to change.`:'Settled, but not on a stored picture. This is a false memory.'):`Energy ${f2(en())}. ${PN.map((n,j)=>`Overlap with ${n}: ${f2(sum(PT[j].map((v,q)=>v*x[q]))/25)}`).join('. ')}.`};
const stop=()=>{clearInterval(tm);tm=0;$('#hplay').textContent='Recall'},set=v=>{stop();x=v;E=[en()];i=0;quiet=0;draw();say()},one=()=>{const r=ord[i%25],v=sg(sum(HW[r].map((w,j)=>w*x[j])),x[r]);quiet=v===x[r]?quiet+1:0;x[r]=v;i++;E.push(en());const d=quiet>=25;draw(d?-1:r);say();if(d)stop()};
const noise=(v,n)=>{const s=new Set;while(s.size<n)s.add(Math.random()*25|0);return v.map((a,k)=>s.has(k)?-a:a)};
S($('#hopp'),PN.map((n,k)=>`<button data-k="${k}">Load ${n}</button>`).join(''));$('#hopp').onclick=e=>{const k=e.target.dataset.k;if(k)set(PT[k].slice())};$('#hopimg').onclick=e=>{const k=e.target.dataset.k;if(k){const v=x.slice();v[k]*=-1;set(v)}};
$('#hplay').onclick=()=>{if(tm)return stop();quiet=0;tm=setInterval(one,130);$('#hplay').textContent='Pause'};$('#hstep').onclick=()=>{stop();one()};$('#hnoise').onclick=()=>set(noise(x,5));
set(PT[0].map((v,k)=>[1,8,10,19,24].includes(k)?-v:v));const ro=new ResizeObserver(()=>draw());ro.observe($('#hope'))}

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

/* convolution */
const KS=[[-1,0,1,-1,0,1,-1,0,1],[-1,-1,-1,0,0,0,1,1,1],[1,1,1,1,1,1,1,1,1].map(v=>v/9*3)],KNm=['vertical edges','horizontal edges','blur'];
const conv=(pad,str,ch)=>{const o=[],p=[];const pos=[];for(let i=pad?0:1;i<(pad?6:5);i+=str)pos.push(i);for(let c=0;c<ch;c++)for(const i of pos)for(const j of pos){const r=Array(36).fill(0);for(let a=0;a<3;a++)for(let b=0;b<3;b++){const y=i+a-1,x=j+b-1;if(y>=0&&y<6&&x>=0&&x<6)r[y*6+x]=KS[c][a*3+b]}o.push(r);p.push([i,j,c])}return{A:o,p,n:pos.length}};
const rank=A=>{A=A.map(r=>r.slice());let r=0;for(let c=0;c<A[0].length&&r<A.length;c++){let p=r;for(let i=r;i<A.length;i++)if(Math.abs(A[i][c])>Math.abs(A[p][c]))p=i;if(Math.abs(A[p][c])<1e-9)continue;[A[r],A[p]]=[A[p],A[r]];for(let i=r+1;i<A.length;i++){const f=A[i][c]/A[r][c];for(let k=c;k<A[0].length;k++)A[i][k]-=f*A[r][k]}r++}return r};
{let o={pad:false,str:1,ch:1},im=[...'..##....##....##....##....######....'].map(c=>c==='#'?1:0),C,M,sel=5,tm;im=[0,0,1,1,0,0,0,1,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,1,1,1,1,0];
const draw=()=>{const y=mul(C.A,im),m=Math.max(1,...y.map(Math.abs)),n=C.n,s=8,[pi,pj]=C.p[sel],gap=62,os=Math.min(s,30/n*1.4),mh=n*os+9;
 const H=Math.max(50,o.ch*mh+2);$('#cimg').setAttribute('viewBox',`-1 -8 ${gap+n*os+16} ${H+8}`);
 S($('#cimg'),`<text x="0" y="-2.5" font-size="4" fill="var(--ink)">6 \u00d7 6 image</text>`+im.map((v,k)=>`<rect data-i="${k}" x="${k%6*s}" y="${(k/6|0)*s}" width="${s}" height="${s}" fill="${v?'var(--ink)':'var(--bg)'}" stroke="var(--ink)" stroke-width=".25" style="cursor:pointer"/>`).join('')+`<rect x="${(pj-1)*s}" y="${(pi-1)*s}" width="${3*s}" height="${3*s}" fill="none" stroke="var(--pos)" stroke-width="1.3" pointer-events="none"/>`+
 y.map((v,k)=>{const c=C.p[k][2],q=k-c*n*n;return`<rect data-r="${k}" x="${gap+q%n*os}" y="${c*mh+(q/n|0)*os}" width="${os}" height="${os}" fill="${v?col(v):'var(--bg)'}" fill-opacity="${v?op(v,m):1}" stroke="${k===sel?'var(--pos)':'var(--ink)'}" stroke-width="${k===sel?1.3:.25}" style="cursor:pointer"/>`}).join('')+KNm.slice(0,o.ch).map((t,c)=>`<text x="${gap}" y="${c*mh-2.5}" font-size="4" fill="var(--ink)">${t}</text>`).join('')+(()=>{const c=C.p[sel][2],q=sel-c*n*n;return`<rect x="${gap+q%n*os}" y="${c*mh+(q/n|0)*os}" width="${os}" height="${os}" fill="none" stroke="var(--pos)" stroke-width="1.3" pointer-events="none"/>`})());
 M.state(im,y.map(v=>v/m));M.row(sel)};
const build=()=>{C=conv(o.pad,o.str,o.ch);sel=Math.min(sel,C.A.length-1);const pick=i=>{stop();sel=i;draw()};M=mat($('#cm'),{A:C.A,div:Array.from({length:o.ch-1},(_,k)=>[(k+1)*C.n*C.n,1]),onpick:pick,maxH:1.3});draw();const R=C.A.length,k=rank(C.A);
 $('#cread').textContent=k===36?`No. All 36 directions of the image survive${R>36?', spread over more outputs than there were inputs':''}. The image could be recovered exactly from this layer's linear output.`:(R>36?`More numbers come out than went in, yet ${36-k} of the image's 36 directions are still lost.`:`Yes, with these settings. ${36-k} of the image's 36 directions are lost.`);
 S($('#cbars'),[['Numbers in',36],['Numbers out',R],['Directions kept (rank)',k],['Weights stored',9*o.ch]].map(([a,v])=>`<div class="br"><b>${a}</b><span><i style="width:${v/108*82}%"></i>${v}</span></div>`).join(''))};
const stop=()=>{clearInterval(tm);tm=0;$('#cslide').textContent='Slide'};
$('#cimg').onclick=e=>{const d=e.target.dataset;if(d.i){im[d.i]=1-im[d.i];draw()}else if(d.r){stop();sel=+d.r;draw()}};
$('#cctl').onclick=e=>{const k=e.target.dataset.o;if(!k)return;if(k==='pad')o.pad=!o.pad;if(k==='str')o.str=3-o.str;if(k==='ch')o.ch=o.ch%3+1;if(k==='ch')e.target.textContent='Filters: '+o.ch;else e.target.setAttribute('aria-pressed',k==='pad'?o.pad:o.str===2);build()};
$('#cslide').onclick=()=>{if(tm)return stop();tm=setInterval(()=>{sel=(sel+1)%C.A.length;draw()},260);$('#cslide').textContent='Pause'};build()}

/* family */
{const c=conv(false,1,1).A,CA=zeros(52,52);c.forEach((r,i)=>r.forEach((w,j)=>CA[36+i][j]=w));const z=n=>Array(n).fill([0,0]);
const L=[['MLP',MA,D3,'Different blocks below the diagonal','Answers once, then falls silent',27,'block weights',z(12)],['RNN, unrolled',UA,D3,'One block, repeated down the diagonal','Answers once per moment',9,'weights',z(12)],['RNN, folded',RW,[],'A loop','Spirals: activity turns as it grows or fades',9,'weights',[[.641,.864],[.641,-.864],[-.482,0]]],['Convolution',CA,[[36]],'One short pattern, repeated in stripes','Finds the same feature anywhere',9,'weights',z(52)],['Hopfield',HW,[],'Mirror image of itself','Settles into a stored state',75,'picture pixels',[...Array(22).fill([-.12,0]),[.738,0],[.902,0],[1,0]]],['Ring attractor',ringA(0),[],'Mirror image, each row a shifted copy','Holds a position, or carries it around',2,'numbers, plus the size',[[-4,0],[4,0],[4,0],...z(21)]]];
S($('#fam'),L.map((l,i)=>`<div><svg id="f${i}" role="img" aria-label="${l[0]} matrix"></svg><div><h3>${l[0]}</h3><p>${l[3]}. <strong>${l[4]}.</strong></p><p style="color:var(--mute)">Stored: ${l[5]} ${l[6]}. Full matrix: ${(l[1].length**2).toLocaleString('en-US')} entries.</p></div><svg id="s${i}" role="img" aria-label="${l[0]} eigenvalues"></svg></div>`).join(''));
L.forEach((l,i)=>{mat($('#f'+i),{A:l[1],div:l[2],strips:false});const R=Math.max(1.35,...l[7].map(([a,b])=>Math.hypot(a,b)*1.2)),k=48/R,s=$('#s'+i),q={};l[7].forEach(p=>q[p]=(q[p]||0)+1);s.setAttribute('viewBox','0 0 100 100');S(s,`<path d="M2 50H98M50 2V98" stroke="var(--mute)" stroke-width=".7"/><circle cx="50" cy="50" r="${k}" fill="none" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>`+Object.entries(q).map(([p,n])=>{const[a,b]=p.split(',').map(Number),r=3.5+Math.sqrt(n)*.8;return`<circle cx="${50+a*k}" cy="${50-b*k}" r="${r}" fill="var(--pos)"/>${n>1?`<text x="${50+a*k+(a>2?-14:r+2)}" y="${50-b*k-r-2}" font-size="10" fill="var(--ink)">\u00d7${n}</text>`:''}`}).join(''))})}
/* redraws */
const eye=n=>zeros(n,n).map((r,i)=>r.map((_,j)=>+(i===j))),mm=(A,B)=>A.map(r=>B[0].map((_,j)=>sum(r.map((v,k)=>v*B[k][j])))),tp=A=>A[0].map((_,j)=>A.map(r=>r[j]));
const loops=A=>{let n=0;const go=(s,v,seen)=>A.forEach((r,w)=>{if(Math.abs(r[v])<1e-9||w<s)return;if(w===s)n++;else if(!seen.has(w))go(s,w,new Set([...seen,w]))});A.forEach((_,s)=>go(s,s,new Set([s])));return n};
{const K=6,ca=Math.cos,sa=Math.sin,Q=mm([[ca(.6),-sa(.6),0],[sa(.6),ca(.6),0],[0,0,1]],[[1,0,0],[0,ca(.5),-sa(.5)],[0,sa(.5),ca(.5)]]),PM=[[0,0,1],[1,0,0],[0,1,0]],FL=[[1,0,0],[0,-1,0],[0,0,1]],b0=[1,0,0],c0=[0,0,1],EIG='0.64 \u00b1 0.86i, \u22120.48';
const U=zeros(18,18);for(let k=0;k<5;k++)RW.forEach((r,i)=>r.forEach((w,j)=>U[3*k+3+i][3*k+j]=w));
const sim=S=>({A:mm(mm(S,RW),tp(S)),b:mul(S,b0),c:mul(S,c0)}); /* S is orthogonal in every case, so its inverse is its transpose */
const V=[{...sim(PM),e:EIG,id:i=>PM[i].indexOf(1),t:'The same neurons, listed in another order.'},{...sim(FL),e:EIG,id:i=>i,t:'The second neuron now reports the negative of its value, and its wires are flipped to match.'},{...sim(Q),e:EIG,id:()=>'',t:'Each new neuron is a blend of the old ones.'},{A:U,b:[...b0,...Array(15).fill(0)],e:'0, eighteen times',id:i=>i%3,un:1,t:'Six moments, each with its own copy of the neurons.'}];
const echo=(v,f)=>{let x=v.b.map(f);const o=[];for(let k=0;k<K;k++){o.push(v.un?x[3*k+2]:sum(x.map((a,i)=>a*v.c[i])));if(k<K-1)x=mul(v.A,x).map(f)}return o},O={A:RW,b:b0,c:c0},E0=echo(O,Math.tanh),L0=echo(O,z=>z),same=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<1e-9);
const tree=(el,A,root,id)=>{let h='',x=0;const Y=[12,46,80],go=(v,d)=>{const ch=d<2?A[v].map((w,u)=>[w,u]).filter(q=>Math.abs(q[0])>1e-9).sort((a,b)=>id(a[1])-id(b[1])).map(([w,u])=>[w,go(u,d+1)]):[];const px=ch.length?sum(ch.map(c=>c[1]))/ch.length:(x+=13)-6;ch.forEach(([w,cx])=>h=`<path d="M${cx} ${Y[d+1]}L${px} ${Y[d]}" stroke="${col(w)}" stroke-width="${.8+2.2*Math.abs(w)}"/>`+h);h+=`<circle cx="${px}" cy="${Y[d]}" r="6" fill="var(--pane)" stroke="var(--ink)" stroke-width=".8"/>`+(id(v)===''?'':`<text x="${px}" y="${Y[d]+2.6}" font-size="7.5" font-weight="600" text-anchor="middle" fill="var(--ink)">${id(v)+1}</text>`);return px};go(root,0);const W=Math.max(80,x+2);el.setAttribute('viewBox',`${(x-W)/2} 0 ${W} 92`);S(el,h)};
let cur=3;const draw=()=>{const v=V[cur],e=echo(v,Math.tanh),l=echo(v,z=>z),nz=A=>A.flat().filter(w=>Math.abs(w)>1e-9).length;
 mat($('#rd0'),{A:RW,strips:false});mat($('#rd1'),{A:v.A,strips:false,div:v.un?[3,6,9,12,15].map(d=>[d]):[]});$('#rdc').textContent=v.t;
 const R=[['Connections',nz(RW),nz(v.A)],['Directed loops',loops(RW),loops(v.A)],['Eigenvalues',EIG,v.e],['Echo, straight-line response',0,same(l,L0)?'same':'different',same(l,L0)],['Echo, tanh response',0,same(e,E0)?'same':'different',same(e,E0)]];
 S($('#rdtab'),'<thead><tr><th>Measurement</th><th>Original</th><th>Redrawn</th><th>Survives?</th></tr></thead><tbody>'+R.map(([n,a,b,k])=>{const ok=k??(a===b);return`<tr><td>${n}</td><td>${a||'\u2013'}</td><td>${b}</td><td><strong style="color:var(--${ok?'neg':'pos'})">${ok?'Yes':'No'}</strong></td></tr>`}).join('')+'</tbody>');
 const w=$('#rde').clientWidth||400,h=190,Yy=q=>90-q*220,X=k=>w/K*(k+.5);$('#rde').setAttribute('viewBox',`0 0 ${w} ${h}`);S($('#rde'),`<path d="M0 90H${w}" stroke="var(--ink)"/>`+E0.map((q,k)=>`<rect x="${X(k)-w/K*.32}" width="${w/K*.64}" y="${Math.min(90,Yy(q))}" height="${Math.abs(q*220)}" fill="var(--neg)" opacity=".55"/><circle cx="${X(k)}" cy="${Yy(e[k])}" r="6" fill="var(--pos)" stroke="var(--pane)" stroke-width="1.5"/><text x="${X(k)}" y="${h-6}" font-size="13" text-anchor="middle" fill="var(--mute)">${k?k:'tap'}</text>`).join(''));
 tree($('#tr0'),RW,2,i=>i);tree($('#tr1'),v.A,v.un?17:cur===0?PM.findIndex(r=>r[2]===1):2,v.id);
 document.querySelectorAll('#rdt button').forEach((b,i)=>b.setAttribute('aria-pressed',i===cur))};
$('#rdt').onclick=e=>{const r=e.target.dataset.r;if(r){cur=+r;draw()}};const ro2=new ResizeObserver(draw);ro2.observe($('#rde'))}

/* attention */
const ST={},sig=z=>1/(1+Math.exp(-z));
{const T0=[10,40,75,170,200,250].map(d=>d*Math.PI/180),NM='ABCDEF';let th=T0.slice(),t=0,fz=null,film=[],tm;
const soft=th=>th.map(a=>{const e=th.map(b=>Math.exp(5*Math.cos(a-b))),q=sum(e);return e.map(v=>v/q)}),now=()=>fz||soft(th);
const draw=()=>{const A=now(),p=th.map(a=>[50+40*Math.cos(a),50+40*Math.sin(a)]);let e='';A.forEach((r,v)=>r.forEach((w,u)=>{if(u!==v&&w>.02)e+=`<path d="M${p[u]}Q${(p[u][0]+p[v][0])/2*.75+12.5} ${(p[u][1]+p[v][1])/2*.75+12.5} ${p[v]}" stroke="var(--pos)" stroke-width="${.4+5*w}" opacity="${Math.min(.85,.15+w)}"/>`}));
 $('#atg').setAttribute('viewBox','0 0 100 100');S($('#atg'),`<circle cx="50" cy="50" r="40" fill="none" stroke="var(--mute)" stroke-width=".4"/><g fill="none">${e}</g>`+p.map(([x,y],i)=>`<path d="M50 50L${50+(x-50)*.86} ${50+(y-50)*.86}" stroke="var(--ink)" stroke-width=".7"/><circle cx="${x}" cy="${y}" r="5.4" fill="var(--pane)" stroke="var(--ink)" stroke-width=".8"/><text x="${x}" y="${y+1.8}" font-size="5" font-weight="600" text-anchor="middle" fill="var(--ink)">${NM[i]}</text>`).join(''));
 mat($('#atm'),{A,names:[...NM],strips:false});S($('#film'),Array.from({length:8},(_,k)=>`<div><svg id="fl${k}" role="img" aria-label="Matrix used at step ${k+1}"></svg>step ${k+1}</div>`).join(''));
 for(let k=0;k<8;k++){const s=$('#fl'+k);if(film[k])mat(s,{A:film[k],strips:false});else{s.setAttribute('viewBox','0 0 61 61');S(s,'<rect x=".5" y=".5" width="60" height="60" fill="none" stroke="var(--mute)" stroke-dasharray="3 3"/>')}}
 const ch=film.length>1?Math.max(...film.at(-1).flatMap((r,i)=>r.map((w,j)=>Math.abs(w-film[0][i][j])))):0;$('#atx').textContent=t===0?'Drag a token around the circle, or press Play.':fz?`Step ${t}. Connections frozen: every matrix below is the same.`:`Step ${t}. The largest change in any one connection since step 1 is ${f2(ch)}.`;ST.th=th};
const stop=()=>{clearInterval(tm);tm=0;$('#atp').textContent='Play'},zero=()=>{t=0;film=[];if(fz)fz=soft(th)},step=()=>{if(t>=8)return stop();const A=now();film.push(A);th=th.map((a,i)=>{const x=Math.cos(a)+sum(A[i].map((w,j)=>w*Math.cos(th[j]))),y=Math.sin(a)+sum(A[i].map((w,j)=>w*Math.sin(th[j])));return Math.atan2(y,x)});t++;draw();if(t>=8)stop()};
$('#atp').onclick=()=>{if(tm)return stop();if(t>=8){th=T0.slice();zero();draw()}tm=setInterval(step,750);$('#atp').textContent='Pause'};$('#ats').onclick=()=>{stop();step()};$('#atr').onclick=()=>{stop();th=T0.slice();zero();draw()};
$('#atf').onclick=()=>{stop();th=T0.slice();fz=fz?null:soft(th);zero();$('#atf').setAttribute('aria-pressed',!!fz);draw()};
let g=-1;const ang=e=>{const b=$('#atg').getBoundingClientRect();return Math.atan2((e.clientY-b.top)/b.height-.5,(e.clientX-b.left)/b.width-.5)},df=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
$('#atg').onpointerdown=e=>{const b=$('#atg').getBoundingClientRect(),r=Math.hypot((e.clientX-b.left)/b.width-.5,(e.clientY-b.top)/b.height-.5);if(r<.25)return;const a=ang(e);g=th.reduce((m,q,i)=>df(q,a)<df(th[m],a)?i:m,0);if(df(th[g],a)>.35){g=-1;return}stop();$('#atg').setPointerCapture(e.pointerId)};
$('#atg').onpointermove=e=>{if(g<0)return;th[g]=ang(e);zero();draw()};$('#atg').onpointerup=$('#atg').onpointercancel=()=>g=-1;ST.setTh=v=>{th=v;zero();draw()};draw()}

/* LSTM thread */
{const N=12,v=[.3,.9,-.5,.6,-.4,.7,-.8,.2,-.9,.5,-.3,.6],LB=['','in','wipe'];let k=[0,1,0,0,0,0,0,2,1,0,0,0];
const draw=()=>{const f=k.map(q=>sig(q?-6:6)),i=k.map(q=>sig(q===1?6:-6)),c=[],h=[];for(let t=0;t<N;t++){c.push(f[t]*(t?c[t-1]:0)+i[t]*v[t]);h.push(Math.tanh(.8*(t?h[t-1]:0)+v[t]))}
 const A=zeros(N,N),B=zeros(N,N);for(let t=1;t<N;t++){A[t][t-1]=f[t];B[t][t-1]=.8}
 const all=M=>{let P=eye(N),T=eye(N);for(let q=1;q<N;q++){P=mm(P,M);T=T.map((r,a)=>r.map((x,b)=>x+P[a][b]))}return T},LA=all(A).map(r=>r.map((x,s)=>x*i[s])).map(r=>r.map(x=>x<.01?0:x)),RA=all(B);
 const X=t=>t*22+11,nd=(t,y,q)=>`<circle cx="${X(t)}" cy="${y}" r="7" fill="var(--pane)" stroke="var(--ink)" stroke-width=".9"/><circle cx="${X(t)}" cy="${y}" r="6.6" fill="${col(q)}" fill-opacity="${op(Math.abs(q)<.01?0:q,1)}"/>`;
 $('#ls').setAttribute('viewBox',`0 0 ${N*22} 152`);S($('#ls'),v.map((q,t)=>`<g data-t="${t}" style="cursor:pointer"><rect x="${t*22+.5}" y="0" width="21" height="138" fill="var(--soft)" opacity="${k[t]?.75:0}"/>`+
  `<path d="M${X(t)} 62V35" stroke="${col(q)}" stroke-width="${.6+5*i[t]}" opacity="${.3+.7*i[t]}"/><path d="M${X(t)} 83V115" stroke="${col(q)}" stroke-width="3"/>`+(t?`<path d="M${X(t)-15} 26h8" stroke="var(--ink)" stroke-width="${.4+6*f[t]}" ${f[t]<.1?'stroke-dasharray="1.5 2"':''}/><path d="M${X(t)-15} 123h8" stroke="var(--ink)" stroke-width="4.8" opacity=".6"/>`:'')+nd(t,26,c[t])+nd(t,72,q)+nd(t,123,h[t])+`<text x="${X(t)}" y="52" font-size="9" font-weight="600" text-anchor="middle" fill="var(--ink)" stroke="var(--bg)" stroke-width="2.4" paint-order="stroke">${k[t]?LB[k[t]]:''}</text></g>`).join('')+`<g font-size="9" fill="var(--ink)" font-weight="600"><text x="2" y="9">LSTM memory</text><text x="2" y="148">Plain RNN memory</text></g>`);
 const last=k.lastIndexOf(1),wp=k.lastIndexOf(2);$('#lsx').textContent=last<0||wp>last?'By the end the LSTM holds nothing.':`At the end the LSTM holds ${f2(c[N-1])}. It let in ${f2(v[last])} at moment ${last+1} and ignored everything since. The plain RNN holds ${f2(h[N-1])}, a blend dominated by the latest arrivals.`;
 S($('#lsm'),[['LSTM, one step','The thread. The strength of each link is set by that moment\u2019s gate.'],['LSTM, all paths','How much of each earlier moment (column) is still in memory now (row). Read across a row to see what is remembered.'],['Plain RNN, all paths','The same table with every link fixed at 0.8, before the tanh. Everything fades alike.']].map(([a,b],q)=>`<div><svg id="lm${q}" role="img" aria-label="${a}"></svg><p><strong>${a}.</strong> ${b}</p></div>`).join(''));
 [A.map(r=>r.map(x=>x<.01?0:x)),LA,RA].forEach((M,q)=>mat($('#lm'+q),{A:M,strips:false}));ST.k=k};
$('#ls').onclick=e=>{const t=e.target.closest('[data-t]')?.dataset.t;if(t!=null){k[t]=(k[t]+1)%3;draw()}};ST.setK=q=>{k=q;draw()};draw()}

/* modules */
{const n=16,I=eye(n),Z=zeros(n,n),d=(v,u)=>(v-u)*2*Math.PI/n,mk=f=>Z.map((r,v)=>r.map((_,u)=>f(v,u))),Rg=mk((v,u)=>(-4+8*Math.cos(d(v,u)))/n),sh=s=>mk((v,u)=>.2*Math.exp(3*(Math.cos(d(v,u)-s*2*Math.PI/n)-1))),NM=['Cue','Memory','Left','Right'],BL={'1-0':I,'1-1':Rg,'1-2':sh(-2),'1-3':sh(2),'2-1':I,'3-1':I},ME={'1-0':1,'1-1':1,'1-2':1,'1-3':1,'2-1':1,'3-1':1};
let cut=new Set,zoom=1,turn=0,x=Array(64).fill(0),cue=4,left=8,tm,A,M;const phi=z=>Math.tanh(Math.max(0,z));
const C=[[50,15,11],[50,56,19],[15,88,11],[85,88,11]],pos=C.flatMap(([cx,cy,r])=>Array.from({length:n},(_,k)=>{const a=k/n*2*Math.PI-Math.PI/2;return[cx+r*Math.cos(a),cy+r*Math.sin(a)]}));
const build=()=>{A=zeros(64,64);Object.entries(BL).forEach(([k,B])=>{if(cut.has(k))return;const[a,b]=k.split('-').map(Number);B.forEach((r,i)=>r.forEach((w,j)=>A[a*n+i][b*n+j]=w))});
 const sm=zoom?A:zeros(4,4).map((r,a)=>r.map((_,b)=>BL[a+'-'+b]&&!cut.has(a+'-'+b)?1:0));
 /* color each block on its own scale so faint cables stay visible */
 const show=zoom?A.map((r,i)=>r.map((w,j)=>{const B=BL[(i/n|0)+'-'+(j/n|0)];return w?w/amax(B):0})):sm;M=mat($('#nem'),{A:show,div:zoom?[[16],[32],[48]]:[[1],[2],[3]],onpick:null,strips:!!zoom});
 const u=zoom?n:1,V=$('#nem').viewBox.baseVal,T=zoom?14:0,g=document.createElementNS('http://www.w3.org/2000/svg','g');S(g,Object.keys(BL).map(k=>{const[a,b]=k.split('-').map(Number),q=10*u;return`<rect data-b="${k}" x="${b*q}" y="${T+a*q}" width="${q}" height="${q}" fill="${cut.has(k)?'var(--soft)':'transparent'}" stroke="var(--ink)" stroke-width="${zoom?2:.4}" ${cut.has(k)?`stroke-dasharray="${zoom?'8 6':'1.4 1'}"`:''} style="cursor:pointer"/>`+(zoom?'':`<text x="${b*q+5}" y="${a*q+5.8}" font-size="2" text-anchor="middle" fill="var(--ink)" pointer-events="none">${cut.has(k)?'cut':['copy','ring','shift \u2212','shift +','copy','copy'][Object.keys(BL).indexOf(k)]}</text>`)}).join(''));$('#nem').append(g);
 const ln=(k,p,lx,ly)=>`<path d="${p}" stroke="var(--ink)" stroke-width="${cut.has(k)?.5:1.3}" ${cut.has(k)?'stroke-dasharray="1.5 1.8"':'marker-end="url(#nea)"'} opacity="${cut.has(k)?.5:.85}"/>`;
 $('#neg').setAttribute('viewBox','0 0 100 104');S($('#neg'),`<defs><marker id="nea" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="3.6" markerHeight="3.6" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--ink)"/></marker></defs><g fill="none">${ln('1-0','M50 28.5V34.5')}${ln('2-1','M33 67L23.5 76.5')}${ln('1-2','M28 80L37 71.5')}${ln('3-1','M67 67L76.5 76.5')}${ln('1-3','M72 80L63 71.5')}</g>`+
  (zoom?`<g fill="none">${!cut.has('1-1')?Array.from({length:n},(_,k)=>Array.from({length:n},(_,j)=>j>k?`<path d="M${pos[n+k]}L${pos[n+j]}" stroke="${col(Rg[k][j])}" stroke-width=".25" opacity=".45"/>`:'').join('')).join(''):''}</g>`+pos.map(([a,b],i)=>`<circle cx="${a}" cy="${b}" r="${i>=n&&i<2*n?2.9:1.8}" fill="var(--pane)" stroke="var(--ink)" stroke-width=".35"/><circle class="nv" cx="${a}" cy="${b}" r="${i>=n&&i<2*n?2.75:1.65}" fill="var(--pos)" fill-opacity="0"/>`).join('')+[[50,56,cut.has('1-1')?'cut':'']].map(([a,b,s])=>s?`<text x="${a}" y="${b+1}" font-size="4" text-anchor="middle" fill="var(--ink)">loop cut</text>`:'').join('')
   :C.map(([a,b,r],i)=>`<circle cx="${a}" cy="${b}" r="${r+1}" fill="var(--pane)" stroke="var(--ink)" stroke-width=".8"/><circle class="nb" cx="${a}" cy="${b}" r="${r+.6}" fill="var(--pos)" fill-opacity="0"/>`).join(''))+`<g font-size="4.2" font-weight="600" fill="var(--ink)" text-anchor="middle"><text x="50" y="16.4">Cue</text>${zoom?'':'<text x="50" y="57.4">Memory</text>'}<text x="15" y="89.4">Left</text><text x="85" y="89.4">Right</text></g>`+(zoom?'<text x="74" y="50" font-size="4.2" font-weight="600" fill="var(--ink)">Memory</text>':''))};
const inb=()=>x.map((_,q)=>{const m=q/n|0,k=q%n;return m===0?(left>0?Math.exp(4*(Math.cos(d(k,cue))-1)):0):m===1?.2:m===2?(turn<0?0:-.8):(turn>0?0:-.8)}),nx=()=>{const b=inb();return mul(A,x).map((z,q)=>phi(z+b[q]))};
const draw=()=>{const z=v=>v<.01?0:Math.min(1,v/.9);if(zoom){document.querySelectorAll('#neg .nv').forEach((c,i)=>c.setAttribute('fill-opacity',z(x[i])));M.state(x.map(z),nx().map(z))}else document.querySelectorAll('#neg .nb').forEach((c,m)=>c.setAttribute('fill-opacity',.75*z(Math.max(...x.slice(m*n,m*n+n)))));
 const r=x.slice(n,2*n),on=Math.max(...r)>.05,hump=on&&Math.max(...r)-Math.min(...r)>.1,side=turn<0?'2':'3',nmS=turn<0?'left':'right',ok=!cut.has(side+'-1')&&!cut.has('1-'+side);
 $('#nex').textContent=left>0?'Cue on: placing the bump.':!hump?'The memory is gone: no bump on the ring.'+(cut.has('1-1')?' Without its own loop, the ring can\u2019t hold one.':''):!turn?'Holding. Both shifters are silent, and the bump stays put.':ok?`The ${nmS} shifter is awake and pushes the bump around.`:`The ${nmS} shifter is told to push, but its cable is cut. The bump stays put.`};
const step=()=>{x=nx();if(left>0)left--;draw()},run=on=>{clearInterval(tm);tm=on?setInterval(step,110):0};
$('#nz').onclick=e=>{const q=e.target.dataset.z;if(q==null)return;zoom=+q;document.querySelectorAll('#nz button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.z===q));build();draw()};
$('#nt').onclick=e=>{const q=e.target.dataset.d;if(e.target.id==='nfix'){cut.clear();x.fill(0);left=8;build();draw();return}if(q==null)return;turn=+q;document.querySelectorAll('#nt [data-d]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===q));draw()};
$('#nem').addEventListener('click',e=>{const k=e.target.dataset.b;if(!k)return;cut.has(k)?cut.delete(k):cut.add(k);build();draw()});
$('#neg').onclick=e=>{const b=$('#neg').getBoundingClientRect(),X=(e.clientX-b.left)/b.width*100-50,Y=(e.clientY-b.top)/b.height*104-56;if(Math.hypot(X,Y)>25)return;cue=(Math.round((Math.atan2(Y,X)+Math.PI/2)/(2*Math.PI)*n)+n)%n;left=8;x.fill(0);draw()};
build();for(let k=0;k<12;k++){x=nx();if(left>0)left--}draw();
const io2=new IntersectionObserver(es=>run(es[0].isIntersecting));io2.observe($('#ne'))}

const H=window.claude?.hot,ids=['att','skew'];H?.snapshot?.(()=>({...Object.fromEntries(ids.map(i=>[i,$('#'+i).value])),th:ST.th,k:ST.k}));const back=d=>{ids.forEach(i=>{if(d?.[i]!=null&&d[i]!==$('#'+i).value){$('#'+i).value=d[i];$('#'+i).dispatchEvent(new Event('input'))}});if(d?.th)ST.setTh(d.th);if(d?.k)ST.setK(d.k)};H?.ready?H.ready(back):back(H?.data);
}
