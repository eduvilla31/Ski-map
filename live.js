/* Friends, on Firestore. Each phone has its own anonymous account, and only that account can write under its name. It keeps a private box with where I am, my season and the routes I share. Everything is encrypted on the phone; the keys travel only between two friends.
   Adding: a link or QR code holds my public key. The other phone uses it to leave a request that only I can read. When I accept, a small box that only the two of us can open passes on where to find each other's private box. Removing someone moves my private box to a new place with a new key. */
(()=>{const ON=typeof LIVE!=='undefined'&&LIVE&&window.crypto?.subtle&&isSecureContext;$('lv').hidden=!ON;
const KF='sc-fr',KA='sc-fr-acc',KI='sc-fr-me',KQ='sc-fr-out',KR='sc-fr-in',KH='sc-fr-routes',KE='sc-fr-season',KS='sc-live',KP='sc-plan',KM='sc-meet',KN='sc-meet-x',KL='sc-live-pos',H12=12*36e5,DAY=864e5;
const te=new TextEncoder,rnd=n=>crypto.getRandomValues(new Uint8Array(n)),hexOf=u=>[...u].map(b=>b.toString(16).padStart(2,'0')).join(''),hex=n=>hexOf(rnd(n));
const b64=u=>btoa(String.fromCharCode(...u)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),un64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const isId=s=>/^[0-9a-f]{32}$/.test(s||''),isKey=s=>/^[\w-]{43}$/.test(s||''),isUid=s=>/^[A-Za-z0-9]{20,40}$/.test(s||''),num=v=>typeof v==='number'&&isFinite(v),str=(v,k)=>String(v??'').trim().slice(0,k),hhmm=t=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'}),newBox=()=>({id:hex(16),key:b64(rnd(32))});
let F=load(KF,[]).filter(f=>isId(f.id)&&isKey(f.key)&&isUid(f.u)),I=load(KI,null),Q=load(KQ,[]),R=load(KR,[]),watch=null,fresh=true,pos=null,sent=null,note='',busy=false,polling=false,retry=0,nextPoll=0,polled=0,slowAt=0,mode='',ask=null,draft=null,pick=false,cam=null,seq=Date.now();
const save=()=>set(KF,JSON.stringify(F)),ok=()=>F.filter(f=>f.st==='ok'),myName=()=>get('sc-name')||'A friend';
/* ---------- encryption ---------- */
const keys=new Map,getKey=k=>{if(!keys.has(k))keys.set(k,crypto.subtle.importKey('raw',un64(k),'AES-GCM',false,['encrypt','decrypt']));return keys.get(k)};
async function sealK(k,o){const iv=rnd(12),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},k,te.encode(JSON.stringify(o)))),a=new Uint8Array(12+c.length);a.set(iv);a.set(c,12);return a}
async function openK(k,a){return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:a.slice(0,12)},k,a.slice(12))))}
const open=async(k,s)=>openK(await getKey(k),un64(s)),EC={name:'ECDH',namedCurve:'P-256'},sha=async u=>new Uint8Array(await crypto.subtle.digest('SHA-256',u)),boxOf=async p=>hexOf((await sha(p)).slice(0,16));
/* one key from my secret half and the other's public half */
async function shared(priv,pub,salt){const p=await crypto.subtle.importKey('raw',pub,EC,false,[]),b=new Uint8Array(await crypto.subtle.deriveBits({name:'ECDH',public:p},priv,256)),a=new Uint8Array(32+salt.length);a.set(b);a.set(salt,32);return crypto.subtle.importKey('raw',await sha(a),'AES-GCM',false,['encrypt','decrypt'])}
async function link(){const k=await crypto.subtle.generateKey(EC,true,['deriveBits']),pub=new Uint8Array(await crypto.subtle.exportKey('raw',k.publicKey));return{jwk:await crypto.subtle.exportKey('jwk',k.privateKey),pub:b64(pub),box:await boxOf(pub)}}
let making=null;const who=()=>I&&A?Promise.resolve(I):making||(making=(async()=>{try{await token();if(!I){I={...await link(),fd:newBox()};set(KI,JSON.stringify(I))}return I}finally{making=null}})());
/* ---------- the store ---------- */
/* the anonymous account: no email, no name, only a random number that proves the writer is the same phone as before */
let A=load(KA,null),tok='',tokEnd=0,asking=null;const G=(h,p)=>`https://${h}.googleapis.com/v1/${p}?key=${encodeURIComponent(LIVE.apiKey)}`;
const post=async(u,b)=>{const r=await fetch(u,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b),signal:AbortSignal.timeout?.(12000)}),j=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(Error('account '+r.status),{why:String(j.error?.message||'')});return j};
function token(){if(tok&&Date.now()<tokEnd)return Promise.resolve(tok);return asking||(asking=(async()=>{try{let j;if(A){try{const r=await post(G('securetoken','token'),{grant_type:'refresh_token',refresh_token:A.r});j={t:r.id_token,r:r.refresh_token,s:r.expires_in,u:r.user_id}}catch(e){if(!/USER_NOT_FOUND|USER_DISABLED|TOKEN_EXPIRED|INVALID_REFRESH_TOKEN/.test(e.why))throw e;reset();throw e}}else{const r=await post(G('identitytoolkit','accounts:signUp'),{returnSecureToken:true});j={t:r.idToken,r:r.refreshToken,s:r.expiresIn,u:r.localId}}
  if(!isUid(j.u))throw Error('account');A={u:j.u,r:j.r};set(KA,JSON.stringify(A));tok=j.t;tokEnd=Date.now()+(+j.s||3600)*1000-3e5;return tok}finally{asking=null}})())}
/* the account no longer exists, so nobody can be reached with it: start again */
function reset(){A=I=null;F=[];Q=[];R=[];tok='';for(const k of[KA,KI,KF,KQ,KR])set(k,k===KA||k===KI?'null':'[]');note='Your friends connection has expired. Add your friends again.'}
const ROOT=ON?`projects/${LIVE.projectId}/databases/(default)/documents`:'',api=(p,q='')=>`https://firestore.googleapis.com/v1/${ROOT.split('/').map(encodeURIComponent).join('/').replace('%28default%29','(default)')}${p}?key=${encodeURIComponent(LIVE.apiKey)}${q}`,at=(u,b,i)=>`box/${u}/${b}/${i}`,inbox=(u,b,i='')=>`inbox/${u}/${b}${i&&'/'+i}`;
const call=async(u,o={})=>{const k=await token(),r=await fetch(u,{...o,headers:{authorization:'Bearer '+k,...(o.body?{'content-type':'application/json'}:{})},signal:AbortSignal.timeout?.(12000)});if(r.status===401)tok='';if(!r.ok)throw Error('live '+r.status);return r.json()};
/* what must still be sent waits here, also after the app was closed without signal; a newer version of the same thing replaces the older one */
const put1=(p,o)=>{Q=[...Q.filter(q=>q.p!==p),{p,...o}];set(KQ,JSON.stringify(Q))},newest={};
async function putAt(p,c,ttl){const n=++seq;newest[p]=n;if(typeof c!=='string')c=await c;if(newest[p]!==n)return;if(c.length>7900)throw Error('too big');put1(p,{n,c,x:Date.now()+ttl});flush()}
const put=(b,i,c,ttl)=>putAt(at(A.u,b,i),c,ttl);
const del=(b,i)=>delAt(at(A.u,b,i)),delAt=p=>{const n=++seq;newest[p]=n;put1(p,{n,d:1});flush()},sealed=async(k,o)=>b64(await sealK(await getKey(k),o));
async function flush(){if(busy||!Q.length||Date.now()<retry)return;busy=true;while(Q.length){const q=Q[0];try{if(q.d)await call(api('/'+q.p),{method:'DELETE'});else if(q.x>Date.now())await call(api('/'+q.p),{method:'PATCH',body:JSON.stringify({fields:{c:{stringValue:q.c},x:{timestampValue:new Date(q.x).toISOString()}}})});
  Q=Q.filter(o=>o.n!==q.n);set(KQ,JSON.stringify(Q));if(/^Not sent yet/.test(note))note='';if(q.p.endsWith('/now')&&!q.d)sent=Date.now()}catch(e){console.warn(e);retry=Date.now()+15e3;note='Not sent yet. It goes when you have signal.';break}}busy=false;draw()}
async function batch(L){const o={};for(let i=0;i<L.length;i+=80)for(const r of await call(api(':batchGet'),{method:'POST',body:JSON.stringify({documents:L.slice(i,i+80).map(p=>ROOT+'/'+p)})})){const n=(r.found?.name||r.missing||'').split('/documents/')[1];if(n)o[n]=r.found?{c:r.found.fields?.c?.stringValue||'',x:Date.parse(r.found.fields?.x?.timestampValue)}:null}return o}
/* ---------- what I send ---------- */
const sharing=()=>{const s=load(KS,0);return s&&Date.now()-s<H12?s:0},plan=()=>{const p=load(KP,null);return p&&Date.now()-p.at<H12?p:null},live=m=>m&&num(m.la)&&num(m.lo)&&num(m.t)&&Date.now()<m.t+2*36e5&&m.t<Date.now()+36*36e5,myMeet=()=>{const m=load(KM,null);return live(m)?m:null};
const meet=()=>[myMeet()&&{...myMeet(),mine:1},...ok().map(f=>f.now?.meet&&{...f.now.meet,by:f.n})].filter(m=>live(m)&&(m.mine||m.at>load(KN,0))).sort((a,b)=>b.at-a.at)[0]||null;
let lastPos=null;async function pushNow(){if(!ok().length)return;const me=await who(),o={},s=sharing(),k=plan(),m=myMeet();if(s&&pos){Object.assign(o,pos);lastPos={...pos,t:Date.now()}}if(k)o.plan=k;if(m)o.meet={la:m.la,lo:m.lo,t:m.t,at:m.at,txt:m.txt};if(Object.keys(o).length)await put(me.fd.id,'now',sealed(me.fd.key,o),s&&pos?s+H12-Date.now():H12);else del(me.fd.id,'now')}
let infoWas='',seaT=0;async function pushInfo(force){if(!ok().length)return;const me=await who(),o={n:myName(),rt:Object.values(load(KH,{})).map(r=>r.i)};if(load(KE,0)&&!(o.se=window.seasonNow?.())){clearTimeout(seaT);seaT=setTimeout(()=>pushInfo(force).catch(()=>{}),1500);return}const j=JSON.stringify(o);if(j===infoWas&&!force)return;infoWas=j;await put(me.fd.id,'info',sealed(me.fd.key,o),390*DAY)}
const pushPair=async f=>{const me=await who();return put(f.id,f.r,sealed(f.key,{n:myName(),f:me.fd.id,k:me.fd.key}),(f.st==='ok'?390:30)*DAY)};
async function pushAll(){const me=await who();await pushNow();await pushInfo(true);if(ok().length)for(const r of Object.values(load(KH,{})))await put(me.fd.id,r.i,sealed(me.fd.key,r.o),390*DAY);set('sc-fr-at',String(Date.now()))}
/* a new place and key, given only to the friends who are left */
async function move(){const me=await who(),o=me.fd;for(const i of['now','info',...Object.values(load(KH,{})).map(r=>r.i)])del(o.id,i);I={...me,fd:newBox()};set(KI,JSON.stringify(I));for(const f of F)await pushPair(f);await pushAll()}
async function drop(f){F=F.filter(g=>g!==f);save();await who();del(f.id,f.r);await move();seen()}
/* ---------- what I receive ---------- */
const place=p=>num(p?.la)&&num(p?.lo)&&num(p?.at)&&M.abs(p.la)<=85&&M.abs(p.lo)<=180;
function readNow(p){const n=Date.now(),o={};if(place(p)&&n-p.at<H12)Object.assign(o,{la:p.la,lo:p.lo,at:M.min(p.at,n)});const k=p.plan;if(k&&num(k.at)&&num(k.back)&&n-k.at<H12)o.plan={a:str(k.a,12),id:str(k.id,60),at:M.min(k.at,n),back:k.back};const m=p.meet;if(live(m)&&num(m.at)&&m.at<n+6e4)o.meet={la:m.la,lo:m.lo,t:m.t,at:m.at,txt:str(m.txt,30)};return o}
const readInfo=p=>({rt:(Array.isArray(p.rt)?p.rt:[]).filter(i=>/^r[0-9a-f]{12}$/.test(i)).slice(0,30),se:p.se&&['d','km','dn','r'].every(k=>num(p.se[k]))?{d:p.se.d,km:p.se.km,dn:p.se.dn,r:p.se.r}:null});
const readRoute=o=>o&&['o','t','p'].includes(o.t)&&own(o.a)&&num(o.at)&&num(o.km)&&num(o.down)&&num(o.up)&&/^[\w~-]{4,7000}$/.test(o.w||'')?{n:str(o.n,40)||'Route',t:o.t,a:o.a,at:o.at,km:o.km,down:o.down,up:o.up,w:o.w}:null;
async function poll(slow){if(polling||!ON)return;polling=true;polled=Date.now();if(slow)slowAt=Date.now();try{const L=[];for(const f of F){if(f.fd){L.push(at(f.u,f.fd.id,'now'));if(slow)L.push(at(f.u,f.fd.id,'info'))}if(slow||f.st!=='ok')L.push(at(f.u,f.id,f.r==='a'?'b':'a'))}
  const D=L.length?await batch(L):{},gone=[];let hi=false;for(const f of[...F]){if(!F.includes(f))continue;const q=D[at(f.u,f.id,f.r==='a'?'b':'a')];
   if(q)try{const p=await open(f.key,q.c);if(isId(p.f)&&isKey(p.k)){if(f.fd?.id!==p.f)f.slow=1;f.fd={id:p.f,key:p.k};f.n=str(p.n,20)||f.n;f.miss=0;if(f.st!=='ok'){f.st='ok';hi=true;note=`${f.n} is now your friend.`}}}catch{}
   else if(q===null&&f.st==='ok'&&f.fd){gone.push(f);continue}
   if(!f.fd)continue;const n=D[at(f.u,f.fd.id,'now')],i=D[at(f.u,f.fd.id,'info')];if(n===null)f.now=null;else if(n){if(n.x<Date.now()){f.now=null;call(api('/'+at(f.u,f.fd.id,'now')),{method:'DELETE'}).catch(()=>{})}else try{f.now=readNow(await open(f.fd.key,n.c))}catch{}}
   if(i)try{f.info=readInfo(await open(f.fd.key,i.c))}catch{}}
  /* routes that are new to this phone */
  const W=[];for(const f of F)if(f.info&&f.fd){f.rt=Object.fromEntries(Object.entries(f.rt||{}).filter(([k])=>f.info.rt.includes(k)));for(const k of f.info.rt)if(!f.rt[k])W.push([f,k])}if(W.length){const E=await batch(W.map(([f,k])=>at(f.u,f.fd.id,k)));for(const[f,k]of W){const e=E[at(f.u,f.fd.id,k)];if(e)try{const r=readRoute(await open(f.fd.key,e.c));f.rt[k]=r||{}}catch{f.rt[k]={}}}}
  if((slow||mode==='add')&&I)await requests();save();
  for(const f of gone){const n=f.n;await drop(f);note=`${n} is no longer in your friends.`}
  if(hi)await pushAll();if(F.some(f=>f.slow)){for(const f of F)delete f.slow;save();slowAt=0;nextPoll=0}if(/^Friends could/.test(note))note=''}catch(e){console.warn(e);if(!/^Not sent/.test(note)&&(F.length||mode==='add'))note='Friends could not be updated. Showing what this phone last received.'}
 polling=false;seen()}
async function requests(){const j=await call(api('/'+inbox(A.u,I.box),'&pageSize=20')),L=[];let priv=null;for(const d of j.documents||[]){const it=d.name.split('/').pop();if(Q.some(q=>q.d&&q.p===inbox(A.u,I.box,it)))continue;try{const a=un64(d.fields.c.stringValue),pub=a.slice(0,65);priv??=await crypto.subtle.importKey('jwk',I.jwk,EC,false,['deriveBits']);const p=await openK(await shared(priv,pub,pub),a.slice(65));if(!isId(p.p)||!isKey(p.k)||!isUid(it)||it===A.u)throw 0;L.push({it,n:str(p.n,20)||'A friend',p:p.p,k:p.k})}catch{delAt(inbox(A.u,I.box,it))}}
 R=L;set(KR,JSON.stringify(R));/* the rules make the last part of the address the sender's own account, so a request cannot pretend to come from someone else */ /* we both sent a request: the one with the lower number counts, on both phones */
 for(const r of L){const f=F.find(f=>f.u===r.it&&f.st!=='ok');if(!f)continue;if(r.p<f.id)await accept(r);else no(r)}}
const no=r=>{R=R.filter(q=>q!==r);set(KR,JSON.stringify(R));delAt(inbox(A.u,I.box,r.it))};
async function accept(r){for(const f of F.filter(f=>f.u===r.it))del(f.id,f.r);const f={id:r.p,key:r.k,r:'a',n:r.n,u:r.it,st:'ok',miss:0};F=[...F.filter(f=>f.u!==r.it),f];save();no(r);note=`${r.n} is now your friend.`;await pushPair(f);await pushAll();nextPoll=slowAt=0}
/* the last things received stay on the phone, so they also show without signal */
const spot=f=>f.now?.la!=null&&Date.now()-f.now.at<H12,busyOn=f=>f.now?.plan&&Date.now()-f.now.plan.at<H12?f.now.plan:null;
function seen(){LP=ok().filter(spot).map(f=>{const k=busyOn(f),r=k&&C&&byId(k.a,k.id);return{id:'g-'+f.id,name:f.n,live:1,la:f.now.la,lo:f.now.lo,at:f.now.at,msg:r?r.n+', back around '+hhmm(k.back):''}});tell();draw();if(C&&!$('friends').classList.contains('off')&&!$('fl').contains(document.activeElement))people()}
window.inGroup=()=>ON;window.groupMembers=()=>ON?F.map(f=>({id:'g-'+f.id,name:f.n,live:1,wait:f.st!=='ok',plan:busyOn(f),...(spot(f)?{la:f.now.la,lo:f.now.lo,at:f.now.at}:{})})):[];
window.planLine=k=>{const r=C&&byId(k.a,k.id);return`<p class="f">${`Doing ${esc(r?r.n:'a route')}, started ${hhmm(k.at)}, back around ${hhmm(k.back)}.`}${Date.now()>k.back?' <b>That time has passed.</b>':''}</p>`};
const KIND={o:'Off-piste',t:'Ski tour',p:'Piste'};
window.friendMore=id=>{const f=F.find(f=>'g-'+f.id===id);if(!f)return'';const s=f.info?.se,L=Object.entries(f.rt||{}).filter(([,r])=>own(r.a)).sort((a,b)=>b[1].at-a[1].at);return`${s?`<p class="f"><span>This season:</span> <span>${s.d} ${s.d===1?'day':'days'}</span>, <span>${s.km.toFixed(1)} km</span>, <span>${nf(M.round(s.dn))} m down</span></p>`:''}${L.length?`<p class="f" style="margin-top:6px">Routes:</p><div class="rl">${L.map(([k,r])=>`<button data-l="route" data-f="${f.id}" data-i="${k}"><b translate="no">${esc(r.n)}</b><small><span>${KIND[r.t]}</span>, <span translate="no">${esc(C.areas[r.a].name)}</span>, <span>${r.km.toFixed(1)} km</span>${r.down?`, <span>${nf(r.down)} m drop</span>`:''}, <span>${date(r.at)}</span></small></button>`).join('')}</div>`:''}`};
window.friendRemove=id=>`<button data-l="unfriend" data-f="${id.slice(2)}">Remove friend</button>`;
function tell(){const m=ON&&meet();$('map').firstChild?.contentWindow?.postMessage({pals:LP,grp:ON&&!!ok().length,meet:m?{la:m.la,lo:m.lo,txt:m.txt,when:hhmm(m.t)}:null},location.origin)}
/* ---------- routes and season, called from the Me page ---------- */
window.canShare=()=>ON;window.isShared=id=>!!load(KH,{})[id];
window.shareRoute=async(id,o)=>{const H=load(KH,{});if(Object.keys(H).length>=30)return'You can share up to 30 routes. Stop sharing one first.';const r={i:'r'+hex(6),o};if(JSON.stringify(r).length>5600)return'This route is too long to share.';H[id]=r;set(KH,JSON.stringify(H));if(ok().length){const me=await who();await put(me.fd.id,r.i,sealed(me.fd.key,o),390*DAY);await pushInfo()}return ok().length?'Shared with your friends.':'It is shared as soon as you add a friend.'};
window.unshareRoute=async id=>{const H=load(KH,{}),r=H[id];if(!r)return;delete H[id];set(KH,JSON.stringify(H));if(ok().length){const me=await who();await pushInfo();del(me.fd.id,r.i)}};
window.seasonChanged=()=>{if(ON&&load(KE,0))pushInfo().catch(()=>{})};
/* ---------- the map ---------- */
const askMap=()=>$('map').firstChild?.contentWindow?.postMessage({pick:1},location.origin);
addEventListener('message',e=>{const d=e.data;if(!d||e.origin!==location.origin||e.source!==$('map').firstChild?.contentWindow)return;if(d.hi){if(C)seen();else tell();if(pick)askMap()}if(!ON)return;
 if(d.picking)pick=false;
 if(d.nopick){pick=false;note='End your route on the map first, then set the meeting point.';location.hash='#friends';draw()}
 if(d.meet&&num(d.meet.la)&&num(d.meet.lo)){draft={k:'meet',la:+d.meet.la.toFixed(5),lo:+d.meet.lo.toFixed(5),txt:str(d.meet.txt,30),t:M.ceil((Date.now()+3e5)/18e5)*18e5};form2()}
 if(d.plan&&byId(d.plan.a,d.plan.id)){draft={k:'plan',a:d.plan.a,id:d.plan.id,t:M.ceil((Date.now()+d.plan.m*6e4)/9e5)*9e5};form2()}});
/* the small form for a meeting point or a plan */
function form2(){const o=$('lf'),d=draft;if(!d){o.innerHTML='';return}const end=new Date();end.setHours(23,59,0,0);const v=hhmm(M.min(d.t,+end));
 o.innerHTML=`<form class="fr"><h3>${d.k==='meet'?'Meeting point':esc(byId(d.a,d.id).n)}</h3>${d.k==='meet'?`<label class="lb" for="mx">Place</label><input class="tx" id="mx" maxlength="30" value="${esc(d.txt)}" placeholder="Name the place">`:''}<label class="lb" for="mt2">${d.k==='meet'?'Time':'Back around'}</label><input class="tx" type="time" id="mt2" required value="${v}"><button class="big" style="margin-top:12px">Send to my friends</button><button type="button" class="alt" data-l="cancel">Cancel</button><p class="help" id="me2" role="status"></p></form>`;
 location.hash='#friends';o.scrollIntoView({block:'center'});
 o.querySelector('form').onsubmit=e=>{e.preventDefault();const[h,m]=$('mt2').value.split(':').map(Number),t=new Date().setHours(h,m,0,0);if(!(t>Date.now())){$('me2').textContent='Choose a later time today.';return}if(!needName($('me2')))return;
  if(d.k==='meet')set(KM,JSON.stringify({la:d.la,lo:d.lo,t,txt:$('mx').value.trim(),at:Date.now()}));else set(KP,JSON.stringify({a:d.a,id:d.id,at:Date.now(),back:t}));draft=null;form2();pushNow();tell();draw()}}
/* ---------- my position ---------- */
function track(){if(watch!=null||!sharing())return;fresh=true;watch=navigator.geolocation.watchPosition(p=>{pos={la:+p.coords.latitude.toFixed(5),lo:+p.coords.longitude.toFixed(5),at:Date.now()};set(KL,JSON.stringify(pos));if(/GPS|Location/.test(note))note='';if(fresh){fresh=false;pushNow()}draw()},e=>{note=bad(e);if(e.code===1)stop(note);draw()},{enableHighAccuracy:true,maximumAge:5000,timeout:30000})}
function stop(why){if(watch!=null)navigator.geolocation.clearWatch(watch);watch=pos=sent=lastPos=null;set(KS,'0');set(KL,'null');note=why||'You stopped sharing. Your friends no longer see your location.';pushNow();draw()}
/* every 30 s, slower with many friends to stay inside the free limits */
const every=()=>mode==='add'?8e3:M.max(30,F.length*6)*1000;
function tick(){if(!ON||document.visibilityState!=='visible')return;if(load(KS,0)&&!sharing())stop();if(ok().length)track();flush();
 if(sharing()&&pos&&lastPos&&Date.now()-lastPos.t>3e4&&(M.hypot((pos.la-lastPos.la)*111200,(pos.lo-lastPos.lo)*111200*M.cos(pos.la*M.PI/180))>15||Date.now()-lastPos.t>18e4)&&pos.at>lastPos.at)pushNow();
 if(ok().length&&Date.now()-load('sc-fr-at',Date.now())>30*DAY){set('sc-fr-at',String(Date.now()));(async()=>{for(const f of ok())await pushPair(f);await pushAll()})()}
 if(C&&(F.length||I)&&Date.now()>=nextPoll){nextPoll=Date.now()+every();poll(Date.now()-slowAt>6e5)}else draw()}
function back(){if(document.visibilityState!=='visible'){closeCam();return}if(watch!=null){navigator.geolocation.clearWatch(watch);watch=null}retry=0;if(Date.now()-slowAt>12e4)slowAt=0;if(Date.now()-polled>1e4)nextPoll=0;tick()}
/* ---------- adding a friend ---------- */
const need=(f,v)=>window[v]?Promise.resolve():new Promise((y,n)=>{const s=document.createElement('script');s.src=f;s.onload=y;s.onerror=()=>{s.remove();n(Error(f))};document.head.append(s)});
const myLink=()=>new URL(`./#add=${I.pub}.${A.u},${encodeURIComponent(myName())}`,location.href).href;
function qrSvg(t){const q=qrcode(0,'M');q.addData(t);q.make();const n=q.getModuleCount();let d='';for(let y=0;y<n;y++)for(let x=0;x<n;x++)if(q.isDark(y,x))d+=`M${x} ${y}h1v1h-1z`;return`<svg viewBox="-4 -4 ${n+8} ${n+8}" role="img" aria-label="QR code to add you as a friend" shape-rendering="crispEdges"><path fill="#fff" d="M-4-4h${n+8}v${n+8}h-${n+8}z"/><path fill="#000" d="${d}"/></svg>`}
function closeCam(){if(!cam)return;cam.on=false;cam.s?.getTracks().forEach(t=>t.stop());cam=null;if(mode==='scan'){mode='';panel()}}
async function panel(msg=''){const o=$('la');if(mode==='add'){try{await who()}catch(x){console.warn(x);mode='';o.innerHTML='';note='There is no connection right now. Try again with signal.';return draw()}try{await need('qr-make.js','qrcode')}catch{}if(mode!=='add')return;o.innerHTML=`<div class="fr qr"><h3>Add a friend</h3>${window.qrcode?qrSvg(myLink()):''}<p><b>Have them scan me</b></p><p class="help">In this app, they tap Add a friend, then Scan their code.</p><button class="big" data-l="send">Send as a link</button><button class="alt" data-l="scan">Scan their code</button><button class="alt" data-l="close">Close</button><p class="help" id="lam" role="status"></p><p class="help">Anyone with this code can ask to be your friend. You decide who to accept. <button class="tl0" data-l="renew">Make a new code</button></p></div>`}
 else if(mode==='scan')o.innerHTML='<div class="fr qr"><h3>Scan their code</h3><video id="lvd" playsinline muted></video><p class="help" id="lam" role="status">Point the camera at their code.</p><button class="alt" data-l="close">Cancel</button></div>';
 else if(mode==='ask')o.innerHTML=`<div class="fr"><h3>${`Add ${esc(ask.n)} as a friend?`}</h3><p class="help">You both choose what to share: where you are, your routes and your season. Nothing is shared by itself.</p>${ask.web?'<p class="help"><b>Do you have this app on your Home Screen?</b> It keeps its own list of friends. Copy this link, open the app there, and paste it under Add from a link.</p><button class="alt" data-l="copy">Copy the link</button>':''}<button class="big" data-l="yes" style="margin-top:12px">Add friend</button><button class="alt" data-l="close">Cancel</button><p class="help" id="lam" role="status"></p></div>`;
 else o.innerHTML='';if(msg&&$('lam'))$('lam').textContent=msg;draw()}
async function scan(){closeCam();mode='scan';await panel();const c=cam={on:true};try{await need('qr-read.js','jsQR');const s=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment',width:{ideal:1280}}});if(!c.on)return s.getTracks().forEach(t=>t.stop());c.s=s;const v=$('lvd');v.srcObject=s;await v.play();const k=document.createElement('canvas'),x=k.getContext('2d',{willReadFrequently:true});
  while(c.on){if(v.videoWidth){const q=M.min(1,720/M.max(v.videoWidth,v.videoHeight));k.width=v.videoWidth*q|0;k.height=v.videoHeight*q|0;x.drawImage(v,0,0,k.width,k.height);const r=jsQR(x.getImageData(0,0,k.width,k.height).data,k.width,k.height,{inversionAttempts:'dontInvert'});if(r&&r.data){const i=r.data.indexOf('#add=');if(i>=0){mode='';closeCam();const t=addFriend(r.data.slice(i+1));if(t)note=t;draw();return}$('lam').textContent='That is not a friend code from this app.'}}await new Promise(y=>setTimeout(y,180))}}
 catch(e){console.warn(e);if(cam!==c)return;c.s?.getTracks().forEach(t=>t.stop());cam=null;if($('lam'))$('lam').textContent=e?.name==='NotAllowedError'?'The camera is blocked. Allow it in the iPhone settings, or ask for the link instead.':'The camera did not start. Ask for the link instead.'}}
/* returns a message, or an empty text when the question is on the screen */
window.addFriend=h=>{const m=h.match(/^add=([\w-]{87})\.([A-Za-z0-9]{20,40}),?(.*)$/);if(!m||!ON)return null;if(A?.u===m[2])return'That is your own link. Send it to a friend.';closeCam();ask={pub:m[1],u:m[2],n:clean(m[3]),web:/iP(hone|ad|od)/.test(navigator.userAgent)&&!navigator.standalone&&!matchMedia('(display-mode: standalone)').matches,h};mode='ask';panel().then(()=>$('la').scrollIntoView({block:'center'}));return''};
async function yes(){const o=$('lam');if(!needName(o))return;const a=ask,pub=un64(a.pub);let b;try{b=await boxOf(pub);const me=await who();if(F.some(f=>f.u===a.u)){mode=ask='';panel();note=`${a.n} is already on your list.`;return draw()}
  const e=await crypto.subtle.generateKey(EC,true,['deriveBits']),ep=new Uint8Array(await crypto.subtle.exportKey('raw',e.publicKey)),f={...newBox(),r:'b',n:a.n,u:a.u,st:'wait',miss:0},c=await sealK(await shared(e.privateKey,pub,ep),{n:myName(),p:f.id,k:f.key}),u=new Uint8Array(65+c.length);u.set(ep);u.set(c,65);
  F=[...F,f];save();await pushPair(f);await putAt(inbox(a.u,b,A.u),b64(u),30*DAY);mode='';ask=null;panel();note=`${a.n} has to accept. Ask them to open the app.`;nextPoll=0;seen()}catch(x){console.warn(x);o.textContent=/^account|^Failed|^Load|abort|time/i.test(x?.message)?'There is no connection right now. Try again with signal.':'This friend link does not work. Ask for a new one.'}}
/* ---------- the page ---------- */
function draw(){if(!ON)return;const s=sharing(),m=meet(),k=plan(),fr=ok().length;document.body.classList.toggle('req',!!R.length);
 const h=`${R.map((r,i)=>`<div class="fr"><h3>${`${esc(r.n)} wants to be your friend`}</h3><div class="bt"><button data-l="accept" data-i="${i}">Accept</button><button data-l="no" data-i="${i}">No, thanks</button></div></div>`).join('')}${mode?'':`<button class="${fr?'alt':'big'}" data-l="add"${fr?'':' style="margin-top:12px"'}>Add a friend</button>`}${!fr?'<p class="help">Show them your code or send your link. Then you can see each other on the map and share your routes.</p>':`
  <button class="sw" role="switch" aria-checked="${!!s}" data-l="${s?'stop':'start'}"><span>Share where I am today</span><i></i></button>
  <p class="help">${s?`${sent?'Last sent '+ago(sent)+'.':pos?'Sending your location…':'Finding you…'} It updates while the app is open and stops by itself after 12 hours.`:'Your location is off. You can still see friends who share theirs.'}</p>
  <button class="sw" role="switch" aria-checked="${!!load(KE,0)}" data-l="season"><span>Show friends my season</span><i></i></button>
  ${m?`<div class="fr"><h3>${`Meet at ${hhmm(m.t)}`}${m.txt?`: <span translate="no">${esc(m.txt)}</span>`:''}</h3><p class="f">${m.by?`Set by ${esc(m.by)}.`:'Set by you.'}${Date.now()>m.t?' That time has passed.':''}</p><div class="bt"><button data-l="see">Show on the map</button><button data-l="pick">Change</button><button data-l="nomeet">Remove</button></div></div>`:'<button class="alt" data-l="pick">Set a meeting point</button>'}
  ${k?`<div class="fr"><h3>My plan</h3>${planLine(k)}<div class="bt"><button data-l="done">I’m back</button></div></div>`:'<p class="help">Off to ski a route? Open it on the map and tap Tell my friends I’m doing this.</p>'}`}${Q.length&&!busy&&!note?'<p class="help">Sending to your friends…</p>':''}`;
 const g=fr?'<p class="help">A locked phone sends nothing, so check the time next to a name. Do not rely on this for rescue. In an accident, call 112.</p>':'';
 for(const[i,v]of[['lg',h],['lh',g]])if($(i).dataset.h!==v){$(i).dataset.h=v;$(i).innerHTML=v}if($('ln').dataset.n!==note){$('ln').dataset.n=note;$('ln').textContent=note}}
$('lg').onclick=$('lh').onclick=$('lf').onclick=$('la').onclick=async e=>{const b=e.target.closest('button'),k=b?.dataset.l;if(!k)return;
 if(k==='add'){if(!needName($('ln')))return;note='';mode='add';nextPoll=0;await panel();$('la').scrollIntoView({block:'start'});tick()}
 else if(k==='close'){mode='';closeCam();ask=null;panel()}
 else if(k==='scan')scan();
 else if(k==='send'){try{await shareLink(T('Add me as a friend on the ski map:'),myLink(),$('lam'),'Done. They appear here when they answer.')}catch(x){$('lam').textContent=x?.name==='AbortError'?'Not sent.':'The link could not be shared. Tap the button again.'}}
 else if(k==='copy'){try{await navigator.clipboard.writeText(new URL('./#'+ask.h,location.href).href);$('lam').textContent='Link copied.'}catch{$('lam').textContent='The link could not be copied.'}}
 else if(k==='renew'){if(!confirm(T('Make a new code? The old code and link stop working.')))return;const l=await link();I={...I,...l};R=[];set(KR,'[]');set(KI,JSON.stringify(I));await panel('This is your new code.');for(const f of F)await pushPair(f)}
 else if(k==='yes'){b.disabled=true;await yes();b.disabled=false}
 else if(k==='accept'){const r=R[+b.dataset.i];if(!r||!needName($('ln')))return;b.disabled=true;await accept(r);mode='';panel();seen();tick()}
 else if(k==='no'){const r=R[+b.dataset.i];if(r){no(r);draw()}}
 else if(k==='start'){if(!needName($('ln')))return;if(!navigator.geolocation){note=bad();return draw()}set(KS,JSON.stringify(Date.now()));note='';draw();track()}
 else if(k==='stop')stop();
 else if(k==='season'){set(KE,load(KE,0)?'0':'1');pushInfo();draw()}
 else if(k==='pick'){pick=true;note='';const f=$('map').firstChild;location.hash='#map';if(f)askMap()}
 else if(k==='see'){const m=meet();if(m)goTo(where(m.la,m.lo).k,`go=${m.la},${m.lo}`)}
 else if(k==='nomeet'){const m=meet();if(!m)return;if(m.mine){set(KM,'null');pushNow()}else set(KN,String(m.at));tell();draw()}
 else if(k==='done'){set(KP,'null');pushNow();draw()}
 else if(k==='cancel'){draft=null;form2()}};
$('fl').addEventListener('click',async e=>{const b=e.target.closest('button[data-l]'),f=b&&F.find(f=>f.id===b.dataset.f);if(!f)return;if(b.dataset.l==='route'){const r=f.rt?.[b.dataset.i];if(r)window.seePacked(r.a,r.w,f.n+', '+r.n)}
 else if(b.dataset.l==='unfriend'){if(!confirm(T(`Remove ${f.n} from your friends? You no longer see each other.`)))return;b.blur();await drop(f);people()}});
$('name').addEventListener('change',()=>{const n=$('name').value.trim();if(!ON||!n)return;set('sc-name',n);if(mode==='add')panel();(async()=>{for(const f of F)await pushPair(f);await pushInfo()})()});
if(ON){$('bk').querySelector('summary').hidden=false;$('friends').firstElementChild.append($('bk'));$('bk').open=false;if(sharing()){pos=load(KL,null);lastPos=pos&&{...pos,t:0}}draw();const w=setInterval(()=>{if(C){clearInterval(w);seen();tick()}},200);setInterval(tick,5000);document.addEventListener('visibilitychange',back);addEventListener('pageshow',e=>e.persisted&&back());tick()}})();
