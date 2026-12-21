'use strict';
const $=id=>document.getElementById(id), colors={NORMAL:'#8fdb72',WARNING:'#ffb66d',CRITICAL:'#ff6b73',PAUSED:'#76b9f0'};
const readable=s=>String(s).replaceAll('_',' ').toLowerCase().replace(/\b\w/g,x=>x.toUpperCase());
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let state,selected='M-01',busy=false,angle=.58,zoom=1,drag=null;
const canvas=$('factory'), ctx=canvas.getContext('2d');
async function api(path,body){const response=await fetch(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const result=await response.json();if(!response.ok)throw Error(result.error||'Request failed');return result}
async function command(path,body){if(busy)return;busy=true; $('error').textContent='';toggle();try{state=await api(path,body);render()}catch(e){$('error').textContent=e.message}finally{busy=false;toggle()}}
function toggle(){const pending=state?.case?.status==='PENDING_APPROVAL';$('run').disabled=busy||pending||state?.machines.find(m=>m.id===selected)?.state==='PAUSED';$('reset').disabled=busy;$('approve').disabled=busy;$('reject').disabled=busy;$('machine').disabled=busy;$('scenario').disabled=busy;$('run').textContent=busy?'Working…':'▶ Run agent workflow'}
function select(id){selected=id;$('machine').value=id;render()}
$('machine').addEventListener('change',e=>select(e.target.value));
$('run').onclick=()=>command('/api/simulate',{machine:selected,scenario:$('scenario').value});
$('reset').onclick=()=>command('/api/reset',{});
$('approve').onclick=()=>command('/api/approval',{case_id:state.case.id,approved:true});
$('reject').onclick=()=>command('/api/approval',{case_id:state.case.id,approved:false});
function badge(el,value,label){el.className='status '+String(value).toLowerCase();el.textContent=label||readable(value)}
function render(){if(!state)return;
 const c=state.case, machines=state.machines, m=machines.find(x=>x.id===selected);
 $('clock').textContent='SIM +'+String(state.minute).padStart(2,'0')+'m';
 $('online').innerHTML=machines.filter(x=>x.state!=='PAUSED').length+'<span>/'+machines.length+'</span>';
 const alerts=machines.filter(x=>['WARNING','CRITICAL'].includes(x.state)).length;
 $('alerts').textContent=alerts;$('alertText').textContent=alerts?'Equipment requires attention':'No active abnormalities';
 $('pending').textContent=c?.status==='PENDING_APPROVAL'?'1':'0';$('count').textContent=state.memory.length===15?'15+':state.memory.length;
 $('machine').innerHTML=machines.map(x=>'<option value="'+esc(x.id)+'">'+esc(x.id+' · '+x.name)+'</option>').join('');$('machine').value=selected;
 $('machines').innerHTML=machines.map(x=>'<button class="machine '+(selected===x.id?'selected':'')+'" data-id="'+esc(x.id)+'"><div><small>'+esc(x.id+' · '+x.line)+'</small><strong>'+esc(x.name)+'</strong></div><span class="dot '+x.state.toLowerCase()+'" title="'+esc(x.state)+'"></span></button>').join('');
 document.querySelectorAll('.machine').forEach(b=>b.onclick=()=>select(b.dataset.id));
 if(c){badge($('caseBadge'),c.status);$('decision').innerHTML='<div class="decision-action">'+esc(readable(c.decision.action))+'</div><div class="decision-text">'+esc(c.machine+' · '+c.monitoring.summary)+'</div><p class="decision-text">'+esc(c.decision.rationale)+'</p><div class="source-chips">'+c.decision.source_ids.map(x=>'<span>'+esc(x)+'</span>').join('')+'<span>Prior incidents: '+c.decision.prior_incidents+'</span></div><div class="tiny">Advisor: '+esc(c.decision.advisor.mode)+(c.decision.advisor.text?' · '+esc(c.decision.advisor.text):' · deterministic policy')+'</div>';
 }else{badge($('caseBadge'),'normal','Awaiting run');$('decision').innerHTML='<div class="empty"><div class="empty-icon">◎</div><strong>No active incident</strong><p>Run a scenario to see the AI agents analyze readings and recommend the next action.</p></div>'}
 $('approveButtons').hidden=c?.status!=='PENDING_APPROVAL';
 const steps=[['Monitoring','Detect anomalies'],['Predictive','Forecast risk'],['Decision','Recommend action'],['Orchestration','Coordinate response']];
 $('agentSteps').innerHTML=steps.map((x,i)=>'<div class="agent-step '+(c?'done':'')+'"><div class="stepnum">'+(c?'✓':'0'+(i+1))+'</div><strong>'+x[0]+'</strong><small>'+x[1]+'</small></div>').join('');
 $('traceCount').textContent=(c?.trace.length||0)+' messages';
 $('trace').innerHTML=c?c.trace.map(e=>'<details class="event"><summary><span class="seq">'+String(e.sequence).padStart(2,'0')+'</span><div><b>'+esc(e.sender+' → '+e.receiver)+'</b><small>'+esc(e.summary)+'</small></div></summary><pre>'+esc(JSON.stringify(e.payload,null,2))+'</pre></details>').join(''):'<div class="empty small">Waiting for telemetry</div>';
 $('trendMachine').textContent=m.id+' · '+m.name;
 $('sensorCards').innerHTML=[['Temperature',m.reading.temperature,'°C'],['Vibration',m.reading.vibration,'mm/s'],['Motor speed',m.reading.rpm,'RPM']].map(([label,value,unit])=>'<div class="sensor-card"><small>'+label+'</small><strong>'+value+'</strong> <em>'+unit+'</em></div>').join('');
 if(c){badge($('risk'),c.prediction.risk==='high'?'critical':c.prediction.risk==='elevated'?'warning':'normal',readable(c.prediction.risk)+' · '+c.machine);$('forecast').innerHTML=c.prediction.forecasts.map(f=>'<div class="forecast-row"><span>'+esc(readable(f.metric))+'</span><strong>'+esc(f.minutes_to_critical===0?'Threshold crossed':f.minutes_to_critical===null?'No rising trend':f.minutes_to_critical+' min to critical')+'</strong></div>').join('')+'<div class="tiny">Linear estimate · not a failure probability</div>';$('sources').innerHTML=c.prediction.sources.map(s=>'<details><summary>'+esc(s.id+' · '+s.title)+'</summary>'+esc(s.text)+'</details>').join('')}
 else{badge($('risk'),'normal','No analysis');$('forecast').textContent='Run a scenario to generate a trend-based forecast.';$('sources').innerHTML=''}
 $('memory').innerHTML=state.memory.length?state.memory.map(x=>'<tr><td class="mono">'+esc(x.id)+'</td><td>'+esc(x.machine)+'</td><td>'+esc(state.scenarios[x.scenario])+'</td><td>'+esc(readable(x.action))+'</td><td><span class="status '+x.status.toLowerCase()+'">'+esc(readable(x.status))+'</span></td></tr>').join(''):'<tr><td colspan="5" style="color:#8ca0b2">No incidents recorded yet.</td></tr>';
 toggle(); drawFactory(); drawTrend();
}
function setupCanvas(c){const r=c.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2), w=Math.round(r.width*d),h=Math.round(r.height*d);if(c.width!==w||c.height!==h){c.width=w;c.height=h}const cx=c.getContext('2d');cx.setTransform(d,0,0,d,0,0);return [cx,r.width,r.height]}
function drawFactory(){if(!state)return;const [g,w,h]=setupCanvas(canvas);g.clearRect(0,0,w,h);const scale=Math.min(w/23,h/13)*zoom,ca=Math.cos(angle),sa=Math.sin(angle),cx=w/2,cy=h*.53;
 function p(x,y,z){const u=x*ca-z*sa,v=x*sa+z*ca;return [cx+u*scale,cy+v*scale*.52-y*scale,v]}
 function poly(pts,fill,stroke){g.beginPath();pts.forEach((a,i)=>i?g.lineTo(a[0],a[1]):g.moveTo(a[0],a[1]));g.closePath();g.fillStyle=fill;g.fill();if(stroke){g.strokeStyle=stroke;g.lineWidth=1;g.stroke()}}
 function line(a,b,color){g.beginPath();g.moveTo(...a.slice(0,2));g.lineTo(...b.slice(0,2));g.strokeStyle=color;g.lineWidth=1;g.stroke()}
 poly([p(-8.5,-.17,-5),p(8.5,-.17,-5),p(8.5,-.17,5),p(-8.5,-.17,5)],'#203846','#3c5a68');
 for(let i=-8;i<=8;i++)line(p(i,-.14,-5),p(i,-.14,5),'#294653');
 for(let i=-5;i<=5;i++)line(p(-8.5,-.14,i),p(8.5,-.14,i),'#294653');
 const faces=[];
 function box(x,y,z,sx,sy,sz,palette){const a=x-sx/2,b=x+sx/2,c=z-sz/2,d=z+sz/2,e=y,f=y+sy;
 const v=[[a,e,c],[b,e,c],[b,e,d],[a,e,d],[a,f,c],[b,f,c],[b,f,d],[a,f,d]].map(v=>p(...v));
 [[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]].forEach((idx,i)=>{const pts=idx.map(j=>v[j]);faces.push({pts,color:palette[i===4?0:i%2+1],depth:pts.reduce((a,q)=>a+q[2],0)/4,top:i===4,y:f})})}
 const metal=['#718b96','#45616d','#354e5a'],base=['#46616e','#273f4c','#1e3540'],dark=['#314a57','#223642','#1a2e38'];
 box(0,.03,1,14.2,.6,1.5,base);
 for(let x=-6.5;x<=6.5;x+=.7)box(x,.64,1,.12,.09,1.35,metal);
 for(let x=-6;x<=6;x+=3)box(x,.75,1,.65,.45,.7,['#d0a569','#9b7946','#785b37']);
 state.machines.forEach(m=>{const [x,,z]=m.pos; const col=colors[m.state];box(x,0,z,3.4,.35,2.8,base);box(x,.35,z,2.8,1.95,2.2,metal);box(x,.75,z+1.14,1.8,1.18,.13,dark);box(x+.9,1.05,z+1.23,.38,.65,.18,['#1e394b','#1c303a','#122732']);box(x,2.3,z,.55,.55,.55,[col,col,col]);box(x-1.1,.38,z+.55,.15,.35,.15,[col,col,col]);});
 faces.sort((a,b)=>a.depth-b.depth||a.y-b.y||Number(a.top)-Number(b.top));faces.forEach(f=>poly(f.pts,f.color,'#13293466'));
 state.machines.forEach(m=>{const [x,,z]=m.pos, a=p(x,3.1,z),col=colors[m.state],label=m.id+' · '+m.state;g.font='600 10px Segoe UI, sans-serif';const tw=g.measureText(label).width+16;g.fillStyle='#0c1721';g.strokeStyle=col;g.lineWidth=1;g.beginPath();g.roundRect(a[0]-tw/2,a[1]-21,tw,19,5);g.fill();g.stroke();g.fillStyle=col;g.textAlign='center';g.fillText(label,a[0],a[1]-8);if(selected===m.id){const q=p(x,.02,z);g.strokeStyle=col;g.lineWidth=1.4;g.beginPath();g.ellipse(q[0],q[1],scale*1.95,scale*.7,0,0,Math.PI*2);g.stroke()}});
}
function drawTrend(){if(!state)return;const c=$('trend'),[g,w,h]=setupCanvas(c);g.clearRect(0,0,w,h);const m=state.machines.find(x=>x.id===selected),rs=m.history,l=32,r=w-29,t=13,b=h-23;g.font='10px Segoe UI';g.textAlign='right';
 for(let i=0;i<=4;i++){const y=b-(b-t)*i/4;g.strokeStyle='#263949';g.beginPath();g.moveTo(l,y);g.lineTo(r,y);g.stroke();g.fillStyle='#9bb0bd';g.fillText(String(40+i*15),l-5,y+3);g.textAlign='left';g.fillText(String(i*2.5),r+4,y+3);g.textAlign='right'}
 function path(metric,min,max,col){g.strokeStyle=col;g.lineWidth=2;g.beginPath();rs.forEach((d,i)=>{const x=l+(r-l)*i/Math.max(1,rs.length-1),y=b-(b-t)*(d[metric]-min)/(max-min);i?g.lineTo(x,y):g.moveTo(x,y)});g.stroke()}
 path('temperature',40,100,'#ffb66d');path('vibration',0,10,'#76c8ee');
 g.textAlign='left';g.fillStyle='#849ba9';g.fillText('t '+rs[0].minute+'m',l,b+16);g.textAlign='right';g.fillText('t +'+rs.at(-1).minute+'m',r,b+16)
}
canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,angle};canvas.setPointerCapture(e.pointerId)});
canvas.addEventListener('pointermove',e=>{if(drag){angle=drag.angle+(e.clientX-drag.x)*.008;drawFactory()}});
canvas.addEventListener('pointerup',()=>drag=null);canvas.addEventListener('pointercancel',()=>drag=null);
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.min(1.7,Math.max(.65,zoom-e.deltaY*.001));drawFactory()},{passive:false});
new ResizeObserver(()=>{drawFactory();drawTrend()}).observe(canvas);
api('/api/state').then(s=>{state=s;render()}).catch(e=>$('error').textContent='Could not connect: '+e.message);
