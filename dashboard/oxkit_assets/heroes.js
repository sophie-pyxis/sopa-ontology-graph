// Opening illustrations, one per kind of page: the picture shows what that page is for, so no two kinds share one.
// panel = the owner's day (list, calendar, dial, sunrise) · weekly = a report sent to its reader · lead = the leadership table
// and the plan's steps · board = cards moving across the columns of a board. No text inside: the label is the aria-label.
const HERO=(function(){
 const W=1200,H=400;
 function base(id,label,stops,moon){const host=document.getElementById(id);if(!host)return null;const u='hs'+id.replace(/\W/g,'');
  const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':label},host),d=el('defs',{},svg);
  const g=el('linearGradient',{id:u,x1:0,y1:0,x2:0,y2:1},d);stops.forEach(s=>el('stop',{offset:s[0],'stop-color':s[1]},g));
  el('rect',{x:0,y:0,width:W,height:H,rx:20,fill:`url(#${u})`},svg);
  for(let i=0;i<42;i++)el('circle',{cx:(i*263)%W,cy:(i*97)%150+12,r:i%5?1:1.7,fill:'#fff','fill-opacity':moon?1:.55,class:'tw',style:`--fd:${(i%7)*.5}s`},svg);
  if(moon){el('circle',{cx:1080,cy:66,r:26,fill:'#f6f1d5'},svg);el('circle',{cx:1092,cy:58,r:24,fill:stops[0][1]},svg)}
  return svg}
 function route(svg,d,c,n,dur){el('path',{d:d,fill:'none',stroke:c,'stroke-opacity':.45,'stroke-width':2,'stroke-dasharray':'2 8','stroke-linecap':'round'},svg);
  for(let k=0;k<(n||2);k++){const s=el('g',{class:'pulse'},svg);el('circle',{r:5,fill:'#0b0d0e',stroke:c,'stroke-width':2},s);
   el('animateMotion',{path:d,dur:(dur||7)+'s',begin:'-'+(k*(dur||7)/(n||2)).toFixed(1)+'s',repeatCount:'indefinite'},s)}}
 const ppl=(svg,xs,y)=>xs.forEach((x,i)=>ico(svg,'person',x,y,34,['#F472B6','#f6c177','#BEF264','#5EEAD4','#8fd3ff','#A78BFA'][i%6]));

 function panel(id,label){const svg=base(id,label,[['0','#141a33'],['.55','#2a1f33'],['.8','#3a2a2a'],['1','#0b0d0e']],false);if(!svg)return;
  // sunrise: the page is rebuilt at the start of the day
  const sun=el('g',{},svg);for(let i=0;i<9;i++){const a=Math.PI*(1+i/8),x=1000+Math.cos(a)*92,y=318+Math.sin(a)*92;
   el('path',{d:`M${1000+Math.cos(a)*64} ${318+Math.sin(a)*64}L${x} ${y}`,stroke:'#f6c177','stroke-width':3,'stroke-linecap':'round',class:'tw',style:`--fd:${(i%4)*.6}s`},sun)}
  el('circle',{cx:1000,cy:318,r:52,fill:'#f6c177','fill-opacity':.9},sun);
  el('path',{d:'M0 318 C220 282 420 300 620 312 S960 290 1200 306 L1200 400 L0 400Z',fill:'#17201c'},svg);
  // the list of the day
  const l=el('g',{class:'float',style:'--fd:0s'},svg);el('rect',{x:84,y:92,width:236,height:218,rx:14,fill:'#12222c',stroke:'#b8f5d0','stroke-width':2.2},l);
  [0,1,2,3].forEach(i=>{const y=128+i*46,done=i<2,now=i===2,c=done?'#b8f5d0':now?'#f6c177':'#8d98a0';
   el('circle',{cx:118,cy:y,r:11,fill:done?c:'#0b0d0e',stroke:c,'stroke-width':2.2,class:now?'tw':'',style:'--fd:.4s'},l);
   if(done)el('path',{d:`M${112} ${y}l4 5 8-9`,fill:'none',stroke:'#0b0d0e','stroke-width':2.6,'stroke-linecap':'round','stroke-linejoin':'round'},l);
   el('rect',{x:142,y:y-7,width:[150,118,138,96][i],height:13,rx:5,fill:c,'fill-opacity':done?.35:now?.8:.25},l)});
  // the calendar, today lit
  const c=el('g',{class:'float',style:'--fd:.8s'},svg);el('rect',{x:392,y:120,width:206,height:190,rx:14,fill:'#2c2642',stroke:'#A78BFA','stroke-width':2.2},c);
  el('path',{d:'M392 158H598',stroke:'#A78BFA','stroke-width':2},c);[432,558].forEach(x=>el('rect',{x:x-4,y:108,width:8,height:26,rx:4,fill:'#A78BFA'},c));
  for(let r=0;r<4;r++)for(let k=0;k<5;k++){const today=r===1&&k===3;el('rect',{x:410+k*36,y:172+r*32,width:24,height:22,rx:5,fill:today?'#b8f5d0':'#A78BFA','fill-opacity':today?1:(r*5+k)%4?.22:.5,class:today?'tw':'',style:'--fd:0s'},c)}
  // the charter: where to go next
  const k=el('g',{class:'float',style:'--fd:1.5s'},svg);el('circle',{cx:760,cy:210,r:78,fill:'#12222c',stroke:'#8fd3ff','stroke-width':2.4},k);el('circle',{cx:760,cy:210,r:62,fill:'none',stroke:'#8fd3ff','stroke-opacity':.3},k);
  for(let i=0;i<12;i++){const a=i*Math.PI/6;el('path',{d:`M${760+Math.cos(a)*62} ${210+Math.sin(a)*62}L${760+Math.cos(a)*(i%3?55:48)} ${210+Math.sin(a)*(i%3?55:48)}`,stroke:'#8fd3ff','stroke-width':i%3?1.4:2.4},k)}
  const n=el('g',{},k);el('path',{d:'M760 158 L772 210 L760 222 L748 210Z',fill:'#F472B6'},n);el('path',{d:'M760 262 L772 210 L760 198 L748 210Z',fill:'#8fd3ff','fill-opacity':.5},n);
  el('animateTransform',{attributeName:'transform',type:'rotate',values:'18 760 210;44 760 210;30 760 210;18 760 210',dur:'9s',repeatCount:'indefinite'},n);el('circle',{cx:760,cy:210,r:7,fill:'#0b0d0e',stroke:'#f2f4f3','stroke-width':2},k);
  route(svg,'M320 190 C350 150 372 150 392 180','#b8f5d0',1,5);route(svg,'M598 200 C630 170 656 170 682 196','#A78BFA',1,5);route(svg,'M838 214 C900 190 940 220 968 262','#f6c177',2,6);
  ppl(svg,[650],330)}

 function weekly(id,label){const svg=base(id,label,[['0','#0f1a2b'],['.62','#13241c'],['1','#0b0d0e']],true);if(!svg)return;
  el('path',{d:'M0 330 C260 296 420 316 640 326 S960 300 1200 318 L1200 400 L0 400Z',fill:'#10221a'},svg);
  // the report sheet, with its status pill
  const p=el('g',{class:'float',style:'--fd:0s'},svg);el('rect',{x:96,y:74,width:232,height:262,rx:14,fill:'#f5f3ec',stroke:'#b8f5d0','stroke-width':2.4},p);
  el('rect',{x:116,y:96,width:70,height:18,rx:5,fill:'#0b0d0e'},p);el('rect',{x:196,y:96,width:78,height:18,rx:9,fill:'#b8f5d0',class:'tw',style:'--fd:.5s'},p);
  [0,1,2,3,4,5,6].forEach(i=>{const head=i%3===0;el('rect',{x:116,y:134+i*27,width:head?92:[0,176,150,0,188,132,0][i]||160,height:head?9:11,rx:4,fill:head?'#0b0d0e':'#8d98a0','fill-opacity':head?.85:.55},p)});
  // three milestones on the road between writer and reader
  [[452,300,'#5EEAD4'],[600,286,'#8fd3ff'],[748,300,'#F472B6']].forEach((m,i)=>{el('path',{d:`M${m[0]} ${m[1]+40}V${m[1]-34}`,stroke:m[2],'stroke-width':3,'stroke-linecap':'round'},svg);
   el('path',{d:`M${m[0]} ${m[1]-34}h46l-12 14 12 14h-46Z`,fill:m[2],'fill-opacity':.85,class:'tw',style:`--fd:${i*.7}s`},svg);el('ellipse',{cx:m[0],cy:m[1]+42,rx:20,ry:5,fill:m[2],'fill-opacity':.25},svg)});
  // the page the reader sees, and the people who read it
  const s=el('g',{class:'float',style:'--fd:1s'},svg);el('rect',{x:852,y:104,width:264,height:190,rx:12,fill:'#12222c',stroke:'#8fd3ff','stroke-width':2.2},s);
  el('path',{d:'M852 132H1116',stroke:'#8fd3ff','stroke-opacity':.7,'stroke-width':1.6},s);[866,878,890].forEach((x,i)=>el('circle',{cx:x,cy:118,r:3.4,fill:['#F472B6','#f6c177','#b8f5d0'][i]},s));
  [0,1,2].forEach(i=>{el('rect',{x:870,y:146+i*46,width:228,height:36,rx:7,fill:i===1?'#b8f5d0':'#8fd3ff','fill-opacity':i===1?.85:.2,class:i===1?'tw':'',style:'--fd:1.2s'},s);
   el('rect',{x:882,y:158+i*46,width:[120,150,96][i],height:10,rx:4,fill:i===1?'#0b0d0e':'#8fd3ff','fill-opacity':i===1?.7:.55},s)});
  // the envelope that carries it
  const d='M330 150 C520 20 700 30 850 160';el('path',{d:d,fill:'none',stroke:'#b8f5d0','stroke-opacity':.5,'stroke-width':2,'stroke-dasharray':'2 8','stroke-linecap':'round'},svg);
  for(let k=0;k<2;k++){const e=el('g',{class:'pulse'},svg);el('rect',{x:-17,y:-12,width:34,height:24,rx:4,fill:'#0b0d0e',stroke:'#b8f5d0','stroke-width':2},e);el('path',{d:'M-17 -10 L0 4 L17 -10',fill:'none',stroke:'#b8f5d0','stroke-width':2},e);
   el('animateMotion',{path:d,dur:'8s',begin:'-'+(k*4)+'s',repeatCount:'indefinite'},e)}
  ppl(svg,[900,966,1034],318)}

 function lead(id,label){const svg=base(id,label,[['0','#0f1a2b'],['.6','#1b1830'],['1','#0b0d0e']],true);if(!svg)return;
  // the screen everyone looks at: bars that grew, and the line of the plan
  const b=el('g',{class:'float',style:'--fd:0s'},svg);el('rect',{x:330,y:52,width:420,height:176,rx:14,fill:'#12222c',stroke:'#b8f5d0','stroke-width':2.2},b);
  [52,78,64,104,128].forEach((h,i)=>{const r=el('rect',{x:366+i*56,y:204-h,width:34,height:h,rx:5,fill:i===4?'#b8f5d0':'#5EEAD4','fill-opacity':i===4?.95:.45},b);
   el('animate',{attributeName:'height',values:`${h*.82};${h};${h*.82}`,dur:(5+i*.6)+'s',repeatCount:'indefinite'},r);el('animate',{attributeName:'y',values:`${204-h*.82};${204-h};${204-h*.82}`,dur:(5+i*.6)+'s',repeatCount:'indefinite'},r)});
  el('path',{d:'M660 196 L690 166 L714 176 L734 96',fill:'none',stroke:'#f6c177','stroke-width':3,'stroke-linecap':'round','stroke-linejoin':'round'},b);el('circle',{cx:734,cy:96,r:6,fill:'#f6c177',class:'tw',style:'--fd:.3s'},b);
  // the table, and who sits at it
  el('ellipse',{cx:540,cy:330,rx:330,ry:46,fill:'#1d2430',stroke:'#A78BFA','stroke-opacity':.7,'stroke-width':2},svg);el('ellipse',{cx:540,cy:324,rx:250,ry:28,fill:'#A78BFA','fill-opacity':.1},svg);
  ppl(svg,[236,346,470,590,704,812],256);
  // the steps of the plan, up to the decision
  const st=el('g',{},svg);[0,1,2,3].forEach(i=>{const x=900+i*62,y=320-i*46,c=['#5EEAD4','#8fd3ff','#A78BFA','#F472B6'][i];
   el('rect',{x:x,y:y,width:62,height:400-y,fill:c,'fill-opacity':.16,stroke:c,'stroke-opacity':.7,'stroke-width':1.6},st)});
  el('path',{d:'M1117 182V96',stroke:'#f6c177','stroke-width':3,'stroke-linecap':'round'},st);el('path',{d:'M1117 96h-50l13 15-13 15h50Z',fill:'#f6c177',class:'tw',style:'--fd:.8s'},st);
  route(svg,'M750 150 C820 150 860 230 931 300 L993 256 L1055 210 L1117 182','#f6c177',2,9)}

 function board(id,label){const svg=base(id,label,[['0','#0f1a2b'],['.62','#13241c'],['1','#0b0d0e']],true);if(!svg)return;
  el('path',{d:'M0 344 C260 322 520 338 760 342 S1040 326 1200 338 L1200 400 L0 400Z',fill:'#10221a'},svg);
  const cols=[['#CBD5E1',3],['#8fd3ff',2],['#f6c177',2],['#b8f5d0',3]];
  cols.forEach((c,i)=>{const x=120+i*250,g=el('g',{class:'float',style:`--fd:${i*.5}s`},svg);
   el('rect',{x:x,y:70,width:210,height:258,rx:14,fill:'#12191c',stroke:c[0],'stroke-opacity':.75,'stroke-width':2},g);el('rect',{x:x,y:70,width:210,height:8,rx:4,fill:c[0]},g);
   el('rect',{x:x+16,y:92,width:84,height:11,rx:5,fill:c[0],'fill-opacity':.75},g);
   for(let k=0;k<c[1];k++){const y=118+k*66;el('rect',{x:x+14,y:y,width:182,height:54,rx:9,fill:c[0],'fill-opacity':i===3?.2:.1,stroke:c[0],'stroke-opacity':.55},g);
    el('rect',{x:x+26,y:y+12,width:[120,96,140][k],height:9,rx:4,fill:c[0],'fill-opacity':.8},g);el('rect',{x:x+26,y:y+30,width:60,height:8,rx:4,fill:c[0],'fill-opacity':.35},g);
    el('circle',{cx:x+178,cy:y+34,r:8,fill:['#F472B6','#5EEAD4','#A78BFA'][(i+k)%3]},g);
    if(i===3){el('path',{d:`M${x+160} ${y+13}l4 5 8-9`,fill:'none',stroke:'#b8f5d0','stroke-width':2.4,'stroke-linecap':'round','stroke-linejoin':'round'},g)}}});
  // one card on its way to the next column
  [['M486 284 C520 240 590 240 634 284','#8fd3ff',0],['M736 284 C770 240 840 240 884 284','#f6c177',3]].forEach(m=>{el('path',{d:m[0],fill:'none',stroke:m[1],'stroke-opacity':.5,'stroke-width':2,'stroke-dasharray':'2 8','stroke-linecap':'round'},svg);
   const e=el('g',{class:'pulse'},svg);el('rect',{x:-30,y:-14,width:60,height:28,rx:6,fill:'#0b0d0e',stroke:m[1],'stroke-width':2},e);el('rect',{x:-20,y:-5,width:34,height:7,rx:3,fill:m[1]},e);
   el('animateMotion',{path:m[0],dur:'6s',begin:'-'+m[2]+'s',repeatCount:'indefinite'},e)});
  ppl(svg,[208,458,708,958],346)}
 return {panel:panel,weekly:weekly,lead:lead,board:board}})();
