import pickle,json,math,os,sys,struct,collections,numpy as np,re
from rasterio.warp import transform
H=os.getcwd();R=6378137
def geom(b):
    e='<' if b[0]==1 else '>';t,=struct.unpack(e+'I',b[1:5]);o=5
    if t==1:return [struct.unpack(e+'2d',b[5:21])]
    if t!=2:return None
    n,=struct.unpack(e+'I',b[5:9]);v=struct.unpack(e+f'{2*n}d',b[9:9+16*n]);return list(zip(v[::2],v[1::2]))
PK=lambda k:f'{H}/rp/verbier-{dict(land_use="src-land_use",infrastructure="src-infrastructure",segment="rail").get(k,k)}.pkl' if sys.argv[1]=='verbier' else f'{H}/{k}.pkl'
D={k:pickle.load(open(PK(k),'rb')) for k in('land_use','infrastructure','land','division','segment')}
BORD=[(7.60,45.977),(7.6586,45.9766),(7.6765,45.9614),(7.694,45.954),(7.709,45.944),(7.708,45.9345),(7.725,45.932),(7.748,45.941),(7.79,45.934),(7.87,45.93)]
def italy(lo,la):return la<np.interp(lo,[b[0] for b in BORD],[b[1] for b in BORD])
CFG={'zermatt':dict(box=(7.59,45.85,7.83,46.06),skip=lambda lo,la:italy(lo,la) and lo>7.752,sec=lambda lo,la:'Cervinia & Valtournenche' if italy(lo,la) else 'Zermatt'),
 'verbier':dict(box=(7.17,46.03,7.42,46.20),skip=lambda lo,la:False,sec=lambda lo,la:'Bruson' if la<46.075 and lo<7.235 else 'Savoleyres & La Tzoumaz' if lo<7.262 and la>46.108 else 'Verbier & Mont-Fort' if lo<7.322 and la<46.128 and not(lo>7.29 and la>46.118) else 'Nendaz & Siviez' if lo<7.335 else 'Veysonnaz & Thyon'),
 'engelberg':dict(box=(8.33,46.745,8.48,46.86),skip=lambda lo,la:False,sec=lambda lo,la:'Brunni' if la>46.8215 else 'Titlis & Jochpass')}
n=sys.argv[1];c=CFG[n];fr=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'));ck=math.cos(fr['lat']*math.pi/180)
q=np.load(f'{H}/{n}-alti.npz');A=q['a'].astype(np.float32);bb=q['b'];gy,gx=np.gradient(A,10.);SL=np.degrees(np.arctan(np.hypot(gx,gy)))
def loc(p):lo,la=p;return((lo*math.pi/180*R-fr['bx0'])*ck,(fr['by1']-R*math.log(math.tan(math.pi/4+la*math.pi/360)))*ck)
def raw(P):   # local metres -> raster col,row
    P=np.array(P,float);E,N=transform('EPSG:3857','EPSG:2056',P[:,0]/ck+fr['bx0'],fr['by1']-P[:,1]/ck);return(np.array(E)-bb[0])/10-.5,(bb[3]-np.array(N))/10-.5
def at(m,P):
    x,y=raw(P);i=np.clip(x.astype(int),0,m.shape[1]-2);j=np.clip(y.astype(int),0,m.shape[0]-2);u=x-i;v=y-j
    return m[j,i]*(1-u)*(1-v)+m[j,i+1]*u*(1-v)+m[j+1,i]*(1-u)*v+m[j+1,i+1]*u*v
def L(p):return sum(math.dist(a,b) for a,b in zip(p,p[1:]))
def rdp(p,t):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=math.dist(a,b)
    f=[math.dist(a,x) if d<1e-6 else (lambda s:math.dist(x,(a[0]+s*(b[0]-a[0]),a[1]+s*(b[1]-a[1]))))(max(0,min(1,((x[0]-a[0])*(b[0]-a[0])+(x[1]-a[1])*(b[1]-a[1]))/d/d))) for x in p[1:-1]]
    i=max(range(len(f)),key=f.__getitem__)
    return [a,b] if f[i]<=t else rdp(p[:i+2],t)[:-1]+rdp(p[i+1:],t)
def join(ls,tol=4):
    # one way only continues another when the joint is unambiguous: exactly one line ends and one starts there
    ls=[list(l) for l in ls];go=True
    while go:
        go=False
        for i,a in enumerate(ls):
            nx=[j for j,b in enumerate(ls) if j!=i and math.dist(a[-1],b[0])<tol]
            if nx:
                j=max(nx,key=lambda k:L(ls[k]));ls[i]=a+ls[j][1:];del ls[j];go=True;break
    return ls
def res(p,k):
    s=[0]
    for a,b in zip(p,p[1:]):s.append(s[-1]+math.dist(a,b))
    t=np.linspace(0,s[-1],k);return list(zip(np.interp(t,s,[x[0] for x in p]),np.interp(t,s,[x[1] for x in p])))
slug=lambda s:re.sub(r'[^a-z0-9]+','-',__import__('unicodedata').normalize('NFD',s.lower()).encode('ascii','ignore').decode()).strip('-')
b=c['box'];inb=lambda x:x['bbox']['xmin']>b[0] and x['bbox']['xmax']<b[2] and x['bbox']['ymin']>b[1] and x['bbox']['ymax']<b[3]
G={'novice':'b','easy':'b','intermediate':'r','advanced':'n','expert':'n','freeride':'y'}
F=[];drop=collections.Counter();gr=collections.defaultdict(list);seen=set()
for x in D['land_use']+D['infrastructure']:
    t=dict(x['source_tags'] or [])
    if t.get('piste:type')!='downhill' or not inb(x) or x['id'] in seen:continue
    seen.add(x['id']);p=geom(x['geometry'])
    if p is None:drop['area outline']+=1;continue
    if any(t.get(k)=='yes' for k in('abandoned','disused')) or t.get('piste:abandoned')=='yes':drop['abandoned']+=1;continue
    if t.get('piste:difficulty') not in G:drop['no difficulty']+=1;continue
    m=p[len(p)//2]
    if c['skip'](*m):drop['other resort']+=1;continue
    ref=t.get('piste:ref') or t.get('ref');nm=t.get('piste:name') or (None if t.get('highway') and not ref else (x['names'] or {}).get('primary'))
    g=G[t['piste:difficulty']]
    if t.get('piste:grooming')=='backcountry':g='y'
    if nm and ref:nm=re.sub(r'^'+re.escape(ref)+r'\s*[-–:.]?\s*','',nm) or None
    if nm and 'stillgelegt' in nm:drop['shut run']+=1;continue
    if g=='y' and not ref and 'Talabfahrt' not in (nm or ''):drop['unofficial freeride']+=1;continue
    p=[loc(v) for v in p];h=at(A,[p[0],p[-1]])
    if h[0]<h[1]:p=p[::-1]
    gr[(c['sec'](*m),g,ref or '',nm or '')].append(p)
# a numbered way without a name belongs to the named run with the same number and colour
for k in [k for k in gr if k[2] and not k[3]]:
    o=[j for j in gr if j[:3]==k[:3] and j[3]]
    if o:gr[max(o,key=lambda j:sum(map(L,gr[j])))]+=gr.pop(k)
used=collections.Counter()
for (sec,g,ref,nm),ls in sorted(gr.items()):
    ch=join(ls)
    groups=[ch] if ref or nm else [[l] for l in ch]
    for ch in groups:
        ch=sorted(ch,key=L,reverse=True);m=ch[0]
        if L(m)<40:drop['under 40 m']+=1;continue
        s=res(m,90);pr=at(A,s);sl=at(SL,s);xx,yy=raw(s);i=np.clip(xx.astype(int),0,A.shape[1]-1);j=np.clip(yy.astype(int),0,A.shape[0]-1)
        ax=-gx[j,i].mean();ay=gy[j,i].mean();asp=['N','NE','E','SE','S','SW','W','NW'][round((math.degrees(math.atan2(ax,ay))%360)/45)%8]
        un=not(ref or nm);name=' '.join(v for v in(ref,nm) if v) or {'b':'Unnamed blue piste','r':'Unnamed red piste','n':'Unnamed black piste','y':'Unnamed itinerary'}[g]
        i_=f'{n}-'+('u' if un else 'p-'+slug(name));used[i_]+=1;i_+=f'--{used[i_]}' if used[i_]>1 or un else ''
        cls=np.digitize(sl,[30,35,40,45]);f=dict(id=i_,t='p',g=g,name=name,sec=sec,path=[[[round(a),round(b)] for a,b in rdp(l,2.5)] for l in ch if L(l)>25],len=round(L(m)/50)*50 or 50,top=round(float(pr[0])/10)*10,bot=round(float(pr[-1])/10)*10,asp=asp,prof=[round(float(v)) for v in pr],cls=cls.tolist())
        if un:f['u']=1
        F.append(f)
LT={'gondola':'gondola','cable_car':'cable car','chair_lift':'chair','mixed_lift':'chair','t-bar':'drag','platter':'drag','j-bar':'drag','drag_lift':'drag','rope_tow':'drag'}
ls=collections.defaultdict(list)
for x in D['infrastructure']:
    if x['subtype']!='aerialway' or x['class'] not in LT or not inb(x):continue
    t=dict(x['source_tags'] or []);p=geom(x['geometry'])
    if not p:continue
    nm=(x['names'] or {}).get('primary') or ''
    if t.get('abandoned')=='yes' or t.get('disused')=='yes' or 'stillgelegt' in nm or t.get('access') in('private','restricted','no'):drop['closed or private lift']+=1;continue
    if c['skip'](*p[len(p)//2]):continue
    p=[loc(v) for v in p]
    if at(A,[p[0]])[0]>at(A,[p[-1]])[0]:p=p[::-1]
    p=rdp(p,25);ls[(LT[x['class']],nm or 'Unnamed lift')].append(p)
for (g,nm),v in sorted(ls.items()):
    f=dict(id=f'{n}-l-{slug(nm)}-{g[:2]}',t='l',g=g,name=nm,path=[[[round(z) for z in a],[round(z) for z in e]] for p in v for a,e in zip(p,p[1:])]);F.append(f)
rail=collections.defaultdict(list)
for x in D['segment']:
    if x['class'] in('funicular','narrow_gauge') and inb(x):
        nm=(x['names'] or {}).get('primary');p=geom(x['geometry'])
        if nm and p and not c['skip'](*p[0]) and not any('is_disused' in (r['values'] or []) or 'is_abandoned' in (r['values'] or []) for r in x['rail_flags'] or []):rail[nm].append([loc(v) for v in p])
print(n,'rail',{k:round(sum(map(L,v))) for k,v in rail.items()})
TR={'zermatt':[('Zermatt–Sunnegga funicular','funicular',None),('Gornergrat railway','narrow_gauge',(7.7475,45.9820,7.7860,46.0245))],'engelberg':[('Engelberg–Gerschnialp funicular','funicular',(8.38,46.80,8.41,46.825))]}.get(n,[])
for nm,cl,bx in TR:
    P=[]
    for x in D['segment']:
        if x['class']!=cl or any(set(q['values'] or [])&{'is_disused','is_abandoned'} for q in x['rail_flags'] or []):continue
        g=x['bbox']
        if bx and not(g['xmin']>=bx[0] and g['ymin']>=bx[1] and g['xmax']<=bx[2] and g['ymax']<=bx[3]):continue
        if not bx and (x['names'] or {}).get('primary')!=nm:continue
        p=[loc(v) for v in geom(x['geometry'])];P.append(p)
    J=[l for l in join(P) if L(l)>120];print('rail',nm,len(P),[round(L(l)) for l in J],[round(float(v)) for l in J for v in at(A,[l[0],l[-1]])])
    if J:F.append(dict(id=f'{n}-l-{slug(nm)}',t='l',g='train',name=nm,path=[[[round(a),round(b)] for a,b in rdp(l,3)] for l in J]))
lab=[];X0,Z0=w['x0'],w['z0'];sz=w['w'];ok=lambda p:X0+800<p[0]<X0+sz-800 and Z0+800<p[1]<Z0+sz-800
for typ,mind,cap in(('peak',2300,40),('v',1500,22)):
    C=[]
    for x in D['land' if typ=='peak' else 'division']:
        if not geom(x['geometry']):continue
        p=loc(geom(x['geometry'])[0]);nm=(x['names'] or {}).get('primary')
        if not ok(p) or not nm or(typ=='peak' and not x['elevation']):continue
        inn=0<p[0]<fr['w'] and 0<p[1]<fr['h']
        C.append((x['elevation']+(250 if inn else 0) if typ=='peak' else {'town':9e5,'village':3e5}.get(x['class'],0)+(x['population'] or 0)*10+(2e5 if inn else 0),nm.split(' - ')[0].split(' / ')[0],p,x.get('elevation'),x.get('class')))
    C.sort(reverse=True,key=lambda v:v[0]);T=[]
    for s,nm,p,e,k in C:
        if typ=='v' and k not in('town','village','city'):continue
        if all(math.dist(p,o[2])>mind for o in T) and nm not in[o[1] for o in T]:T.append((s,nm,p,e))
        if len(T)>=cap:break
    for s,nm,p,e in T:
        if typ=='peak':
            d=np.linspace(-120,120,25);h=at(A,[(p[0]+a,p[1]+b) for a in d for b in d]).max()
            if abs(h-e)>40:print('peak height mismatch, skipped',nm,e,round(float(h)));continue
        lab.append(dict(n=nm,**({'e':int(e)} if e else {}),p=[round(p[0]),round(p[1])]))
pickle.dump(dict(rail),open(f'{H}/{n}-rail.pkl','wb'))
json.dump(dict(f=F,lab=lab),open(f'{H}/out/{n}/geo.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dict(f=[],lab=[]),open(f'{H}/out/{n}/geo-wide.json','w'))
P=[f for f in F if f['t']=='p'];print(n,collections.Counter((f['sec'],f['g'],'unnamed' if f.get('u') else 'named') for f in P));print('dropped',dict(drop),'lifts',collections.Counter(f['g'] for f in F if f['t']=='l'))
for f in P:
    if not f.get('u'):print(f['sec'][:3],f['g'],f['name'],f['len'],f['top'],f['bot'],f['asp'],max(f['cls']),len(f['path']),sep='|',end='; ')
print();print('labels',[l['n'] for l in lab]);print(os.path.getsize(f'{H}/out/{n}/geo.json'))
