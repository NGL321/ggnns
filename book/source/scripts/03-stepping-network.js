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

