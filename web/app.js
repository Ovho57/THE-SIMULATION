const canvas=document.getElementById('map'),ctx=canvas.getContext('2d'),viewport=document.getElementById('viewport'),worldEl=document.getElementById('world');
const W=15,H=11,T=60;let state=null,scale=.72,offset={x:10,y:10},running=false,speed=1,selected=null,lastEventIndex=0,drag=null,pointerStart=null;
const colors={plains:'#a6ad70',forest:'#315a3d',hills:'#9b8a61',mountain:'#73777b',river:'#4f91b4',lake:'#3979a4',marsh:'#788e67'};
const hash=s=>[...s].reduce((a,c)=>((a*31+c.charCodeAt(0))>>>0),7);
function tile(x,y,type){const px=x*T,py=y*T;ctx.fillStyle=colors[type]||colors.plains;ctx.fillRect(px,py,T,T);const n=hash(x+':'+y);ctx.globalAlpha=.2;for(let i=0;i<10;i++){ctx.fillStyle=i%2?'#273d26':'#e4d4a0';ctx.fillRect(px+(n+i*29)%55,py+(n*i*11+i*17)%55,2+(i%3),2)}ctx.globalAlpha=1;
if(type==='forest'){for(let i=0;i<5;i++){const xx=px+10+(n+i*17)%40,yy=py+12+(n*i+i*23)%38;ctx.fillStyle='#694a30';ctx.fillRect(xx-2,yy+8,5,12);ctx.fillStyle='#173b29';ctx.fillRect(xx-10,yy-4,20,15);ctx.fillStyle='#47764a';ctx.fillRect(xx-7,yy-10,14,9);}}
if(type==='hills'){ctx.fillStyle='#c5b17b';ctx.fillRect(px+10,py+31,38,4);ctx.fillRect(px+19,py+19,22,12);ctx.fillStyle='#81765a';ctx.fillRect(px+19,py+29,22,7);}
if(type==='mountain'){ctx.fillStyle='#555e62';ctx.fillRect(px+8,py+28,44,23);ctx.fillStyle='#c9c8bb';ctx.fillRect(px+23,py+11,18,20);}
if(type==='marsh'){ctx.fillStyle='#b2bd81';for(let i=0;i<4;i++)ctx.fillRect(px+9+i*12,py+22+(i%2)*10,3,17);}
if(type==='river'||type==='lake'){ctx.fillStyle='#91c6d4';for(let i=0;i<4;i++)ctx.fillRect(px+5,py+10+i*13,50,2);ctx.fillStyle='#d4d3a2';ctx.fillRect(px+2,py+4,3,51);}
if(type==='plains'&&n%3===0){ctx.fillStyle='#6f9254';for(let i=0;i<4;i++)ctx.fillRect(px+8+i*11,py+12+(n+i*7)%30,3,5)}
ctx.strokeStyle='rgba(28,47,33,.13)';ctx.strokeRect(px,py,T,T)}
function drawCamp(s){const x=s.x*T,y=s.y*T;
ctx.fillStyle='rgba(20,24,18,.35)';ctx.fillRect(x+4,y+45,52,8);
// low branch-and-leaf shelter
ctx.fillStyle='#69472e';ctx.fillRect(x+8,y+25,43,24);ctx.fillStyle='#a58a5d';ctx.fillRect(x+11,y+28,37,18);
ctx.fillStyle='#4a3828';ctx.beginPath();ctx.moveTo(x+5,y+28);ctx.lineTo(x+29,y+7);ctx.lineTo(x+55,y+28);ctx.closePath();ctx.fill();
ctx.fillStyle='#9a8050';ctx.beginPath();ctx.moveTo(x+12,y+27);ctx.lineTo(x+29,y+12);ctx.lineTo(x+48,y+27);ctx.closePath();ctx.fill();
ctx.fillStyle='#392b20';ctx.fillRect(x+24,y+34,11,15);
// fire circle and logs
ctx.fillStyle='#675a45';ctx.fillRect(x+3,y+51,17,5);ctx.fillRect(x+8,y+46,7,13);
ctx.fillStyle='#e2a34d';ctx.fillRect(x+8,y+43,6,8);ctx.fillStyle='#f6d27b';ctx.fillRect(x+10,y+40,3,6);
ctx.fillStyle='#f4e6bd';ctx.font='bold 10px monospace';ctx.textAlign='center';ctx.fillText('FIRST CAMP',x+30,y+5)}
function drawCitizen(c){const x=(c.x+.5)*T,y=(c.y+.5)*T, female=c.gender==='female',skin=['#d7b68a','#b98262','#e0bd91','#9c684e'][hash(c.id)%4];const cloth=female?'#9b7650':'#526b45';
ctx.fillStyle='rgba(20,24,18,.5)';ctx.beginPath();ctx.ellipse(x,y+17,13,5,0,0,Math.PI*2);ctx.fill();
// simple hide/fibre clothing, head and limbs
ctx.fillStyle='#49372b';ctx.fillRect(x-9,y-3,18,19);ctx.fillStyle=cloth;ctx.fillRect(x-10,y-7,20,15);
ctx.fillStyle=skin;ctx.fillRect(x-7,y-22,14,15);ctx.fillStyle='#49372b';ctx.fillRect(x-8,y-25,16,6);
if(female){ctx.fillRect(x-10,y-20,4,17);ctx.fillRect(x+6,y-20,4,17)}
ctx.fillStyle='#f5e5c8';ctx.fillRect(x-3,y-16,2,2);ctx.fillRect(x+3,y-16,2,2);
ctx.fillStyle='#30251d';ctx.fillRect(x-7,y+11,5,10);ctx.fillRect(x+2,y+11,5,10);
if(selected===c.id){ctx.strokeStyle='#ffe08a';ctx.lineWidth=3;ctx.strokeRect(x-16,y-31,32,54)}
ctx.font='bold 12px monospace';ctx.textAlign='center';const label=c.name,w=ctx.measureText(label).width+14;
ctx.fillStyle='rgba(20,25,19,.94)';ctx.fillRect(x-w/2,y+24,w,18);ctx.strokeStyle='#e0c28a';ctx.lineWidth=1;ctx.strokeRect(x-w/2,y+24,w,18);ctx.fillStyle='#fff0ce';ctx.fillText(label,x,y+37)}
function render(){ctx.clearRect(0,0,canvas.width,canvas.height);if(!state)return;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const t=state.tiles.find(z=>z.x===x&&z.y===y);tile(x,y,t?.terrain||'plains')}state.settlements.forEach(drawCamp);state.citizens.forEach(drawCitizen);applyTransform()}
function applyTransform(){worldEl.style.transform=`translate(${offset.x}px,${offset.y}px) scale(${scale})`;document.getElementById('zoomlevel').textContent=Math.round(scale*100)+'%'}
function fit(){const r=viewport.getBoundingClientRect();scale=Math.min(.76,Math.max(.58,(r.width-12)/780));const focusX=450,focusY=330;offset={x:r.width/2-focusX*scale,y:r.height/2-focusY*scale};applyTransform()}
function updatePanels(){if(!state)return;const c=state.citizens.find(x=>x.id===selected),sel=document.getElementById('selection'),details=document.getElementById('citizen-details');
if(c){sel.innerHTML=`<div class="portrait">♟</div><div><b>${c.name}</b><small>${c.occupation.toUpperCase()} · ${c.settlement}</small></div>`;details.innerHTML=[['AGE',c.age],['LOCATION',c.x+', '+c.y],['FOOD',c.food+'%'],['SOCIAL',c.social+'%'],['REST',c.rest+'%'],['TRAVEL',c.destination||'Near camp']].map(([a,b])=>`<div class="detail-row"><span>${a}</span><b>${b}</b></div>`).join('')}
else{sel.innerHTML='<div class="portrait">✦</div><div><b>THE FIRST DAWN</b><small>Select a person to inspect their life.</small></div>';details.innerHTML='<div class="muted">Two people begin with almost nothing. Watch their needs, choices, memories and skills change over time.</div>'}
document.getElementById('settlements').innerHTML=state.settlements.map(s=>`<div class="settlement"><strong>${s.name}</strong><small>POPULATION ${s.population} · FOOD ${s.food} · WOOD ${s.timber}</small></div>`).join('');
document.getElementById('settlement-count').textContent=String(state.settlements.length).padStart(2,'0');
document.getElementById('date').textContent=`DAY ${String(state.day).padStart(2,'0')} · ${String(state.hour).padStart(2,'0')}:00`;document.getElementById('season').textContent=state.season.toUpperCase();document.getElementById('runstate').textContent=running?'RUNNING':'PAUSED'}
function addEvents(items){const box=document.getElementById('events');for(const e of items){const el=document.createElement('div');el.className='event';const tm=document.createElement('time');tm.textContent=`DAY ${e.day} · ${String(e.hour).padStart(2,'0')}:00`;const tag=document.createElement('em');tag.textContent=e.category;el.append(tm,tag,document.createTextNode(' · '+e.description));box.prepend(el)}while(box.children.length>35)box.lastChild.remove()}
async function refresh(){try{const r=await fetch('/api/state');if(!r.ok)throw Error();const next=await r.json();state=next;render();updatePanels();const fresh=next.events.filter(e=>e.index>=lastEventIndex);if(fresh.length){addEvents(fresh);lastEventIndex=Math.max(lastEventIndex,...fresh.map(e=>e.index+1))}}catch(e){document.getElementById('runstate').textContent='SERVER OFFLINE'}}
async function tick(){try{const r=await fetch('/api/tick',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({hours:speed})});if(!r.ok)throw Error();await refresh()}catch(e){running=false;document.getElementById('runstate').textContent='SERVER OFFLINE';document.getElementById('play').textContent='▶ RUN'}}
document.getElementById('play').onclick=()=>{running=!running;document.getElementById('play').textContent=running?'Ⅱ PAUSE':'▶ RUN';updatePanels()};document.getElementById('step').onclick=tick;document.getElementById('speed').onclick=()=>{speed=speed===1?4:speed===4?12:1;document.getElementById('speed').textContent=speed+'× SPEED'};
document.getElementById('zoomin').onclick=()=>{scale=Math.min(2,scale*1.2);applyTransform()};document.getElementById('zoomout').onclick=()=>{scale=Math.max(.25,scale/1.2);applyTransform()};document.getElementById('reset').onclick=fit;
viewport.addEventListener('pointerdown',e=>{pointerStart={x:e.clientX,y:e.clientY};drag={x:e.clientX-offset.x,y:e.clientY-offset.y};viewport.classList.add('dragging');viewport.setPointerCapture(e.pointerId)});
viewport.addEventListener('pointermove',e=>{if(drag){offset={x:e.clientX-drag.x,y:e.clientY-drag.y};applyTransform()}});
viewport.addEventListener('pointerup',e=>{if(!drag)return;const dx=e.clientX-pointerStart.x,dy=e.clientY-pointerStart.y;if(Math.abs(dx)<5&&Math.abs(dy)<5){const r=viewport.getBoundingClientRect(),x=(e.clientX-r.left-offset.x)/scale,y=(e.clientY-r.top-offset.y)/scale;const c=state?.citizens.find(z=>Math.abs((z.x+.5)*T-x)<25&&Math.abs((z.y+.5)*T-y)<32);if(c){selected=c.id;render();updatePanels()}}drag=null;pointerStart=null;viewport.classList.remove('dragging')});
viewport.addEventListener('wheel',e=>{e.preventDefault();const old=scale;scale=Math.max(.25,Math.min(2,scale*(e.deltaY<0?1.12:.89)));const r=viewport.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;offset.x=mx-(mx-offset.x)*scale/old;offset.y=my-(my-offset.y)*scale/old;applyTransform()},{passive:false});
window.addEventListener('keydown',e=>{if(['ArrowUp','w','W'].includes(e.key))offset.y+=25;else if(['ArrowDown','s','S'].includes(e.key))offset.y-=25;else if(['ArrowLeft','a','A'].includes(e.key))offset.x+=25;else if(['ArrowRight','d','D'].includes(e.key))offset.x-=25;else return;applyTransform()});
window.addEventListener('resize',()=>{if(!state)fit()});fit();refresh();setInterval(()=>{if(running)tick()},1000);setInterval(refresh,4000);
