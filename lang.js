/* English is the original. In Spanish, text is replaced on its way to the screen from the lists in es.js, so the English source stays as it is. */
const LANG=(()=>{try{const v=localStorage.getItem('sc-lang');if(v==='en'||v==='es')return v}catch{}return/^es\b/i.test(navigator.language||'')?'es':'en'})();
document.documentElement.lang=LANG;let T=s=>s;
/* refuse to run inside another website, which could trick people into tapping things */
if(self!==top){let own=false;try{own=top.location.origin===location.origin}catch{}if(!own){document.documentElement.style.display='none';throw Error('framed')}}
document.addEventListener('click',e=>{if(!e.target.closest?.('[data-lang]'))return;try{localStorage.setItem('sc-lang',LANG==='es'?'en':'es')}catch{}(parent!==self?parent:self).location.reload()});
document.addEventListener('DOMContentLoaded',()=>{for(const b of document.querySelectorAll('[data-lang]')){b.translate=false;b.innerHTML=LANG==='es'?'Eng/<b>Esp</b>':'<b>Eng</b>/Esp';b.setAttribute('aria-label',LANG==='es'?'Eng/Esp, cambiar a inglés':'Eng/Esp, switch to Spanish')}});
function startSpanish(X,R){const seen=new WeakMap,memo=new Map,miss=window.__miss=new Set;
 const num=s=>s.replace(/\d{1,3}(?:,\d{3})+(?!\d)|\d+\.\d+(?= (?:km|h)\b)/g,m=>m.includes(',')?m.replace(/,/g,'.'):m.replace('.',','));
 const one=s=>{if(Object.hasOwn(X,s))return X[s];for(const[a,b]of R){const m=s.match(a);if(m){const v=typeof b==='function'?b(...m):s.replace(a,b);if(v!=null)return v}}return null};
 T=s=>{s=String(s);if(!/\p{L}{2}/u.test(s))return/^\s*\d+\.\d+\s*$/.test(s)?s.replace('.',','):num(s);if(memo.has(s))return memo.get(s);const[,a,c,z]=s.match(/^(\s*)([\s\S]*?)(\s*)$/);let o=one(c);
  if(o==null){let bad=0;const P=c.split(/(?<=[.!?:…])\s+(?=[\p{Lu}\d¿¡])/u);o=P.length<2?null:P.map(p=>{const q=one(p);if(q==null)bad++;return q??p}).join(' ');if(o==null||bad){for(const p of P)if(one(p)==null)miss.add(p);if(o==null)o=c}}
  o=a+num(o)+z;if(memo.size>4000)memo.clear();memo.set(s,o);return o};
 startSpanish.t=one;
 const AT=['aria-label','aria-valuetext','placeholder','title','label'],skip=n=>/^(SCRIPT|STYLE|TEXTAREA)$/.test(n?.nodeName)||n?.closest?.('[lang=en],[translate=no]')&&n.closest('[lang=en],[translate=no]')!==document.documentElement;
 const text=n=>{if(seen.get(n)===n.data||skip(n.parentElement))return;const v=T(n.data);if(v!==n.data)n.data=v;seen.set(n,v)},attrs=e=>{for(const k of AT){const v=e.getAttribute(k);if(v&&seen.get(e)?.[k]!==v){const t=T(v);if(t!==v){seen.set(e,{...seen.get(e),[k]:t});e.setAttribute(k,t)}}}};
 const walk=n=>{if(n.nodeType===3)return text(n);if(n.nodeType!==1||skip(n))return;attrs(n);for(const c of n.childNodes)walk(c)};
 new MutationObserver(L=>{for(const m of L){if(m.type==='characterData')text(m.target);else if(m.type==='attributes'){if(!skip(m.target))attrs(m.target)}else for(const n of m.addedNodes)walk(n)}}).observe(document,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:AT});walk(document.documentElement)}
if(LANG==='es')document.write('<script src="es.js"><\/script>');
