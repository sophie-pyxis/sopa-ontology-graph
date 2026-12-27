// Renderers: every figure on this site is drawn here from a small spec.
const NS='http://www.w3.org/2000/svg';
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
const tx=(p,x,y,s,a)=>{const t=el('text',Object.assign({x:x,y:y},a||{}),p);t.textContent=s;return t};
const ico=(p,id,x,y,sz,c)=>el('use',{href:'#i-'+id,x:x,y:y,width:sz,height:sz,style:'color:'+c},p);
const wrap=(s,n)=>{const o=[];let l='';for(const w of String(s).split(' ')){if(l&&(l+' '+w).length>n){o.push(l);l=w}else l=l?l+' '+w:w}if(l)o.push(l);return o};
const KIND={person:['#3d2738','#F472B6','person'],source:['#262c46','#818CF8','db'],job:['#173646','#38BDF8','gear'],tbl:['#353b41','#CBD5E1','layers'],out:['#1f3533','#5EEAD4','check'],ctl:['#324028','#BEF264','flag'],mail:['#2c2642','#A78BFA','people']};

function frame(id,W,H,title,sub){const host=document.getElementById(id);if(!host)return null;
 const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':title,'font-size':13,style:`min-width:${Math.min(W,760)}px;max-width:${W+140}px`},host);
 const d=el('defs',{},svg);const m=el('marker',{id:id+'m',viewBox:'0 0 10 10',refX:9.6,refY:5,markerWidth:10,markerHeight:10,markerUnits:'userSpaceOnUse',orient:'auto-start-reverse'},d);
 el('path',{d:'M0 1.2L10 5L0 8.8L2.6 5Z',fill:'#a9bdd3'},m);
 tx(svg,24,26,title,{'font-size':16,'font-weight':650,fill:'#e6edf3'});tx(svg,24,45,sub,{'font-size':12.5,fill:'#b3c1d1'});return svg}
function pulse(svg,dd,c,beg){const p=el('path',{d:dd,fill:'none',stroke:'none'},svg);let len=120;try{len=p.getTotalLength()}catch(e){}p.remove();if(len<30)return;
 const ci=el('circle',{r:3.8,class:'pulse',fill:c||'#a9bdd3'},svg);el('animateMotion',{path:dd,dur:Math.max(2.2,len/70).toFixed(1)+'s',begin:'-'+(beg||0).toFixed(2)+'s',repeatCount:'indefinite'},ci)}
function keyline(svg,W,H,key){el('line',{x1:24,y1:H-52,x2:W-24,y2:H-52,stroke:'#5a6b82','stroke-opacity':.6},svg);
 (key||[]).forEach((t,i)=>{const k=tx(svg,24,H-34+i*17,'',{'font-size':12,fill:'#9aa8ba'});const b=el('tspan',{'font-weight':700,fill:'#b3c1d1'},k);b.textContent=t[0]+' ';k.appendChild(document.createTextNode(t[1]))})}

// Vertical flow: boxes top to bottom, optional dashed frames.
function draw(id,W,H,title,sub,groups,nodes,edges,key){const svg=frame(id,W,H,title,sub);if(!svg)return;
 const icons=DATA.ic[id.replace(/-(en|pt)$/,'')]||[];
 const need=Math.max.apply(null,nodes.map(n=>76+Math.max((n.t||'').length*7.5,((n.s||[])[0]||'').length*6.2,(n.c||'').length*7.3)));
 nodes.forEach(n=>{if(need>n.w){const d=Math.min(need,W-56)-n.w;n.x-=d/2;n.w+=d}});
 groups.forEach(g=>{el('rect',{x:g.x,y:g.y,width:g.w,height:g.h,rx:12,fill:'#ffffff','fill-opacity':.035,stroke:'#5a6b82','stroke-width':1.5,'stroke-dasharray':'7 5'},svg);
  tx(svg,g.x+g.w-12,g.y+20,g.t,{'text-anchor':'end','font-size':12,'font-weight':700,'letter-spacing':'0.06em',fill:'#cfd9e5'})});
 const by={};nodes.forEach(n=>by[n.id]=n);
 edges.forEach((e,i)=>{const a=by[e.a],b=by[e.b],ax=a.x+a.w/2,bx=b.x+b.w/2;let pts;
  if(Math.abs(ax-bx)<2)pts=[[ax,a.y+a.h],[bx,b.y]];else{const my=(a.y+a.h+b.y)/2;pts=[[ax,a.y+a.h],[ax,my],[bx,my],[bx,b.y]]}
  const dd='M'+pts.map(p=>p.join(' ')).join(' L');
  el('path',{class:'e',d:dd,fill:'none',stroke:'#a9bdd3','stroke-width':1.6,'stroke-linejoin':'round','marker-end':`url(#${id}m)`},svg);pulse(svg,dd,'#e6edf3',i*.3);
  if(e.l){const lx=pts[0][0]+8,ly=(pts[0][1]+pts[1][1])/2-10,w=e.l.length*6.6+14,g=el('g',{class:'el'},svg);
   el('rect',{x:lx,y:ly,width:w,height:20,rx:7,fill:'#0f1419','fill-opacity':.96,stroke:'#a9bdd3','stroke-opacity':.55},g);tx(g,lx+w/2,ly+14.3,e.l,{'text-anchor':'middle','font-size':12,fill:'#e6edf3'})}});
 nodes.forEach((n,i)=>{const k=KIND[n.k]||KIND.tbl,g=el('g',{class:'n',tabindex:0,style:`--d:${i*50}ms`},svg);
  el('rect',{x:n.x,y:n.y,width:n.w,height:n.h,rx:10,fill:k[0],stroke:k[1],'stroke-width':1.3},g);
  el('rect',{x:n.x+10,y:n.y+(n.h-40)/2,width:40,height:40,rx:11,fill:k[1],'fill-opacity':.16,stroke:k[1],'stroke-opacity':.5},g);
  ico(g,n.i||icons[i]||k[2],n.x+18,n.y+(n.h-24)/2,24,k[1]);
  const x=n.x+62;tx(g,x,n.y+20,n.c||'',{'font-size':12,'letter-spacing':'0.04em',fill:k[1]});
  tx(g,x,n.y+39,n.t,{'font-size':13.5,'font-weight':600,fill:'#e6edf3'});
  (n.s||[]).forEach((s,j)=>tx(g,x,n.y+57+j*15,s,{'font-size':12,fill:'#b3c1d1'}))});
 keyline(svg,W,H,key)}

// Swimlanes: one column per role, one row per step.
function lanes(id,title,sub,L,S,key){const W=960,x0=20,lw=(W-2*x0)/L.length,top=62,hh=80,gap=24,bw=lw-18,cpl=Math.max(11,Math.floor((bw-(S.some(s=>s.i)?68:46))/6.4));
 let y=top+hh+16;const rows=S.map(s=>{const lines=wrap(s.t,cpl).slice(0,5),h=Math.max(54,22+lines.length*15+8),r={l:s.l,i:s.i,lines:lines,y:y,h:h};y+=h+gap;return r});
 const H=y+44,svg=frame(id,W,H,title,sub);if(!svg)return;
 L.forEach((ln,i)=>{const x=x0+i*lw;el('rect',{x:x+2,y:top,width:lw-4,height:H-top-64,rx:12,fill:ln.c,'fill-opacity':i%2?.05:.08,stroke:ln.c,'stroke-opacity':.25},svg);
  el('circle',{cx:x+lw/2,cy:top+25,r:18,fill:ln.c,'fill-opacity':.18,stroke:ln.c,'stroke-opacity':.7},svg);ico(svg,ln.i,x+lw/2-11,top+14,22,ln.c);
  wrap(ln.t,Math.floor((lw-14)/7.2)).slice(0,2).forEach((s,j)=>tx(svg,x+lw/2,top+60+j*14,s,{'text-anchor':'middle','font-size':12.5,'font-weight':700,fill:'#e6edf3'}))});
 rows.forEach((r,i)=>{if(i<rows.length-1){const b=rows[i+1],ax=x0+r.l*lw+lw/2,bx=x0+b.l*lw+lw/2,y1=r.y+r.h,y2=b.y,my=y1+gap/2;
  const dd=ax===bx?`M${ax} ${y1} L${bx} ${y2}`:`M${ax} ${y1} L${ax} ${my} L${bx} ${my} L${bx} ${y2}`;
  el('path',{class:'e',d:dd,fill:'none',stroke:'#a9bdd3','stroke-width':1.6,'stroke-linejoin':'round','marker-end':`url(#${id}m)`},svg);
  const ci=el('circle',{r:3.8,class:'pulse',fill:'#e6edf3'},svg);el('animateMotion',{path:dd,dur:'1.8s',begin:'-'+(i*.3).toFixed(2)+'s',repeatCount:'indefinite'},ci)}});
 rows.forEach((r,i)=>{const ln=L[r.l],x=x0+r.l*lw+9,g=el('g',{class:'n',style:`--d:${i*70}ms`},svg);
  el('rect',{x:x,y:r.y,width:bw,height:r.h,rx:10,fill:'#161c24',stroke:ln.c,'stroke-width':1.3},g);
  el('circle',{cx:x+19,cy:r.y+19,r:11,fill:ln.c},g);tx(g,x+19,r.y+23.3,String(i+1),{'text-anchor':'middle','font-size':12,'font-weight':700,fill:'#0b0d0e'});if(r.i)ico(g,r.i,x+bw-25,r.y+9,18,ln.c);
  r.lines.forEach((s,j)=>tx(g,x+38,r.y+23+j*15,s,{'font-size':12.5,fill:'#e6edf3'}))});
 keyline(svg,W,H,key)}

// Relationships: "you" on top, one card per relationship down a spine.
function rel(id,title,sub,you,R,key){const W=960,x0=24,cx=196,cw=W-24-cx,rh=70,gap=14,top=152,H=top+R.length*(rh+gap)+46;
 const svg=frame(id,W,H,title,sub);if(!svg)return;const sx=x0+40,y0=66,yh=64;
 el('path',{d:`M${sx} ${y0+yh} L${sx} ${top+(R.length-1)*(rh+gap)+rh/2}`,fill:'none',stroke:'#5a6b82','stroke-width':2},svg);
 R.forEach((r,i)=>{const y=top+i*(rh+gap),yc=y+rh/2;
  el('path',{class:'e',d:`M${sx} ${yc} L${cx} ${yc}`,fill:'none',stroke:r.col,'stroke-width':1.8,'marker-end':`url(#${id}m)`},svg);
  pulse(svg,`M${sx} ${y0+yh} L${sx} ${yc} L${cx} ${yc}`,r.col,i*.7);
  const g=el('g',{class:'n',style:`--d:${i*80}ms`},svg);
  el('rect',{x:cx,y:y,width:cw,height:rh,rx:12,fill:'#161c24',stroke:r.col,'stroke-opacity':.65,'stroke-width':1.3},g);
  el('rect',{x:cx+12,y:y+14,width:42,height:42,rx:12,fill:r.col,'fill-opacity':.16,stroke:r.col,'stroke-opacity':.55},g);ico(g,r.i,cx+21,y+23,24,r.col);
  const cwid=r.c.length*6.9+24;el('rect',{x:cx+cw-cwid-12,y:yc-13,width:cwid,height:26,rx:13,fill:r.col,'fill-opacity':.14,stroke:r.col},g);
  tx(g,cx+cw-12-cwid/2,yc+4.5,r.c,{'text-anchor':'middle','font-size':12.5,'font-weight':700,fill:r.col});
  tx(g,cx+68,y+27,r.t,{'font-size':14.5,'font-weight':650,fill:'#e6edf3'});
  wrap(r.s,Math.floor((cw-68-cwid-36)/6.4)).slice(0,2).forEach((s,j)=>tx(g,cx+68,y+46+j*15,s,{'font-size':12.5,fill:'#b3c1d1'}))});
 const g=el('g',{class:'n'},svg);el('rect',{x:x0,y:y0,width:320,height:yh,rx:14,fill:'#13241c',stroke:'#b8f5d0','stroke-width':1.6},g);
 el('circle',{cx:x0+40,cy:y0+yh/2,r:20,fill:'#b8f5d0'},g);ico(g,you.i,x0+28,y0+yh/2-12,24,'#0b0d0e');
 tx(g,x0+72,y0+28,you.t,{'font-size':16,'font-weight':700,fill:'#e6edf3'});tx(g,x0+72,y0+47,you.s,{'font-size':12.5,fill:'#b8f5d0'});
 keyline(svg,W,H,key)}

// Fan: many on the left feed one in the middle, which serves many on the right.
function fan(id,title,sub,Lt,M,Rt,key){const W=960,th=54,tg=10,top=M.lh?96:70,lx=24,lw=296,c1=lx+lw+30,mx=c1+30,mw=204,c2=mx+mw+30,rx=c2+30,rw=W-24-rx;
 const hl=Lt.length*(th+tg)-tg,hr=Rt.length*(th+tg)-tg,hm=Math.max(hl,hr,150),H=top+hm+64,my=top+hm/2,ly=top+(hm-hl)/2,ry=top+(hm-hr)/2;
 const svg=frame(id,W,H,title,sub);if(!svg)return;
 if(M.lh){tx(svg,lx,ly-12,M.lh,{'font-size':12,'font-weight':700,'letter-spacing':'0.06em',fill:'#cfd9e5'});tx(svg,rx,ry-12,M.rh,{'font-size':12,'font-weight':700,'letter-spacing':'0.06em',fill:'#cfd9e5'})}
 const tile=(t,x,y,w,i)=>{const g=el('g',{class:'n',style:`--d:${i*60}ms`},svg);el('rect',{x:x,y:y,width:w,height:th,rx:10,fill:'#161c24',stroke:t.c,'stroke-opacity':.7,'stroke-width':1.3},g);
  el('rect',{x:x+9,y:y+9,width:36,height:36,rx:10,fill:t.c,'fill-opacity':.16,stroke:t.c,'stroke-opacity':.5},g);ico(g,t.i,x+16,y+16,22,t.c);
  tx(g,x+54,y+23,t.t,{'font-size':13.5,'font-weight':650,fill:'#e6edf3'});tx(g,x+54,y+41,t.s||'',{'font-size':12,fill:'#b3c1d1'})};
 const ys=Lt.map((t,i)=>ly+i*(th+tg)+th/2),yr=Rt.map((t,i)=>ry+i*(th+tg)+th/2);
 el('path',{d:`M${c1} ${Math.min(ys[0],my)} L${c1} ${Math.max(ys[ys.length-1],my)}`,fill:'none',stroke:'#5a6b82','stroke-width':2},svg);
 el('path',{d:`M${c2} ${Math.min(yr[0],my)} L${c2} ${Math.max(yr[yr.length-1],my)}`,fill:'none',stroke:'#5a6b82','stroke-width':2},svg);
 el('path',{class:'e',d:`M${c1} ${my} L${mx} ${my}`,fill:'none',stroke:'#a9bdd3','stroke-width':1.8,'marker-end':`url(#${id}m)`},svg);
 el('path',{class:'e',d:`M${mx+mw} ${my} L${c2} ${my}`,fill:'none',stroke:'#a9bdd3','stroke-width':1.8},svg);
 Lt.forEach((t,i)=>{el('path',{class:'e',d:`M${lx+lw} ${ys[i]} L${c1} ${ys[i]}`,fill:'none',stroke:t.c,'stroke-width':1.6},svg);
  pulse(svg,`M${lx+lw} ${ys[i]} L${c1} ${ys[i]} L${c1} ${my} L${mx} ${my}`,t.c,i*.5);tile(t,lx,ys[i]-th/2,lw,i)});
 Rt.forEach((t,i)=>{el('path',{class:'e',d:`M${c2} ${yr[i]} L${rx} ${yr[i]}`,fill:'none',stroke:t.c,'stroke-width':1.6,'marker-end':`url(#${id}m)`},svg);
  pulse(svg,`M${mx+mw} ${my} L${c2} ${my} L${c2} ${yr[i]} L${rx} ${yr[i]}`,t.c,i*.6);tile(t,rx,yr[i]-th/2,rw,i+Lt.length)});
 const g=el('g',{class:'n'},svg);el('rect',{x:mx,y:my-66,width:mw,height:132,rx:16,fill:'#13241c',stroke:'#b8f5d0','stroke-width':1.8},g);
 el('circle',{cx:mx+mw/2,cy:my-30,r:22,fill:'#b8f5d0'},g);ico(g,M.i,mx+mw/2-13,my-43,26,'#0b0d0e');
 tx(g,mx+mw/2,my+16,M.t,{'text-anchor':'middle','font-size':17,'font-weight':700,fill:'#e6edf3'});
 wrap(M.s,27).slice(0,2).forEach((s,j)=>tx(g,mx+mw/2,my+35+j*15,s,{'text-anchor':'middle','font-size':12.5,fill:'#b8f5d0'}));
 keyline(svg,W,H,key)}

// Cycle: six stations around a loop, read clockwise.
function cycle(id,title,sub,S,key){const W=960,bw=272,bh=100,xs=[30,344,658],yt=74,yb=yt+bh+64,H=yb+bh+64;
 const svg=frame(id,W,H,title,sub);if(!svg)return;const P=[[xs[0],yt],[xs[1],yt],[xs[2],yt],[xs[2],yb],[xs[1],yb],[xs[0],yb]];
 const seg=[`M${xs[0]+bw} ${yt+bh/2} L${xs[1]} ${yt+bh/2}`,`M${xs[1]+bw} ${yt+bh/2} L${xs[2]} ${yt+bh/2}`,`M${xs[2]+bw/2} ${yt+bh} L${xs[2]+bw/2} ${yb}`,
  `M${xs[2]} ${yb+bh/2} L${xs[1]+bw} ${yb+bh/2}`,`M${xs[1]} ${yb+bh/2} L${xs[0]+bw} ${yb+bh/2}`,`M${xs[0]+bw/2} ${yb} L${xs[0]+bw/2} ${yt+bh}`];
 seg.forEach((dd,i)=>{el('path',{class:'e',d:dd,fill:'none',stroke:'#a9bdd3','stroke-width':1.8,'marker-end':`url(#${id}m)`},svg);
  const ci=el('circle',{r:4,class:'pulse',fill:'#b8f5d0'},svg);el('animateMotion',{path:dd,dur:'1.6s',begin:'-'+(i*.27).toFixed(2)+'s',repeatCount:'indefinite'},ci)});
 S.forEach((s,i)=>{const x=P[i][0],y=P[i][1],g=el('g',{class:'n',style:`--d:${i*90}ms`},svg);
  el('rect',{x:x,y:y,width:bw,height:bh,rx:12,fill:'#161c24',stroke:s.c,'stroke-width':1.4},g);
  el('rect',{x:x+10,y:y+(bh-44)/2,width:44,height:44,rx:12,fill:s.c,'fill-opacity':.16,stroke:s.c,'stroke-opacity':.55},g);ico(g,s.i,x+20,y+(bh-24)/2,24,s.c);
  el('circle',{cx:x+bw-18,cy:y+18,r:11,fill:s.c},g);tx(g,x+bw-18,y+22.3,String(i+1),{'text-anchor':'middle','font-size':12,'font-weight':700,fill:'#0b0d0e'});
  tx(g,x+64,y+30,s.t,{'font-size':15,'font-weight':700,fill:'#e6edf3'});
  wrap(s.s,Math.floor((bw-64-14)/6.4)).slice(0,3).forEach((l,j)=>tx(g,x+64,y+50+j*15,l,{'font-size':12.5,fill:'#b3c1d1'}))});
 keyline(svg,W,H,key)}

// Page banner: icon tiles on a gradient, linked by moving dots. Decorative.
function scene(id,sp){const host=document.getElementById(id);if(!host)return;const W=1200,H=150;
 const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,'aria-hidden':'true'},host),d=el('defs',{},svg);
 const g=el('linearGradient',{id:id+'g',x1:0,y1:0,x2:1,y2:1},d);el('stop',{offset:0,'stop-color':sp.a},g);el('stop',{offset:1,'stop-color':sp.b},g);
 el('rect',{x:0,y:0,width:W,height:H,rx:18,fill:`url(#${id}g)`},svg);
 for(let x=30;x<W;x+=42)for(let y=22;y<H;y+=42)el('circle',{cx:x,cy:y,r:1.1,fill:'#fff','fill-opacity':.07},svg);
 const n=sp.t.length,pos=sp.t.map((t,i)=>[110+i*(W-220)/(n-1),i%2?92:58]);
 pos.forEach((p,i)=>{if(i<n-1){const q=pos[i+1],mx=(p[0]+q[0])/2,dd=`M${p[0]} ${p[1]} C${mx} ${p[1]} ${mx} ${q[1]} ${q[0]} ${q[1]}`,c=sp.t[i][1];
  el('path',{d:dd,fill:'none',stroke:c,'stroke-opacity':.4,'stroke-width':2,'stroke-dasharray':'2 8','stroke-linecap':'round'},svg);
  const ci=el('circle',{r:4.2,class:'pulse',fill:c},svg);el('animateMotion',{path:dd,dur:(3+i%3)+'s',begin:'-'+i+'s',repeatCount:'indefinite'},ci)}});
 pos.forEach((p,i)=>{const t=sp.t[i],s=62,gg=el('g',{class:'float',style:`--fd:${(i*.7).toFixed(1)}s`},svg);
  el('rect',{x:p[0]-s/2,y:p[1]-s/2,width:s,height:s,rx:16,fill:'#0b0d0e'},gg);
  el('rect',{x:p[0]-s/2,y:p[1]-s/2,width:s,height:s,rx:16,fill:t[1],'fill-opacity':.18,stroke:t[1],'stroke-opacity':.75,'stroke-width':1.6},gg);
  ico(gg,t[0],p[0]-17,p[1]-17,34,t[1])})}

// Strip: tiles left to right joined by arrows; a week, a route, milestones.
function strip(id,title,sub,T,key){const W=960,n=T.length,gap=24,x0=24,tw=(W-2*x0-gap*(n-1))/n,top=66,ct=Math.floor((tw-18)/7.6),cs=Math.floor((tw-18)/6.3);
 const tl=T.map(t=>wrap(t.t,ct).slice(0,2)),sl=T.map(t=>wrap(t.s,cs).slice(0,6)),th=Math.max.apply(null,T.map((t,i)=>100+tl[i].length*18+sl[i].length*15+14)),H=top+th+64,yc=top+th/2;
 const svg=frame(id,W,H,title,sub);if(!svg)return;
 const track=`M${x0+tw} ${yc} L${W-x0-tw} ${yc}`;el('path',{d:track,fill:'none',stroke:'#5a6b82','stroke-width':2,'stroke-dasharray':'2 7','stroke-linecap':'round'},svg);
 for(let k=0;k<2;k++){const ci=el('circle',{r:4.2,class:'pulse',fill:'#e6edf3'},svg);el('animateMotion',{path:track,dur:(n*1.6).toFixed(1)+'s',begin:'-'+(k*n*.8).toFixed(1)+'s',repeatCount:'indefinite'},ci)}
 T.forEach((t,i)=>{const x=x0+i*(tw+gap),c=t.c||'#b8f5d0',g=el('g',{class:'n',style:`--d:${i*110}ms`},svg);
  if(i<n-1)el('path',{class:'e',d:`M${x+tw+3} ${yc} L${x+tw+gap-2} ${yc}`,fill:'none',stroke:'#a9bdd3','stroke-width':1.8,'marker-end':`url(#${id}m)`},svg);
  el('rect',{x:x,y:top,width:tw,height:th,rx:13,fill:'#161c24',stroke:c,'stroke-opacity':.75,'stroke-width':1.3},g);
  el('path',{d:`M${x} ${top+26} L${x} ${top+13} Q${x} ${top} ${x+13} ${top} L${x+tw-13} ${top} Q${x+tw} ${top} ${x+tw} ${top+13} L${x+tw} ${top+26}Z`,fill:c,'fill-opacity':.2},g);
  tx(g,x+tw/2,top+18,t.l,{'text-anchor':'middle','font-size':12,'font-weight':700,'letter-spacing':'0.08em',fill:c});
  el('rect',{x:x+tw/2-23,y:top+36,width:46,height:46,rx:13,fill:c,'fill-opacity':.16,stroke:c,'stroke-opacity':.55},g);ico(g,t.i,x+tw/2-13,top+46,26,c);
  tl[i].forEach((s,j)=>tx(g,x+tw/2,top+104+j*18,s,{'text-anchor':'middle','font-size':14.5,'font-weight':700,fill:'#e6edf3'}));
  sl[i].forEach((s,j)=>tx(g,x+tw/2,top+106+tl[i].length*18+j*15,s,{'text-anchor':'middle','font-size':12.5,fill:'#b3c1d1'}))});
 keyline(svg,W,H,key)}

// Stair: steps that climb left to right; a small walker climbs them for ever.
function stair(id,title,sub,S,key){const W=960,n=S.length,x0=24,sw=(W-2*x0)/n,rise=44,top=84,cs=Math.floor((sw-36)/6.4),sl=S.map(s=>wrap(s.s,cs).slice(0,5)),tls=S.map(s=>wrap(s.t,Math.floor((sw-40)/8.8)).slice(0,2));
 const bh=Math.max.apply(null,sl.map((l,i)=>96+tls[i].length*19+l.length*15)),base=top+rise*(n-1)+bh,H=base+62,svg=frame(id,W,H,title,sub);if(!svg)return;
 let walk='';
 S.forEach((s,i)=>{const x=x0+i*sw,y=top+rise*(n-1-i),c=s.c||'#b8f5d0',g=el('g',{class:'n',style:`--d:${i*160}ms`},svg);
  el('rect',{x:x+3,y:y,width:sw-6,height:base-y,rx:12,fill:c,'fill-opacity':.08,stroke:c,'stroke-opacity':.6,'stroke-width':1.3},g);
  el('rect',{x:x+3,y:y,width:sw-6,height:5,rx:2.5,fill:c},g);
  tx(g,x+18,y+30,s.l,{'font-size':13,'font-weight':700,'letter-spacing':'0.08em',fill:c});
  el('rect',{x:x+sw-58,y:y+14,width:40,height:40,rx:11,fill:c,'fill-opacity':.16,stroke:c,'stroke-opacity':.55},g);ico(g,s.i,x+sw-50,y+22,24,c);
  tls[i].forEach((l,j)=>tx(g,x+18,y+78+j*19,l,{'font-size':16,'font-weight':700,fill:'#e6edf3'}));
  sl[i].forEach((l,j)=>tx(g,x+18,y+82+tls[i].length*19+j*15,l,{'font-size':12.5,fill:'#b3c1d1'}));
  walk+=(i?` L${x+10} ${y-12}`:`M${x+14} ${y-12}`)+` L${x+sw-10} ${y-12}`});
 el('path',{d:walk,fill:'none',stroke:'#5a6b82','stroke-width':1.6,'stroke-dasharray':'2 6','stroke-linecap':'round'},svg);
 const w=el('g',{class:'pulse'},svg);el('circle',{r:11,fill:'#b8f5d0'},w);ico(w,'person',-8,-8,16,'#0b0d0e');
 el('animateMotion',{path:walk,dur:'9s',repeatCount:'indefinite'},w);
 keyline(svg,W,H,key)}

// Bars: one series on a common scale, value written on each bar.
function barsn(id,title,sub,B,unit,key){const W=960,x0=24,lw=300,top=72,bh=26,gap=12,sc=W-x0-lw-110,mx=Math.max(...B.map(b=>b.v)),H=top+B.length*(bh+gap)+58,svg=frame(id,W,H,title,sub);if(!svg)return;
 const loc=id.endsWith('-pt')?'pt-BR':'en-US';el('line',{x1:x0+lw,y1:top-8,x2:x0+lw,y2:H-66,stroke:'#5a6b82'},svg);
 B.forEach((b,i)=>{const y=top+i*(bh+gap),w=Math.max(4,b.v/mx*sc),g=el('g',{class:'n',style:`--d:${i*70}ms`},svg);
  tx(g,x0+lw-14,y+bh/2+4.5,b.l,{'text-anchor':'end','font-size':13.5,fill:'#e6edf3'});
  const r=el('rect',{x:x0+lw,y:y,width:w,height:bh,rx:4,fill:b.c||'#5EEAD4','fill-opacity':.8},g);el('title',{},r).textContent=b.l+': '+b.v.toLocaleString(loc)+unit;
  tx(g,x0+lw+w+10,y+bh/2+5,b.v.toLocaleString(loc)+unit,{'font-size':15,'font-weight':700,fill:'#e6edf3'});
  if(w>70){const dd=`M${x0+lw+4} ${y+bh/2} L${x0+lw+w-4} ${y+bh/2}`,ci=el('circle',{r:3.2,class:'pulse',fill:'#0b0d0e','fill-opacity':.55},svg);
   el('animateMotion',{path:dd,dur:(2+w/160).toFixed(1)+'s',begin:'-'+(i*.4)+'s',repeatCount:'indefinite'},ci)}});
 keyline(svg,W,H,key)}
function bars(id,title,sub,B,unit,key){const W=960,x0=24,lw=330,top=72,bh=30,gap=18,sc=W-x0-lw-96,H=top+B.length*(bh+gap)+58,svg=frame(id,W,H,title,sub);if(!svg)return;
 el('line',{x1:x0+lw,y1:top-8,x2:x0+lw,y2:H-66,stroke:'#5a6b82'},svg);
 B.forEach((b,i)=>{const y=top+i*(bh+gap),w=Math.max(4,b.v/100*sc),g=el('g',{class:'n',style:`--d:${i*120}ms`},svg);
  tx(g,x0+lw-14,y+bh/2+4.5,b.l,{'text-anchor':'end','font-size':13.5,fill:'#e6edf3'});
  const r=el('rect',{x:x0+lw,y:y,width:w,height:bh,rx:4,fill:'#5EEAD4','fill-opacity':.3+.6*b.v/100},g);el('title',{},r).textContent=b.l+': '+b.v+unit;
  tx(g,x0+lw+w+10,y+bh/2+5.5,b.v+unit,{'font-size':16,'font-weight':700,fill:'#e6edf3'});
  const dd=`M${x0+lw+4} ${y+bh/2} L${x0+lw+w-4} ${y+bh/2}`,ci=el('circle',{r:3.4,class:'pulse',fill:'#0b0d0e','fill-opacity':.55},svg);
  el('animateMotion',{path:dd,dur:(2+w/160).toFixed(1)+'s',begin:'-'+(i*.5)+'s',repeatCount:'indefinite'},ci)});
 keyline(svg,W,H,key)}
