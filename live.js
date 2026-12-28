/* One group for the day, on Firestore: last spots, what each person is doing and a meeting point. Everything is encrypted on the phone with a key that exists only in the invite link. */
(()=>{const ON=typeof LIVE!=='undefined'&&LIVE&&window.crypto?.subtle&&isSecureContext;$('lv').hidden=!ON;
const KG='sc-group',KS='sc-live',KD='sc-live-del',KP='sc-plan',KM='sc-meet',KY='sc-live-due',KL='sc-live-pos',KB='sc-live-seen',H12=12*36e5;
const hex=n=>[...crypto.getRandomValues(new Uint8Array(n))].map(b=>b.toString(16).padStart(2,'0')).join('');
const b64=u=>btoa(String.fromCharCode(...u)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),un64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
let grp=load(KG,null),key=null,watch=null,fresh=true,pos=null,sent=null,note='',busy=false,ver=0,retry=0,n=1,nextPoll=0,polled=0,MB=[],draft=null,pick=false;
const good=g=>g&&/^[0-9a-f]{32}$/.test(g.id)&&/^[\w-]{43}$/.test(g.key)&&/^[0-9a-f]{16}$/.test(g.me);if(!good(grp))grp=null;
const url=(g,m)=>`https://firestore.googleapis.com/v1/projects/${encodeURIComponent(LIVE.projectId)}/databases/(default)/documents/groups/${g}/members${m?'/'+m:''}?key=${encodeURIComponent(LIVE.apiKey)}`;
const call=async(u,o={})=>{const r=await fetch(u,{...o,signal:AbortSignal.timeout?.(12000)});if(!r.ok)throw Error('live '+r.status);return r.json()};
const getKey=async()=>key||(key=await crypto.subtle.importKey('raw',un64(grp.key),'AES-GCM',false,['encrypt','decrypt']));
async function seal(o){const iv=crypto.getRandomValues(new Uint8Array(12)),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await getKey(),new TextEncoder().encode(JSON.stringify(o)))),a=new Uint8Array(12+c.length);a.set(iv);a.set(c,12);return b64(a)}
async function open(s){const a=un64(s);return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:a.slice(0,12)},await getKey(),a.slice(12))))}
const sharing=()=>{const s=load(KS,0);return grp&&s&&Date.now()-s<H12?s:0};
const num=v=>typeof v==='number'&&isFinite(v),hhmm=t=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'}),str=(v,k)=>String(v??'').trim().slice(0,k);
const plan=()=>{const p=load(KP,null);return p&&Date.now()-p.at<H12?p:null},meet=()=>{const m=load(KM,null);return m&&!m.x&&Date.now()<m.t+2*36e5?m:null};
/* what my own entry should say now; nothing to say means the entry is deleted */
function mine(){const o={name:get('sc-name')||'A friend'},p=plan(),m=load(KM,null);let any=false;if(sharing()&&pos){Object.assign(o,pos);any=true}if(p){o.plan=p;any=true}if(m?.mine&&Date.now()-m.at<H12&&(m.x||Date.now()<m.t+2*36e5)){const{mine,by,...v}=m;o.meet=v;any=true}return any?o:null}
/* a change waits here until it reaches the group, also after the app was closed without signal */
function change(){ver++;retry=0;set(KY,'1');sync()}
async function sync(){if(!grp||busy||Date.now()<retry)return;const due=load(KY,0),s=sharing(),far=s&&pos&&(!sent||M.hypot((pos.la-sent.la)*111200,(pos.lo-sent.lo)*111200*M.cos(pos.la*M.PI/180))>15||Date.now()-sent.t>18e4);if(!due&&!far)return;busy=true;const g=grp,v=ver,o=mine(),p=pos;
 try{if(o)await call(url(g.id,g.me),{method:'PATCH',body:JSON.stringify({fields:{c:{stringValue:await seal(o)},x:{timestampValue:new Date(s&&p?s+H12:Date.now()+H12).toISOString()}}})});else await call(url(g.id,g.me),{method:'DELETE'});
  if(grp!==g)await erase(g);else{if(v===ver)set(KY,'0');if(o?.la!=null)sent={...p,t:Date.now()};if(/^Not sent yet/.test(note))note=''}}catch(e){console.warn(e);retry=Date.now()+15e3;note='Not sent yet. It goes when you have signal.'}
 busy=false;draw();if(ver!==v&&!retry)sync()}
/* a deletion that fails, for example without signal, is kept and tried again until it works */
async function erase(g){if(g)set(KD,JSON.stringify([...load(KD,[]).filter(d=>d.me!==g.me),{id:g.id,me:g.me}]));for(const d of load(KD,[])){try{await call(url(d.id,d.me),{method:'DELETE'});set(KD,JSON.stringify(load(KD,[]).filter(v=>v.me!==d.me)))}catch(e){console.warn(e);return false}}return true}
async function poll(){if(!grp)return;const g=grp;polled=Date.now();try{const j=await call(url(g.id)+'&pageSize=40'),L=[];let best=load(KM,null);for(const d of j.documents||[]){const id=d.name.split('/').pop();if(Date.parse(d.fields?.x?.timestampValue)<Date.now()){call(url(g.id,id),{method:'DELETE'}).catch(()=>{});continue}if(id===g.me)continue;
   try{const p=await open(d.fields.c.stringValue),q={id:'g-'+id,name:str(p.name,20)||'A friend',live:1},now=Date.now();if(num(p.la)&&num(p.lo)&&now-p.at<H12)Object.assign(q,{la:p.la,lo:p.lo,at:M.min(+p.at,now)});
    const k=p.plan;if(k&&num(k.at)&&num(k.back)&&now-k.at<H12)q.plan={a:str(k.a,12),id:str(k.id,60),at:M.min(k.at,now),back:k.back};if(q.la!=null||q.plan)L.push(q);
    const m=p.meet;if(m&&num(m.at)&&m.at<now+6e4&&(!best||m.at>best.at)&&(m.x||num(m.la)&&num(m.lo)&&num(m.t)&&m.t<now+36*36e5))best=m.x?{x:1,at:m.at}:{la:m.la,lo:m.lo,t:m.t,at:m.at,txt:str(m.txt,30),by:q.name}}catch{}}
  if(grp!==g)return;n=(j.documents||[]).length||1;MB=L;if(best)set(KM,JSON.stringify(best));set(KB,JSON.stringify(L));if(/^Friends/.test(note))note=''}catch(e){console.warn(e);if(!/^Not sent/.test(note))note='Friends could not be updated. Showing what this phone last received.'}
 seen()}
/* the last things received stay on the phone, so they also show without signal */
function seen(){LP=MB.filter(p=>p.la!=null&&Date.now()-p.at<H12).map(p=>({...p,msg:p.plan&&C&&byId(p.plan.a,p.plan.id)?byId(p.plan.a,p.plan.id).n+', back around '+hhmm(p.plan.back):''}));tell();draw();if(C&&!$('friends').classList.contains('off'))people()}
window.inGroup=()=>!!grp;window.groupMembers=()=>grp?MB.filter(p=>p.la!=null&&Date.now()-p.at<H12||p.plan):[];
window.planLine=k=>{const r=C&&byId(k.a,k.id);return`<p class="f">${`Doing ${esc(r?r.n:'a route')}, started ${hhmm(k.at)}, back around ${hhmm(k.back)}.`}${Date.now()>k.back?' <b>That time has passed.</b>':''}</p>`};
function tell(){const m=grp&&meet();$('map').firstChild?.contentWindow?.postMessage({pals:LP,grp:!!grp,meet:m?{la:m.la,lo:m.lo,txt:m.txt,when:hhmm(m.t)}:null},location.origin)}
const ask=()=>$('map').firstChild?.contentWindow?.postMessage({pick:1},location.origin);
addEventListener('message',e=>{const d=e.data;if(!d||e.origin!==location.origin||e.source!==$('map').firstChild?.contentWindow)return;if(d.hi){if(C)seen();else tell();if(pick)ask()}if(!grp)return;
 if(d.picking)pick=false;
 if(d.nopick){pick=false;note='End your route on the map first, then set the meeting point.';location.hash='#friends';draw()}
 if(d.meet&&num(d.meet.la)&&num(d.meet.lo)){draft={k:'meet',la:+d.meet.la.toFixed(5),lo:+d.meet.lo.toFixed(5),txt:str(d.meet.txt,30),t:M.ceil((Date.now()+3e5)/18e5)*18e5};form2()}
 if(d.plan&&byId(d.plan.a,d.plan.id)){draft={k:'plan',a:d.plan.a,id:d.plan.id,t:M.ceil((Date.now()+d.plan.m*6e4)/9e5)*9e5};form2()}});
/* the small form for a meeting point or a plan */
function form2(){const o=$('lf'),d=draft;if(!d){o.innerHTML='';return}const end=new Date();end.setHours(23,59,0,0);const v=hhmm(M.min(d.t,+end));
 o.innerHTML=`<form class="fr"><h3>${d.k==='meet'?'Meeting point':esc(byId(d.a,d.id).n)}</h3>${d.k==='meet'?`<label class="lb" for="mx">Place</label><input class="tx" id="mx" maxlength="30" value="${esc(d.txt)}" placeholder="Name the place">`:''}<label class="lb" for="mt2">${d.k==='meet'?'Time':'Back around'}</label><input class="tx" type="time" id="mt2" required value="${v}"><button class="big" style="margin-top:12px">Send to my group</button><button type="button" class="alt" data-l="cancel">Cancel</button><p class="help" id="me2" role="status"></p></form>`;
 location.hash='#friends';o.scrollIntoView({block:'center'});
 o.querySelector('form').onsubmit=e=>{e.preventDefault();const[h,m]=$('mt2').value.split(':').map(Number),t=new Date().setHours(h,m,0,0);if(!(t>Date.now())){$('me2').textContent='Choose a later time today.';return}if(!needName($('me2')))return;
  if(d.k==='meet')set(KM,JSON.stringify({la:d.la,lo:d.lo,t,txt:$('mx').value.trim(),at:Date.now(),mine:1}));else set(KP,JSON.stringify({a:d.a,id:d.id,at:Date.now(),back:t}));draft=null;form2();change();tell();draw()}}
function track(){if(watch!=null||!sharing())return;fresh=true;watch=navigator.geolocation.watchPosition(p=>{pos={la:+p.coords.latitude.toFixed(5),lo:+p.coords.longitude.toFixed(5),at:Date.now()};set(KL,JSON.stringify(pos));if(/GPS|Location/.test(note))note='';if(fresh){fresh=false;change()}else draw()},e=>{note=bad(e);if(e.code===1)stop(note);draw()},{enableHighAccuracy:true,maximumAge:5000,timeout:30000})}
function stop(why){if(watch!=null)navigator.geolocation.clearWatch(watch);watch=pos=sent=null;set(KS,'0');set(KL,'null');note=why||'You stopped sharing. Your location is removed from the group.';if(grp)change();draw()}
/* 30 s between updates, longer for big groups to stay inside the free limits */
const every=()=>M.max(30,n*n*.8)*1000;
function tick(){if(!ON||document.visibilityState!=='visible')return;if(load(KS,0)&&!sharing())stop();if(load(KD,[]).length&&Date.now()>=retry)erase().then(k=>{if(!k)retry=Date.now()+15e3});if(!grp)return;track();sync();if(Date.now()>=nextPoll){nextPoll=Date.now()+every();poll()}else draw()}
/* opening the app is the check-in: ask for a new position and the latest from friends */
function back(){if(document.visibilityState!=='visible')return;if(watch!=null){navigator.geolocation.clearWatch(watch);watch=null}retry=0;if(Date.now()-polled>1e4)nextPoll=0;tick()}
function draw(){if(!ON)return;const s=sharing(),m=meet(),k=plan(),due=load(KY,0);
 const h=!grp?'<p class="help">Make one group for the day. Friends join once with your invite link, and then you see their last spot, what they are doing and where to meet.</p><button class="big" data-l="new" style="margin-top:12px">Create a group</button>'
  :`${m?`<div class="fr"><h3>${`Meet at ${hhmm(m.t)}`}${m.txt?`: <span translate="no">${esc(m.txt)}</span>`:''}</h3><p class="f">${m.by?`Set by ${esc(m.by)}.`:'Set by you.'}${Date.now()>m.t?' That time has passed.':''}</p><div class="bt"><button data-l="see">Show on the map</button><button data-l="pick">Change</button><button data-l="nomeet">Remove</button></div></div>`:'<button class="alt" data-l="pick">Set a meeting point</button>'}
  <button class="sw" role="switch" aria-checked="${!!s}" data-l="${s?'stop':'start'}"><span>Share with my group today</span><i></i></button>
  <p class="help">${s?`${sent?'Last sent '+ago(sent.at)+'.':pos?'Sending your location…':'Finding you…'} It updates while the app is open and stops by itself after 12 hours.`:'Your location is off. You can still see friends who share theirs.'}</p>
  ${k?`<div class="fr"><h3>My plan</h3>${planLine(k)}<div class="bt"><button data-l="done">I’m back</button></div></div>`:'<p class="help">Off to ski a route? Open it on the map and tap Tell my group I’m doing this.</p>'}${due&&!busy&&/^$/.test(note)?'<p class="help">Sending to your group…</p>':''}`;
 const g=grp?'<button class="alt" data-l="invite">Invite a friend</button><button class="alt" data-l="leave">Leave the group</button><p class="help">A locked phone sends nothing, so check the time next to a name. Do not rely on this for rescue. In an accident, call 112.</p>':'';
 for(const[i,v]of[['lg',h],['lh',g]])if($(i).dataset.h!==v){$(i).dataset.h=v;$(i).innerHTML=v}if($('ln').dataset.n!==note){$('ln').dataset.n=note;$('ln').textContent=note}}
const invite=()=>new URL(`./#join=${grp.id}.${grp.key}`,location.href).href;
window.joinGroup=h=>{const m=h.match(/^join=([0-9a-f]{32})\.([\w-]{43})$/);if(!m||!ON)return null;if(grp?.id===m[1])return'You are already in this group.';if(grp&&!confirm(T('Leave your group and join this one?')))return'You stayed in your group.';leave();grp={id:m[1],key:m[2],me:hex(8)};set(KG,JSON.stringify(grp));key=null;nextPoll=0;note='';draw();tick();return'You joined the group. Turn on Share with my group today if you want them to see you.'};
function leave(){if(!grp)return;const g=grp;if(watch!=null)navigator.geolocation.clearWatch(watch);watch=pos=sent=key=null;grp=null;LP=[];MB=[];draft=null;pick=false;form2();for(const[k,v]of[[KG,'null'],[KS,'0'],[KP,'null'],[KM,'null'],[KY,'0'],[KL,'null'],[KB,'[]']])set(k,v);tell();erase(g);if(C)people()}
$('lg').onclick=$('lh').onclick=$('lf').onclick=async e=>{const k=e.target.closest('button')?.dataset.l;if(!k)return;
 if(k==='new'){if(!needName($('ln')))return;grp={id:hex(16),key:b64(crypto.getRandomValues(new Uint8Array(32))),me:hex(8)};key=null;set(KG,JSON.stringify(grp));note='Group created. Send the invite link to your friends.';$('bk').open=false;nextPoll=0;draw();tick()}
 else if(k==='start'){if(!needName($('ln')))return;if(!navigator.geolocation){note=bad();return draw()}set(KS,JSON.stringify(Date.now()));note='';draw();track()}
 else if(k==='stop')stop();
 else if(k==='pick'){pick=true;note='';const f=$('map').firstChild;location.hash='#map';if(f)ask()}
 else if(k==='see'){const m=meet();if(m){goTo(where(m.la,m.lo).k,`go=${m.la},${m.lo}`)}}
 else if(k==='nomeet'){if(!confirm(T('Remove the meeting point for everyone?')))return;set(KM,JSON.stringify({x:1,at:Date.now(),mine:1}));change();tell();draw()}
 else if(k==='done'){set(KP,'null');change();draw()}
 else if(k==='cancel'){draft=null;form2()}
 else if(k==='invite'){try{await shareLink(T('Join my ski group. Anyone with this link can see the group’s locations:'),invite(),$('ln'),'Done.')}catch(x){note=x?.name==='AbortError'?'Not sent.':'The link could not be shared. Tap the button again.';draw()}}
 else if(k==='leave'){if(!confirm(T('Leave this group? You need a new invite link to come back.')))return;leave();note='You left the group.';draw()}};
if(ON){$('bk').querySelector('summary').hidden=false;$('friends').firstElementChild.append($('bk'));if(grp)$('bk').open=false;if(sharing())pos=load(KL,null);if(grp)MB=load(KB,[]);draw();const w=setInterval(()=>{if(C){clearInterval(w);seen()}},200);setInterval(tick,5000);document.addEventListener('visibilitychange',back);addEventListener('pageshow',e=>e.persisted&&back());tick()}})();
