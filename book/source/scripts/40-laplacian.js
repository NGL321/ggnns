/* laplacian */
{const A=[[0,1,1],[1,0,0],[0,1,0]],e=.25,k=RG('lpk',()=>draw()),P=m=>{const d=[0,1,2].map(i=>m==='row'?sum(A[i]):sum(A.map(r=>r[i])));return A.map((r,i)=>r.map((w,j)=>(i===j?1-e*d[i]:0)+e*w))};let m='row',g,M;
const build=()=>{const B=P(m);g=graph($('#lpg'),{A:B,pos:[[50,29],[80,67],[20,67]],r:8,H:92,vals:1,bend:3});M=mat($('#lpm'),{A:B,vals:1,names:['1','2','3']});press('#lpb','m',m)};
const draw=()=>{const B=P(m);let x=[3,1,-2];for(let i=0;i<k();i++)x=mul(B,x);$('#lpv').textContent=k();g.state(x);M.state(x,mul(B,x));document.querySelectorAll("#lpm text").forEach(t=>t.setAttribute("font-size",3.5));
$('#lpx').textContent=`${k()?`After ${k()} ${k()===1?'step':'steps'}`:'At the start'} the neurons hold ${x.map(f2).join(', ')}, a total of ${f2(sum(x))}. `+(m==='row'?'Every row of this matrix adds up to 1, so each neuron moves to an average of itself and its senders. They end in agreement, at 0.75.':'Every column adds up to 1, so whatever one neuron gives up, others receive. They don\u2019t agree in the end, but the total stays 2.')};
ST.setLm=v=>{ST.lm=m=v;build();draw()};$('#lpb').onclick=ev=>{const v=ev.target.dataset.m;if(v)ST.setLm(v)};ST.setLm('row')}
