/* shown and hidden */
{const g=RG('aw',()=>draw()),draw=()=>{const w=g(),s=w*w,X=10,W=180;$('#awv').textContent=f2(w);
 set('#ag','0 0 200 96',mk('agm',6)+[[30,'outside','var(--pane)'],[100,'boundary','var(--blk)'],[170,'inside','var(--soft)']].map(([x,t,c],i)=>(i?wire([x-70,20],[x,20],11,'agm',.5+2*w,w?'':'stroke-dasharray="4 3"'):'')+nd(x,20,11,{fill:c})+lab(x,43,t,8)).join('')
 +`<rect x="${X}" y="56" width="${W}" height="18" fill="var(--soft)"/><rect x="${X}" y="56" width="${W*s}" height="18" fill="var(--blk)"/><rect x="${X}" y="56" width="${W}" height="18" fill="none" stroke="var(--ink)" stroke-width="1"/>`+lab(X,86,`shown ${Math.round(100*s)}%`,8,'start')+lab(X+W,86,`hidden ${Math.round(100*(1-s))}%`,8,'end'));
 $('#ax2').textContent=w===0?'Nothing is shown. The two sides aren\u2019t connected at all.':w===1?'Nothing is hidden. The inside only repeats its boundary, so it isn\u2019t a separate block.':'Some is shown and some is hidden. The blocks are bound, and they are still two.'};draw()}

