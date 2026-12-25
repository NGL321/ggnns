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

