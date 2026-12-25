/* three kinds of A(x) */
{const F=[[0,1,0,.5],[.8,0,-.6,0],[0,-1,0,.7],[.5,.6,0,0]],K=[['Fixed connections','Nothing moves. This is a network with a linear response.'],['Whole rows switch','The response turns a receiver on or off, which silences or restores its row. MLPs, CNNs and plain RNNs live here: the weights stay fixed.'],['Every entry changes','Attention recomputes each connection from the values at both ends. LSTM gates rescale their connections too.']];
S($('#kinds'),K.map(([a,b],i)=>`<div><svg id="k${i}" role="img" aria-label="${a}"></svg><p><strong>${a}.</strong> ${b}</p></div>`).join(''));
const go=()=>{const s=+$('#att').value,x=[1,s,-.5,.8],z=mul(F,x),at=x.map(a=>{const e=x.map(b=>Math.exp(1.6*a*b)),q=sum(e);return e.map(v=>v/q)});$('#attv').textContent=f2(s);
  [F,F.map((r,i)=>z[i]>0?r:r.map(()=>0)),at].forEach((A,i)=>mat($('#k'+i),{A:i===1&&!A.flat().some(Boolean)?zeros(4,4):A,strips:false}))};$('#att').oninput=go;go()}

