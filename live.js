/* Live friends map: a private group on Firestore. Positions are encrypted on the phone with a key that exists only in the invite link. */
(()=>{const ON=typeof LIVE!=='undefined'&&LIVE&&window.crypto?.subtle&&isSecureContext;$('lv').hidden=!ON;
const KG='sc-group',KS='sc-live',KD='sc-live-del',H12=12*36e5;
const hex=n=>[...crypto.getRandomValues(new Uint8Array(n))].map(b=>b.toString(16).padStart(2,'0')).join('');
const b64=u=>btoa(String.fromCharCode(...u)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),un64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
let grp=load(KG,null),key=null,watch=null,pos=null,sent=null,note='',busy=false,n=1,nextPoll=0;
const good=g=>g&&/^[0-9a-f]{32}$/.test(g.id)&&/^[\w-]{43}$/.test(g.key)&&/^[0-9a-f]{16}$/.test(g.me);if(!good(grp))grp=null;
const url=(g,m)=>`https://firestore.googleapis.com/v1/projects/${encodeURIComponent(LIVE.projectId)}/databases/(default)/documents/groups/${g}/members${m?'/'+m:''}?key=${encodeURIComponent(LIVE.apiKey)}`;
const call=async(u,o={})=>{const r=await fetch(u,{...o,signal:AbortSignal.timeout?.(12000)});if(!r.ok)throw Error('live '+r.status);return r.json()};
const getKey=async()=>key||(key=await crypto.subtle.importKey('raw',un64(grp.key),'AES-GCM',false,['encrypt','decrypt']));
async function seal(o){const iv=crypto.getRandomValues(new Uint8Array(12)),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await getKey(),new TextEncoder().encode(JSON.stringify(o)))),a=new Uint8Array(12+c.length);a.set(iv);a.set(c,12);return b64(a)}
async function open(s){const a=un64(s);return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:a.slice(0,12)},await getKey(),a.slice(12))))}
const sharing=()=>{const s=load(KS,0);return grp&&s&&Date.now()-s<H12?s:0};
async function push(first){if(!pos||!sharing()||busy)return;const far=!sent||M.hypot((pos.la-sent.la)*111200,(pos.lo-sent.lo)*111200*M.cos(pos.la*M.PI/180))>15;if(!first&&!far&&Date.now()-sent.at<18e4)return;busy=true;
 const g=grp;try{const p={...pos,name:get('sc-name')||'A friend'};await call(url(g.id,g.me),{method:'PATCH',body:JSON.stringify({fields:{c:{stringValue:await seal(p)},x:{timestampValue:new Date(sharing()+H12).toISOString()}}})});
  if(grp!==g||!sharing()){await erase(g)}else{sent=pos;note=''}}catch(e){console.warn(e);note='Your position was not sent. Trying again.'}busy=false;draw()}
/* a deletion that fails, for example without signal, is kept and tried again until it works */
async function erase(g){if(g)set(KD,JSON.stringify([...load(KD,[]).filter(d=>d.me!==g.me),{id:g.id,me:g.me}]));for(const d of load(KD,[])){try{await call(url(d.id,d.me),{method:'DELETE'});set(KD,JSON.stringify(load(KD,[]).filter(v=>v.me!==d.me)))}catch(e){console.warn(e);return false}}return true}
async function poll(){if(!grp)return;const g=grp;try{const j=await call(url(g.id)+'&pageSize=40'),L=[];for(const d of j.documents||[]){const id=d.name.split('/').pop();if(Date.parse(d.fields?.x?.timestampValue)<Date.now()){call(url(g.id,id),{method:'DELETE'}).catch(()=>{});continue}if(id===g.me)continue;
   try{const p=await open(d.fields.c.stringValue);if(isFinite(p.la)&&isFinite(p.lo)&&Date.now()-p.at<H12)L.push({la:+p.la,lo:+p.lo,at:M.min(+p.at,Date.now()),name:String(p.name).trim().slice(0,20)||'A friend',id:'g-'+id,live:1})}catch{}}
  if(grp!==g)return;n=(j.documents||[]).length||1;LP=L;for(const p of L){const k=load('sc-pals',[]);if(!k.includes(p.name))set('sc-pals',JSON.stringify([...k,p.name]))}if(/^Friends/.test(note))note=''}catch(e){console.warn(e);note='Friends’ positions could not be updated. Trying again.'}
 tell();draw();if(!$('friends').classList.contains('off'))people()}
function tell(){$('map').firstChild?.contentWindow?.postMessage({pals:LP},location.origin)}
addEventListener('message',e=>{if(e.origin===location.origin&&e.data?.hi)tell()});
function track(){if(watch!=null||!sharing())return;watch=navigator.geolocation.watchPosition(p=>{const f=!pos;pos={la:+p.coords.latitude.toFixed(5),lo:+p.coords.longitude.toFixed(5),at:Date.now()};if(/GPS|Location/.test(note))note='';if(f)push(true);else draw()},e=>{note=bad(e);if(e.code===1)stop(false);draw()},{enableHighAccuracy:true,maximumAge:5000,timeout:30000})}
async function stop(tidy=true){if(watch!=null)navigator.geolocation.clearWatch(watch);watch=pos=sent=null;const was=sharing()||load(KS,0);set(KS,'0');if(was&&grp){const ok=await erase(grp);if(tidy)note=ok?'You stopped sharing. Your position is deleted.':'You stopped sharing. Your last position will be deleted when you have signal.'}draw()}
/* 30 s between updates, longer for big groups to stay inside the free limits */
const every=()=>M.max(30,n*n*.8)*1000;
function tick(){if(!ON||document.visibilityState!=='visible')return;if(load(KS,0)&&!sharing())stop();if(!grp)return;if(sharing()){track();push()}if(Date.now()>=nextPoll){nextPoll=Date.now()+every();poll()}}
function draw(){if(!ON)return;const s=sharing(),h=grp?`<p class="help">${s?`<b>You are sharing your location.</b> ${sent?'Last sent '+ago(sent.at)+'.':'Finding you…'} It stops by itself after 12 hours.`:'<b>You are not sharing your location.</b> You can still see friends who are.'}</p>${s?'<button class="alt" data-l="stop">Stop sharing</button>':'<button class="big" data-l="start" style="margin-top:12px">Share my location live</button>'}<button class="alt" data-l="invite">Invite a friend</button><button class="alt" data-l="leave">Leave the group</button><p class="help">Positions update only while the app is open on the screen. A locked phone sends nothing, so check the time next to a name. Do not rely on this for rescue. In an accident, call 112.</p>`
  :'<p class="help">See each other move on the map. Create a group, then send the invite link to your friends. Nobody’s location is shared until they choose it.</p><button class="big" data-l="new" style="margin-top:12px">Create a group</button>';if($('lg').dataset.h!==h){$('lg').dataset.h=h;$('lg').innerHTML=h}if($('ln').dataset.n!==note){$('ln').dataset.n=note;$('ln').textContent=note}}
const invite=()=>new URL(`./#join=${grp.id}.${grp.key}`,location.href).href;
window.joinGroup=h=>{const m=h.match(/^join=([0-9a-f]{32})\.([\w-]{43})$/);if(!m||!ON)return null;if(grp?.id===m[1])return'You are already in this group.';if(grp&&!confirm(T('Leave your group and join this one?')))return'You stayed in your group.';leave();grp={id:m[1],key:m[2],me:hex(8)};set(KG,JSON.stringify(grp));key=null;nextPoll=0;note='';draw();tick();return'You joined the group. Tap Share my location live if you want them to see you.'};
function leave(){if(!grp)return;const g=grp;stop(false);grp=key=null;LP=[];set(KG,'null');tell();if(g)people()}
$('lg').onclick=async e=>{const k=e.target.closest('button')?.dataset.l;if(!k)return;
 if(k==='new'){if(!needName($('ln')))return;grp={id:hex(16),key:b64(crypto.getRandomValues(new Uint8Array(32))),me:hex(8)};key=null;set(KG,JSON.stringify(grp));note='Group created. Send the invite link to your friends.';nextPoll=0;draw();tick()}
 else if(k==='start'){if(!needName($('ln')))return;if(!navigator.geolocation){note=bad();return draw()}set(KD,JSON.stringify(load(KD,[]).filter(d=>d.me!==grp.me)));set(KS,JSON.stringify(Date.now()));note='';draw();track()}
 else if(k==='stop')stop();
 else if(k==='invite'){try{await shareLink(T('Join my ski group. Anyone with this link can see the group’s locations:'),invite(),$('ln'),'Done.')}catch(x){note=x?.name==='AbortError'?'Not sent.':'The link could not be shared. Tap the button again.';draw()}}
 else if(k==='leave'){if(!confirm(T('Leave this group? You need a new invite link to come back.')))return;leave();note='You left the group.';draw()}};
if(ON){draw();if(load(KD,[]).length)erase();setInterval(tick,5000);document.addEventListener('visibilitychange',tick);tick()}})();
