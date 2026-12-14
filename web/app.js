const canvas=document.getElementById('map');canvas.width=4400;canvas.height=2400;let ctx=canvas.getContext('2d');const weatherCanvas=document.getElementById('weather-overlay');weatherCanvas.width=1100;weatherCanvas.height=600;const weatherCtx=weatherCanvas.getContext('2d');const terrainCanvas=document.createElement('canvas');terrainCanvas.width=4400;terrainCanvas.height=2400;const terrainCtx=terrainCanvas.getContext('2d');let terrainDirty=true;const visualPositions=new Map(),speechBubbles=new Map();const viewport=document.getElementById('viewport'),worldEl=document.getElementById('world');
const W=64,H=48,TW=64,TH=32;let state=null,elevationGrid={},scale=.72,offset={x:10,y:10},running=false,speed=1,selected=null,lastEventIndex=0,drag=null,pointerStart=null,mode='inspect';
const colors={plains:'#a7b66c',forest:'#386342',hills:'#a18c60',mountain:'#747b78',river:'#4b91bd',lake:'#3979a4',marsh:'#83956a'};
const hash=s=>[...s].reduce((a,c)=>((a*31+c.charCodeAt(0))>>>0),7);
const project=(x,y)=>({x:2200+(x-y)*TW/2,y:110+(x+y)*TH/2-(elevationGrid[Math.round(x)+','+Math.round(y)]||0)*72});
function setWorldState(next){state=next;elevationGrid=Object.fromEntries((next.tiles||[]).map(t=>[t.x+','+t.y,t.elevation||0]));}
function diamondPath(x,y){ctx.beginPath();ctx.moveTo(x,y-TH/2);ctx.lineTo(x+TW/2,y);ctx.lineTo(x,y+TH/2);ctx.lineTo(x-TW/2,y);ctx.closePath()}
function tile(x,y,type){const p=project(x,y),n=hash(x+':'+y);ctx.fillStyle=colors[type]||colors.plains;diamondPath(p.x,p.y);ctx.fill();
  ctx.save();diamondPath(p.x,p.y);ctx.clip();
  for(let i=0;i<24;i++){const xx=p.x-27+(n+i*19)%54,yy=p.y-12+(n*i*7+i*11)%24;ctx.fillStyle=i%3===0?'#e1d69a':i%3===1?'#617c4b':'#344f37';ctx.globalAlpha=.14;ctx.fillRect(xx,yy,3,2)}ctx.globalAlpha=1;ctx.restore();
  if(type==='river'||type==='lake'){ctx.strokeStyle='#a8d8df';ctx.globalAlpha=.55;ctx.lineWidth=2;for(let i=-1;i<=1;i++){ctx.beginPath();ctx.moveTo(p.x-18,p.y+i*6);ctx.lineTo(p.x+17,p.y+i*6);ctx.stroke()}ctx.globalAlpha=1}
  if(type==='hills'){ctx.fillStyle='#c3a977';ctx.beginPath();ctx.moveTo(p.x-21,p.y+5);ctx.lineTo(p.x,p.y-15);ctx.lineTo(p.x+22,p.y+5);ctx.closePath();ctx.fill();ctx.fillStyle='#75694d';ctx.beginPath();ctx.moveTo(p.x,p.y-15);ctx.lineTo(p.x+22,p.y+5);ctx.lineTo(p.x+9,p.y+8);ctx.closePath();ctx.fill()}
  if(type==='mountain'){
    const elevation=elevationGrid[x+','+y]||.7,peakHeight=58+elevation*92;
    ctx.fillStyle='rgba(20,27,22,.38)';ctx.beginPath();ctx.ellipse(p.x+10,p.y+10,39,11,0,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#303d3b';ctx.beginPath();ctx.moveTo(p.x-39,p.y+8);ctx.lineTo(p.x-24,p.y-peakHeight*.42);ctx.lineTo(p.x-8,p.y-peakHeight);ctx.lineTo(p.x+8,p.y-peakHeight*.64);ctx.lineTo(p.x+21,p.y-peakHeight*.9);ctx.lineTo(p.x+43,p.y+8);ctx.closePath();ctx.fill();
    ctx.fillStyle='#77827c';ctx.beginPath();ctx.moveTo(p.x-39,p.y+8);ctx.lineTo(p.x-24,p.y-peakHeight*.42);ctx.lineTo(p.x-8,p.y-peakHeight);ctx.lineTo(p.x+1,p.y-peakHeight*.45);ctx.lineTo(p.x-10,p.y-peakHeight*.34);ctx.lineTo(p.x-22,p.y+8);ctx.closePath();ctx.fill();
    ctx.fillStyle='#4b5752';ctx.beginPath();ctx.moveTo(p.x+1,p.y-peakHeight*.45);ctx.lineTo(p.x+21,p.y-peakHeight*.9);ctx.lineTo(p.x+43,p.y+8);ctx.lineTo(p.x+10,p.y+4);ctx.closePath();ctx.fill();
    ctx.fillStyle='#e3e3d8';ctx.beginPath();ctx.moveTo(p.x-8,p.y-peakHeight);ctx.lineTo(p.x+1,p.y-peakHeight*.45);ctx.lineTo(p.x-9,p.y-peakHeight*.58);ctx.lineTo(p.x-17,p.y-peakHeight*.42);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(p.x+21,p.y-peakHeight*.9);ctx.lineTo(p.x+30,p.y-peakHeight*.56);ctx.lineTo(p.x+20,p.y-peakHeight*.64);ctx.lineTo(p.x+12,p.y-peakHeight*.48);ctx.closePath();ctx.fill();
  }
  if(type==='marsh'){ctx.strokeStyle='#536c46';ctx.lineWidth=2;for(let i=-2;i<=2;i++){ctx.beginPath();ctx.moveTo(p.x+i*7,p.y+4);ctx.lineTo(p.x+i*7-2,p.y-10);ctx.stroke()}}
  ctx.strokeStyle='rgba(27,48,29,.13)';ctx.lineWidth=1;diamondPath(p.x,p.y);ctx.stroke()}
function drawTree(x,y,s=1,n=0){ctx.fillStyle='rgba(20,25,16,.25)';ctx.beginPath();ctx.ellipse(x+4*s,y+8*s,13*s,5*s,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#57432d';ctx.fillRect(x-3*s,y-1*s,6*s,17*s);ctx.fillStyle='#244a31';ctx.beginPath();ctx.ellipse(x,y-12*s,12*s,17*s,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#477b45';ctx.beginPath();ctx.ellipse(x-4*s,y-17*s,9*s,12*s,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#789b51';ctx.beginPath();ctx.ellipse(x+3*s,y-22*s,5*s,7*s,0,0,Math.PI*2);ctx.fill()}
function drawAnimal(a){
  const p=project(a.x,a.y),phase=performance.now()/150+a.x*1.7+a.y,step=Math.sin(phase)*1.3;
  const size=a.species==='rabbit'?.62:a.species==='boar'?1.05:1;
  ctx.save();ctx.translate(p.x,p.y);ctx.scale(size,size);
  ctx.fillStyle='rgba(18,24,17,.32)';ctx.beginPath();ctx.ellipse(2,7,13,4,0,0,Math.PI*2);ctx.fill();
  if(a.species==='deer'){
    ctx.fillStyle='#98704b';ctx.beginPath();ctx.ellipse(0,-3,10,6,-.08,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.ellipse(9,-9,4,5,-.25,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#57412e';ctx.fillRect(-6,1+step,2,8);ctx.fillRect(4,1-step,2,8);
    ctx.strokeStyle='#6d5138';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(10,-13);ctx.lineTo(12,-19);ctx.lineTo(15,-21);ctx.moveTo(12,-18);ctx.lineTo(9,-22);ctx.stroke();
    ctx.fillStyle='#e8d7b4';ctx.beginPath();ctx.arc(10,-10,1,0,Math.PI*2);ctx.fill();
  }else if(a.species==='boar'){
    ctx.fillStyle='#66503b';ctx.beginPath();ctx.ellipse(0,-2,12,7,0,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.ellipse(10,0,5,4,0,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#d5c49a';ctx.beginPath();ctx.moveTo(10,2);ctx.lineTo(14,3);ctx.lineTo(11,5);ctx.fill();
    ctx.fillStyle='#47382c';ctx.fillRect(-6,3+step,2,6);ctx.fillRect(5,3-step,2,6);
  }else{
    ctx.fillStyle='#9c9277';ctx.beginPath();ctx.ellipse(0,0,7,5,0,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.ellipse(5,-5,4,4,0,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#b9aa8c';ctx.beginPath();ctx.moveTo(2,-8);ctx.lineTo(1,-16);ctx.lineTo(5,-9);ctx.moveTo(6,-8);ctx.lineTo(10,-15);ctx.lineTo(9,-7);ctx.fill();
    ctx.fillStyle='#716957';ctx.fillRect(-3,3+step,2,5);ctx.fillRect(3,3-step,2,5);
  }
  ctx.restore();
}
function drawCamp(s){const p=project(s.x,s.y),x=p.x,y=p.y;ctx.fillStyle='rgba(20,24,18,.32)';ctx.beginPath();ctx.ellipse(x,y+10,28,10,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#69472e';ctx.beginPath();ctx.moveTo(x-24,y-5);ctx.lineTo(x,y-27);ctx.lineTo(x+25,y-5);ctx.lineTo(x+18,y+12);ctx.lineTo(x-18,y+12);ctx.closePath();ctx.fill();ctx.fillStyle='#a58a5d';ctx.beginPath();ctx.moveTo(x-24,y-5);ctx.lineTo(x,y-27);ctx.lineTo(x,y+5);ctx.lineTo(x-18,y+12);ctx.closePath();ctx.fill();ctx.fillStyle='#392b20';ctx.fillRect(x-5,y-1,10,13);ctx.fillStyle='#e2a34d';ctx.beginPath();ctx.arc(x-33,y+6,5,0,Math.PI*2);ctx.fill();ctx.fillStyle='#f4e6bd';ctx.font='bold 10px monospace';ctx.textAlign='center';ctx.fillText(s.name.toUpperCase(),x,y-34)}
function drawSpeechBubble(c,x,y){
  const bubble=speechBubbles.get(c.id);if(!bubble)return;
  const remaining=bubble.until-performance.now();if(remaining<=0){speechBubbles.delete(c.id);return}
  const text=bubble.text, maxWidth=190, lines=[];ctx.save();ctx.font='12px system-ui';
  const words=text.split(/\\s+/);let line='';
  for(const word of words){const candidate=line?line+' '+word:word;if(ctx.measureText(candidate).width>maxWidth&&line){lines.push(line);line=word}else line=candidate}
  if(line)lines.push(line);
  const shown=lines.slice(0,4);if(lines.length>4)shown[3]=shown[3].replace(/[.,;:!?]?$/,'…');
  const width=Math.min(maxWidth,Math.max(78,...shown.map(t=>ctx.measureText(t).width)))+22;
  const height=shown.length*16+16, bx=x-width/2, by=y-76-height;
  ctx.shadowColor='rgba(0,0,0,.35)';ctx.shadowBlur=8;ctx.fillStyle='#fff7df';
  ctx.beginPath();ctx.moveTo(bx+8,by);ctx.lineTo(bx+width-8,by);ctx.quadraticCurveTo(bx+width,by,bx+width,by+8);ctx.lineTo(bx+width,by+height-8);ctx.quadraticCurveTo(bx+width,by+height,bx+width-8,by+height);ctx.lineTo(x+7,by+height);ctx.lineTo(x,by+height+9);ctx.lineTo(x-7,by+height);ctx.lineTo(bx+8,by+height);ctx.quadraticCurveTo(bx,by+height,bx,by+height-8);ctx.lineTo(bx,by+8);ctx.quadraticCurveTo(bx,by,bx+8,by);ctx.closePath();ctx.fill();
  ctx.shadowBlur=0;ctx.fillStyle='#283326';ctx.textAlign='center';ctx.font='12px system-ui';
  shown.forEach((t,i)=>ctx.fillText(t,x,by+19+i*16));
  ctx.restore();
}
function drawCitizen(c){const v=visualPositions.get(c.id);const moving=!!v?.from;const stride=moving?Math.sin(performance.now()/90)*2:0;const p=v?.from?(()=>{const t=Math.min(1,(performance.now()-v.started)/v.duration),e=t*t*(3-2*t);if(t>=1){visualPositions.set(c.id,v.to);return v.to}return {x:v.from.x+(v.to.x-v.from.x)*e,y:v.from.y+(v.to.y-v.from.y)*e}})():(v||{x:c.x,y:c.y});const pos=project(p.x,p.y),x=pos.x,y=pos.y,female=c.gender==='female',skin=['#b98262','#c99572','#a87356','#d1a17c'][hash(c.id)%4],cloth=female?'#8b684c':'#526b45';
  ctx.fillStyle='rgba(20,23,17,.38)';ctx.beginPath();ctx.ellipse(x,y+7,10,5,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#413226';ctx.fillRect(x-5,y-1+stride,4,9);ctx.fillRect(x+2,y-1-stride,4,9);
  ctx.fillStyle=cloth;ctx.beginPath();ctx.moveTo(x-8,y-7);ctx.lineTo(x+8,y-7);ctx.lineTo(x+10,y+3);ctx.lineTo(x,y+8);ctx.lineTo(x-10,y+3);ctx.closePath();ctx.fill();
  ctx.fillStyle=skin;ctx.beginPath();ctx.ellipse(x,y-12,6.5,8,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle=female?'#33271f':'#29251e';ctx.beginPath();ctx.arc(x,y-15,7,Math.PI,Math.PI*2);ctx.fill();ctx.fillRect(x-7,y-15,3,8);ctx.fillRect(x+4,y-15,3,8);
  if(selected===c.id){ctx.strokeStyle='#f0d48a';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y+1,14,20,0,0,Math.PI*2);ctx.stroke()}
  ctx.font='11px system-ui';ctx.textAlign='center';const label=c.name,w=ctx.measureText(label).width+10;ctx.fillStyle='rgba(31,34,24,.85)';ctx.fillRect(x-w/2,y+13,w,14);ctx.fillStyle='#f3e8cd';ctx.fillText(label,x,y+24);const action=(c.mind?.last_action||'OBSERVE').toUpperCase();ctx.font='bold 8px ui-monospace,monospace';const actionWidth=Math.max(42,ctx.measureText(action).width+12);ctx.fillStyle='rgba(18,28,20,.9)';ctx.fillRect(x-actionWidth/2,y-43,actionWidth,12);ctx.strokeStyle='rgba(231,198,111,.7)';ctx.strokeRect(x-actionWidth/2,y-43,actionWidth,12);ctx.fillStyle='#f0d48a';ctx.fillText(action,x,y-34);drawSpeechBubble(c,x,y)}
function render(){if(!state)return;if(terrainDirty){const screenCtx=ctx;ctx=terrainCtx;ctx.clearRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#6d8b54';ctx.fillRect(0,0,canvas.width,canvas.height);const tiles=[...state.tiles].sort((a,b)=>(a.x+a.y)-(b.x+b.y));for(const t of tiles)tile(t.x,t.y,t.terrain);ctx=screenCtx;terrainDirty=false}ctx.clearRect(0,0,canvas.width,canvas.height);ctx.drawImage(terrainCanvas,0,0);
  const objects=[...state.tiles.filter(t=>t.terrain==='forest').flatMap(t=>[0,1].map(i=>({kind:'tree',item:{x:project(t.x,t.y).x+(i-1)*13,y:project(t.x,t.y).y+3+(i%2)*4,scale:.72+((hash(t.x+':'+t.y+i)%70)/100),seed:hash(t.x+':'+t.y)+i},x:t.x,y:t.y}))),...state.settlements.map(s=>({kind:'camp',item:s,x:s.x,y:s.y})),...state.wildlife.map(a=>({kind:'wildlife',item:a,x:a.x,y:a.y})),...state.citizens.map(c=>({kind:'citizen',item:c,x:c.x,y:c.y}))].sort((a,b)=>(a.x+a.y)-(b.x+b.y)||a.x-b.x);
  for(const o of objects){if(o.kind==='camp')drawCamp(o.item);else if(o.kind==='tree')drawTree(o.item.x,o.item.y,o.item.scale,o.item.seed);else if(o.kind==='wildlife')drawAnimal(o.item);else drawCitizen(o.item)}
  // Time-of-day lighting: dawn, daylight, warm dusk and dark night.
  const minuteOfDay=(state.hour||0)*60+(state.minute||0);
  const daylight=Math.max(0,Math.min(1,(minuteOfDay-330)/90,(1110-minuteOfDay)/90));
  const nightAlpha=0.58*(1-daylight);
  if(nightAlpha>0.01){ctx.fillStyle='rgba(13,22,48,'+nightAlpha.toFixed(3)+')';ctx.fillRect(0,0,canvas.width,canvas.height)}
  if(minuteOfDay>=1020&&minuteOfDay<1200){ctx.fillStyle='rgba(210,112,61,.10)';ctx.fillRect(0,0,canvas.width,canvas.height)}
  if(minuteOfDay>=300&&minuteOfDay<420){ctx.fillStyle='rgba(231,164,91,.09)';ctx.fillRect(0,0,canvas.width,canvas.height)}
  applyTransform()}
function drawWeather(){
  const c=weatherCtx;
  c.clearRect(0,0,weatherCanvas.width,weatherCanvas.height);
  if(!state)return;
  const w=(state.weather||'fair').toLowerCase(),now=performance.now();
  if(w==='rain'||w==='storm'){
    c.save();
    c.strokeStyle=w==='storm'?'rgba(224,240,248,.9)':'rgba(218,239,245,.88)';
    c.lineWidth=w==='storm'?1.5:1.2;
    c.lineCap='round';
    const drift=now/(w==='storm'?20:27);
    const count=w==='storm'?480:350;
    for(let i=0;i<count;i++){
      const x=(i*97+drift*2.8)%weatherCanvas.width;
      const y=(i*53+drift*5.2)%weatherCanvas.height;
      c.beginPath();c.moveTo(x,y);c.lineTo(x-(w==='storm'?4:3),y+(w==='storm'?8:6));c.stroke();
    }
    if(w==='storm'){c.fillStyle='rgba(20,31,45,.17)';c.fillRect(0,0,weatherCanvas.width,weatherCanvas.height)}
    c.restore();
  }else if(w==='snow'){
    c.save();c.fillStyle='rgba(245,249,247,.85)';
    for(let i=0;i<220;i++){const x=(i*83+Math.sin(now/800+i)*12)%weatherCanvas.width,y=(i*47+now/70)%weatherCanvas.height;c.beginPath();c.arc(x,y,1.8,0,Math.PI*2);c.fill()}
    c.restore();
  }else if(w==='harmattan'){
    c.save();c.fillStyle='rgba(194,157,102,.16)';c.fillRect(0,0,weatherCanvas.width,weatherCanvas.height);
    for(let i=0;i<420;i++){const x=(i*71+now/24)%weatherCanvas.width,y=(i*43+Math.sin(now/900+i)*18)%weatherCanvas.height;c.fillStyle='rgba(226,197,145,.38)';c.fillRect(x,y,2+(i%3),1+(i%2))}
    c.restore();
  }else if(w==='drought'||w==='cloudy'){
    c.fillStyle=w==='drought'?'rgba(222,154,73,.10)':'rgba(75,88,91,.10)';
    c.fillRect(0,0,weatherCanvas.width,weatherCanvas.height);
  }
}
function applyTransform(){worldEl.style.transform=`translate(${offset.x}px,${offset.y}px) scale(${scale})`;document.getElementById('zoomlevel').textContent=Math.round(scale*100)+'%'}
function fit(){const r=viewport.getBoundingClientRect();scale=Math.min(.95,Math.max(.18,Math.min((r.width-24)/3520,(r.height-125)/1900)));offset={x:r.width/2-2456*scale,y:r.height/2-1000*scale};applyTransform()}
function currentVisualPosition(id,fallback){const v=visualPositions.get(id);if(!v)return {x:fallback.x,y:fallback.y};if(!v.from)return v;const t=Math.min(1,(performance.now()-v.started)/v.duration),e=t*t*(3-2*t);if(t>=1){visualPositions.set(id,v.to);return v.to}return {x:v.from.x+(v.to.x-v.from.x)*e,y:v.from.y+(v.to.y-v.from.y)*e}}
function updatePanels(){if(!state)return;const wildlifeCount=document.getElementById('wildlife-count');if(wildlifeCount)wildlifeCount.textContent='WILDLIFE · '+(state.wildlife||[]).length+' ANIMALS';const c=state.citizens.find(x=>x.id===selected),sel=document.getElementById('selection'),details=document.getElementById('citizen-details');if(c){sel.innerHTML=`<div class="portrait">♟</div><div><b>${c.name}</b><small>${c.occupation.toUpperCase()} · ${c.settlement}</small></div>`;details.innerHTML=[['AGE',c.age],['LOCATION',c.x+', '+c.y],['FOOD',c.food+'%'],['THIRST',c.thirst+'%'],['SOCIAL',c.social+'%'],['REST',c.rest+'%'],['ACTIVITY',c.activity_target?'Walking to '+c.activity_target.join(', '):'At current location'],['INVENTORY',Object.entries(c.inventory||{}).map(([name,amount])=>name+' '+amount).join(', ')||'Empty'],['TOOLS',Object.entries(c.tools||{}).map(([name,count])=>name.replaceAll('_',' ')+' ×'+count).join(', ')||'None'],['MODEL GOALS',(c.mind?.goals||[]).join(' · ')||'No active need goals'],['MODEL EMOTION',Object.entries(c.mind?.emotions||{}).map(([name,value])=>name+' '+Math.round(value*100)+'%').join(' · ')||'Not available'],['MEMORY RECORDS',c.mind?.memory_count??0],['LAST CHOICE',c.mind?.last_action||'No decision yet'],['DECISION REASONS',(c.mind?.decision_reasoning||[]).join(' · ')||'No recorded explanation']].map(([a,b])=>`<div class="detail-row"><span>${a}</span><b>${b}</b></div>`).join('')}else{sel.innerHTML='<div class="portrait">✦</div><div><b>THE FIRST DAWN</b><small>Select a person to inspect them.</small></div>';details.innerHTML='<p>Two people begin with almost nothing. Watch their needs, choices, memories and skills change over time.</p>'}document.getElementById('settlements').innerHTML=state.settlements.map(s=>`<div class="settlement"><strong>${s.name}</strong><small>POPULATION ${s.population} · FOOD ${s.food} · WOOD ${s.timber} · STONE ${s.stone}</small><small>STORAGE ${s.storage_used}/${s.storage_capacity??"∞"} · BUILDINGS ${Object.entries(s.buildings||{}).map(([name,count])=>name+" "+count).join(", ")||"none"} · CROPS ${(s.farm_plots||[]).map(p=>Math.round(p.growth*20)+"%").join(", ")||"none"}</small></div>`).join('');document.getElementById('settlement-count').textContent=String(state.settlements.length).padStart(2,'0');const date=`DAY ${String(state.day).padStart(2,'0')} · ${String(state.hour).padStart(2,'0')}:${String(state.minute||0).padStart(2,'0')}`;document.getElementById('date').textContent=date;document.getElementById('dock-date').textContent=date;document.getElementById('season').textContent=state.season.toUpperCase()+' · '+(state.weather||'fair').toUpperCase()+' · '+(state.temperature_c??20)+'°C';const weatherMode=document.getElementById('weather-mode');if(weatherMode)weatherMode.textContent=(state.weather_mode||'natural').toUpperCase();document.querySelectorAll('[data-weather]').forEach(button=>button.classList.toggle('selected',button.dataset.weather===state.weather&&state.weather_mode==='god'));document.getElementById('runstate').textContent=running?'RUNNING':'PAUSED'}
function addEvents(items){const box=document.getElementById('events');for(const e of items){
  if(e.category==='dialogue'){
    const split=e.description.indexOf(': ');
    if(split>0){const speaker=e.description.slice(0,split),spoken=e.description.slice(split+2).replace(/^[“"]|[”"]$/g,'');
      const citizen=state?.citizens.find(person=>person.name===speaker);
      if(citizen)speechBubbles.set(citizen.id,{text:spoken,until:performance.now()+5200});
    }
  }const el=document.createElement('div');el.className='event';const tm=document.createElement('time');tm.textContent=`DAY ${e.day} · ${String(e.hour).padStart(2,'0')}:00`;const tag=document.createElement('em');tag.textContent=e.category;el.append(tm,tag,document.createTextNode(' · '+e.description));box.prepend(el)}while(box.children.length>35)box.lastChild.remove()}
async function refresh(){try{const r=await fetch('/api/state');if(!r.ok)throw Error();const next=await r.json();const now=performance.now();const previous=new Map((state?.citizens||[]).map(c=>[c.id,currentVisualPosition(c.id,c)]));setWorldState(next);for(const c of next.citizens){const from=previous.get(c.id);if(!from){visualPositions.set(c.id,{x:c.x,y:c.y});continue}if(from.x!==c.x||from.y!==c.y){visualPositions.set(c.id,{from,to:{x:c.x,y:c.y},started:now,duration:720})}}render();updatePanels();const fresh=next.events.filter(e=>e.index>=lastEventIndex);if(fresh.length){addEvents(fresh);lastEventIndex=Math.max(lastEventIndex,...fresh.map(e=>e.index+1))}}catch(e){document.getElementById('runstate').textContent='OFFLINE'}}
let tickInProgress=false,simulationTimer=null;
async function tick(){
  if(tickInProgress)return;
  tickInProgress=true;
  const status=document.getElementById('runstate');
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),20000);
  status.textContent='TICKING…';
  try{
    const response=await fetch('/api/tick',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({minutes:speed}),signal:controller.signal});
    if(!response.ok){let detail='HTTP '+response.status;try{const body=await response.json();detail=body.error||detail}catch(_){}throw new Error(detail)}
    const next=await response.json();
    const now=performance.now(),previous=new Map((state?.citizens||[]).map(c=>[c.id,currentVisualPosition(c.id,c)]));
    setWorldState(next);
    for(const c of next.citizens){const from=previous.get(c.id);if(!from){visualPositions.set(c.id,{x:c.x,y:c.y});continue}if(from.x!==c.x||from.y!==c.y)visualPositions.set(c.id,{from,to:{x:c.x,y:c.y},started:now,duration:720})}
    render();updatePanels();
    const fresh=next.events.filter(e=>e.index>=lastEventIndex);if(fresh.length){addEvents(fresh);lastEventIndex=Math.max(lastEventIndex,...fresh.map(e=>e.index+1))}
    status.textContent=running?'RUNNING':'PAUSED';
  }catch(error){
    running=false;document.getElementById('play').textContent='▶';
    status.textContent=error.name==='AbortError'?'ERROR: tick timed out (20s)':'ERROR: '+String(error.message||error).slice(0,48);
  }finally{clearTimeout(timeout);tickInProgress=false;if(running){clearTimeout(simulationTimer);simulationTimer=setTimeout(()=>tick(),1000)}}
}
document.getElementById('weather-controls').addEventListener('click',async event=>{const button=event.target.closest('[data-weather]');if(!button)return;button.disabled=true;try{const response=await fetch('/api/god/weather',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({weather:button.dataset.weather})});const result=await response.json();if(!response.ok)throw new Error(result.error||'Weather command failed');setWorldState(result);render();updatePanels()}catch(error){document.getElementById('runstate').textContent='GOD POWER ERROR';}finally{button.disabled=false}});
document.getElementById('play').addEventListener('click',()=>{
  running=!running;
  document.getElementById('play').textContent=running?'Ⅱ':'▶';
  updatePanels();
  if(running){clearTimeout(simulationTimer);tick();}else{clearTimeout(simulationTimer)}
});
document.getElementById('step').addEventListener('click',()=>tick());
document.getElementById('speed').addEventListener('click',()=>{speed=speed===1?4:speed===4?12:1;document.getElementById('speed').textContent=speed+'×'});
document.getElementById('zoomin').onclick=()=>{scale=Math.min(2,scale*1.2);applyTransform()};document.getElementById('zoomout').onclick=()=>{scale=Math.max(.25,scale/1.2);applyTransform()};document.getElementById('reset').onclick=fit;
const panel=document.getElementById('info-panel');document.getElementById('info-toggle').onclick=()=>panel.classList.toggle('hidden');document.getElementById('info-close').onclick=()=>panel.classList.add('hidden');
document.getElementById('god-mode').onclick=()=>{panel.classList.remove('hidden');document.getElementById('weather-controls').scrollIntoView({behavior:'smooth',block:'center'});};
document.getElementById('inspect-mode').onclick=()=>{mode='inspect';document.querySelectorAll('.dock-button').forEach(b=>b.classList.remove('active'));document.getElementById('inspect-mode').classList.add('active');panel.classList.add('hidden')};
document.getElementById('people-mode').onclick=()=>{mode='people';document.querySelectorAll('.dock-button').forEach(b=>b.classList.remove('active'));document.getElementById('people-mode').classList.add('active');panel.classList.remove('hidden');document.getElementById('selection').scrollIntoView({block:'nearest'})};
document.getElementById('chronicle-mode').onclick=()=>{mode='chronicle';document.querySelectorAll('.dock-button').forEach(b=>b.classList.remove('active'));document.getElementById('chronicle-mode').classList.add('active');panel.classList.remove('hidden');document.getElementById('events').scrollIntoView({block:'nearest'})};
viewport.addEventListener('pointerdown',e=>{pointerStart={x:e.clientX,y:e.clientY};drag={x:e.clientX-offset.x,y:e.clientY-offset.y};viewport.classList.add('dragging');viewport.setPointerCapture(e.pointerId)});viewport.addEventListener('pointermove',e=>{if(drag){offset={x:e.clientX-drag.x,y:e.clientY-drag.y};applyTransform()}});viewport.addEventListener('pointerup',e=>{if(!drag)return;const dx=e.clientX-pointerStart.x,dy=e.clientY-pointerStart.y;if(Math.abs(dx)<5&&Math.abs(dy)<5){const r=viewport.getBoundingClientRect(),x=(e.clientX-r.left-offset.x)/scale,y=(e.clientY-r.top-offset.y)/scale;const wx=x-2200,wy=y-110,ix=(wx/32+wy/16)/2,iy=(wy/16-wx/32)/2;const c=state?.citizens.find(z=>Math.abs(z.x-ix)<.45&&Math.abs(z.y-iy)<.45);if(c){selected=c.id;render();updatePanels();panel.classList.remove('hidden')}}drag=null;pointerStart=null;viewport.classList.remove('dragging')});viewport.addEventListener('wheel',e=>{e.preventDefault();const old=scale;scale=Math.max(.25,Math.min(2,scale*(e.deltaY<0?1.12:.89)));const r=viewport.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;offset.x=mx-(mx-offset.x)*scale/old;offset.y=my-(my-offset.y)*scale/old;applyTransform()},{passive:false});
window.addEventListener('keydown',e=>{if(['ArrowUp','w','W'].includes(e.key))offset.y+=25;else if(['ArrowDown','s','S'].includes(e.key))offset.y-=25;else if(['ArrowLeft','a','A'].includes(e.key))offset.x+=25;else if(['ArrowRight','d','D'].includes(e.key))offset.x-=25;else return;applyTransform()});window.addEventListener('resize',fit);fit();refresh();setInterval(refresh,8000);

let lastVisualFrame=0;function animateCitizens(now){if(state&&now-lastVisualFrame>=160){render();drawWeather();lastVisualFrame=now}requestAnimationFrame(animateCitizens)}
requestAnimationFrame(animateCitizens);
