"""Roads and car parks for each area, and where to park for each ski tour. Writes roads.json next to geo.json.

Data: Overture Maps (OpenStreetMap). First run: python3 tools/roads.py fetch <folder>   (needs pyarrow and internet)
Then from the repo root: python3 tools/roads.py <folder>
"""
import collections,concurrent.futures as cf,io,json,math,os,pickle,re,struct,sys,urllib.request
R=6378137
AREAS={'serre':('',718332.5,5618916.5,44.932,(6.20,44.70,6.85,45.18)),'zermatt':('areas/zermatt/',846028.130,5788365.379,45.975,(7.45,45.82,7.98,46.14)),
 'engelberg':('areas/engelberg/',927291.358,5919252.373,46.8,(7.83,46.46,8.83,46.97)),'verbier':('areas/verbier/',798160.7489877715,5812457.491341966,46.115,(7.02,45.93,7.57,46.30)),
 'formigal':('areas/formigal/',-52876.75812680494,5285524.662727692,42.7805,(-0.68,42.60,-0.12,42.99))}
MAIN={'motorway','trunk','primary','secondary'};MINOR={'tertiary','unclassified','residential','living_street'}
CHECK='Check that the road is open.'
# where to leave the car when a tour starts at a lift, a hut or a road that snow can block: (lat, lon, how to go on)
TASCH=(46.06879,7.77502,'Zermatt is car-free. Park in Täsch and take the train to Zermatt.')
TITLIS=(46.8162,8.3966,'Park at the Titlis valley station and take the lifts.')
METTLEN=(46.85666,8.3675,'Park at Mettlen, by the valley station of the Rugisbalm cable car. Check that it is running.')
FELL=(46.88341,8.4211,'Park in Oberrickenbach, by the valley station of the Fell–Chrüzhütte cable car, and take it to Bannalp. Check that it is running.')
BASE={'zermatt':{'*':TASCH,'Täsch hut':(46.06879,7.77502,'Park in Täsch. Snow can close the road up to Täschalp, so check it first.')},
 'engelberg':{'the Engstlensee':TITLIS,'Jochstock chair':TITLIS,'Engelberg ski area':TITLIS,
  'Engstlenalp':(46.8162,8.3966,'Snow can close the road to Engstlenalp. From Engelberg, park at the Titlis valley station and cross by the Jochpass lifts.'),
  'Tannalp':(46.80398,8.27879,'Park at Stöckalp and take the gondola to Melchsee-Frutt, then go on to Tannalp.'),
  'Fürenalp':(46.80186,8.44907,'Park at the Fürenalp valley station and take the cable car.'),
  'Brunni ski area':(46.81919,8.41637,'Park in Engelberg and take the Ristis cable car.'),
  'Oberalppass':(46.6366,8.5936,'The Oberalp Pass road is closed in winter. Park in Andermatt and take the train to the pass.'),
  'Jungfraujoch':(46.6262,8.0186,'Park at the Grindelwald Terminal and take the railway to the Jungfraujoch.'),
  'Bannalp':FELL,'Rugisbalm cable car':METTLEN,'Eggen':METTLEN},
 'verbier':{'Col des Gentianes':(46.0796,7.2110,'Park at Le Châble, by the gondola to Verbier, and take the lifts to the Col des Gentianes.'),'Siviez':(46.13587,7.31673,'Park at Siviez, by the lifts.'),'the Bruson ski area':(46.0796,7.2110,'Park at Le Châble and take the gondola to Bruson, then the lifts.')},
 'formigal':{'Glera de Anayet, reached by the Anayet pistes':(42.77966,-0.41178,'Park at the Anayet car park and take the lifts.')},
 'serre':{'Les Granges de la Vallée Étroite':(45.05032,6.66964,'In winter, cars stop at Pian del Colle, above Bardonecchia in Italy. Walk or skin up the road from there. The col de l’Échelle road from Névache is closed in winter.'),
  'Valfroide, above Les Hières':(45.05685,6.3148,'Les Hières is the last village you can drive to in winter. Go on along the road to Valfroide from there.')}}
def fetch(out):
    import pyarrow as pa,pyarrow.compute as pc,pyarrow.parquet as pq
    B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/';get=lambda u,h={}:urllib.request.urlopen(urllib.request.Request(B+u,headers=h),timeout=40).read()
    rel=sorted(re.findall(r'<Prefix>(release/\d[^<]+)</Prefix>',get('?list-type=2&prefix=release/&delimiter=/').decode()))[-1];print(rel)
    class F(io.RawIOBase):
        def __init__(s,k,n):s.k,s.n,s.p=k,n,0
        def readable(s):return True
        def seekable(s):return True
        def tell(s):return s.p
        def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
        def read(s,n=-1):
            n=s.n-s.p if n<0 else min(n,s.n-s.p)
            if n<=0:return b''
            d=get(s.k,{'Range':f'bytes={s.p}-{s.p+n-1}'});s.p+=len(d);return d
    os.makedirs(out,exist_ok=True)
    for th,ty,cols,vals in(('base','infrastructure',['source_tags'],['parking']),('transportation','segment',[],sorted(MAIN|MINOR))):
        fs=[(k,int(n)) for k,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',get(f'?list-type=2&prefix={rel}theme={th}/type={ty}/').decode())]
        for a,v in AREAS.items():
            b=v[4]
            def go(x):
                f=pq.ParquetFile(F(*x),pre_buffer=True);m=f.metadata;ix={m.schema.column(i).path:i for i in range(m.num_columns)};o=[]
                for g in range(m.num_row_groups):
                    s=lambda c:m.row_group(g).column(ix['bbox.'+c]).statistics
                    if s('xmax').max<b[0] or s('xmin').min>b[2] or s('ymax').max<b[1] or s('ymin').min>b[3]:continue
                    t=f.read_row_group(g,columns=['geometry','names','class','bbox']+cols);t=t.filter(pc.is_in(t['class'],value_set=pa.array(vals)))
                    o+=[r for r in t.to_pylist() if r['bbox']['xmax']>b[0] and r['bbox']['xmin']<b[2] and r['bbox']['ymax']>b[1] and r['bbox']['ymin']<b[3]]
                return o
            with cf.ThreadPoolExecutor(8) as e:L=[r for l in e.map(go,fs) for r in l]
            pickle.dump(L,open(f'{out}/{a}-{ty}.pkl','wb'));print(a,ty,len(L))
def geom(b,o=0):
    def rd(o):
        e='<' if b[o] else '>';t=struct.unpack_from(e+'I',b,o+1)[0]%1000;o+=5;pt=lambda i:struct.unpack_from(e+'2d',b,i)
        if t==1:return[[pt(o)]],o+16
        n=struct.unpack_from(e+'I',b,o)[0];o+=4
        if t==2:return[[pt(o+16*i) for i in range(n)]],o+16*n
        L=[]
        for _ in range(n):
            if t==3:k=struct.unpack_from(e+'I',b,o)[0];L.append([pt(o+4+16*i) for i in range(k)]);o+=4+16*k
            else:g,o=rd(o);L+=g
        return L,o
    return rd(o)[0]
def rdp(p,e):
    if len(p)<3:return p
    a,b=p[0],p[-1];dx,dz=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dz);D=[abs((q[0]-a[0])*dz-(q[1]-a[1])*dx)/n if n else math.dist(a,q) for q in p[1:-1]];m=max(D)
    if m<=e:return[a,b]
    i=D.index(m)+1;return rdp(p[:i+1],e)[:-1]+rdp(p[i:],e)
def merge(L):
    E=collections.defaultdict(list);key=lambda q:(round(q[0]),round(q[1]))
    for i,l in enumerate(L):E[key(l[0])].append(i);E[key(l[-1])].append(i)
    done=set();out=[]
    for i,l in enumerate(L):
        if i in done:continue
        done.add(i);l=list(l)
        for _ in(0,1):
            while 1:
                c=E[key(l[-1])];n=[j for j in c if j not in done]
                if len(c)!=2 or not n:break
                j=n[0];done.add(j);m=L[j];l+=(m if key(m[0])==key(l[-1]) else m[::-1])[1:]
            l=l[::-1]
        out.append(l)
    return out
def area(g):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(g,g[1:])))/2
def build(src,a):
    d,bx,by,la,_=AREAS[a];c=math.cos(math.radians(la));P=lambda q:((math.radians(q[0])*R-bx)*c,(by-math.log(math.tan(math.pi/4+math.radians(q[1])/2))*R)*c)
    ll=lambda p:[round(math.degrees(2*math.atan(math.exp((by-p[1]/c)/R))-math.pi/2),5),round(math.degrees((p[0]/c+bx)/R),5)]
    W,N=(json.load(open(d+f)) for f in('dem-wide.json','dem.json'))
    iw=lambda p:W['x0']+50<p[0]<W['x0']+W['w']-50 and W['z0']+50<p[1]<W['z0']+W['h']-50;im=(lambda p:-34300<p[0]<34300 and 0<p[1]<36500) if a=='engelberg' else lambda p:-300<p[0]<N['w']+300 and -300<p[1]<N['h']+300
    free=lambda p:a=='zermatt' and 45.95<ll(p)[0]<46.055 and 7.69<ll(p)[1]<7.81
    F=[f for n in('geo.json','geo-wide.json') for f in json.load(open(d+n))['f']];T=[f for f in F if f['t']=='t']
    if not d:
        I={i['id']:i for i in json.load(open('info.json'))}
        for f in T:f.setdefault('lift',I.get(f['id'],{}).get('lift',''))
    base=lambda f:BASE[a].get(f['lift'],BASE[a].get('*'))
    at={f['id']:P((base(f)[1],base(f)[0])) if base(f) else f['path'][-1][-1] for f in T};S=list(at.values())
    LS=[p for f in F if f['t']=='l' for l in f['path'] for p in(l[0],l[-1])]
    # car parks
    K=[]
    for r in pickle.load(open(f'{src}/{a}-infrastructure.pkl','rb')):
        t=dict(r['source_tags'] or [])
        if r['class']!='parking' or t.get('access') not in(None,'yes','permissive','customers','unknown'):continue
        g=[P(q) for q in geom(r['geometry'])[0]];p=(sum(q[0] for q in g)/len(g),sum(q[1] for q in g)/len(g));A=area(g);n=(r['names'] or {}).get('primary')
        if not iw(p) or free(p) or re.search(r'autocar|camper|coach|\bbus',n or'',re.I) or t.get('hgv')=='yes':continue
        cu=t.get('access')=='customers';s=min(math.dist(p,q) for q in S);l=min([math.dist(p,q) for q in LS] or[9e9])
        if cu and l>500 and s>250:continue
        cap=int(t['capacity']) if t.get('capacity','').isdigit() else 0
        if s<800 and(A>=90 or not A or n or cap>3) or im(p) and(A>=400 or cap>=15 or n) or A>=1500 or n and not cu and A>300:
            K.append(dict(p=[round(p[0]),round(p[1])],g=ll(p),A=A,**({'n':n} if n else {}),**({'fee':1 if t['fee']!='no' else 0} if t.get('fee') else {}),**({'cu':1} if cu else {})))
    used={};out={}
    for f in T:
        q=at[f['id']];b=base(f);C=[k for k in K if not k.get('cu') or b] or K
        k=min(C if a!='formigal' else K,key=lambda k:math.dist(k['p'],q)+(60 if 0<k['A']<150 else 0));m=round(math.dist(k['p'],f['path'][-1][-1]))
        out[f['id']]=dict(k=K.index(k),**({'x':b[2]} if b else {'d':m}));print(' ',f['id'][:34],'|',f['lift'][:40],'|',round(math.dist(k['p'],q)),'m |',k.get('n'),k['g'],round(k['A']),'fee',k.get('fee'))
    for k in K:k.pop('A')
    # roads
    G=collections.defaultdict(list)
    for r in pickle.load(open(f'{src}/{a}-segment.pkl','rb')):
        if r['class'] not in MAIN|MINOR:continue
        for l in geom(r['geometry']):
            l=[P(q) for q in l];cur=[]
            m=0 if r['class'] in MAIN else 1
            if r['class'] in('residential','living_street') and not im(l[0]) and min(math.dist(l[0],q) for q in S)>1500:continue
            if free(l[len(l)//2]):m=2
            for q in l+[None]:
                if q and iw(q):cur.append(q);continue
                if len(cur)>1:G[m].append(cur)
                cur=[]
    Q=[]
    for m,L in G.items():
        for l in merge(L):
            e=6 if im(l[0]) or im(l[-1]) else 18;l=rdp(l,e)
            if m==1 and len(l)==2 and math.dist(*l)<40:continue
            Q.append([m]+[round(v) for q in l for v in q])
    json.dump(dict(r=Q,k=K,s=out),open(d+'roads.json','w'),ensure_ascii=False,separators=(',',':'))
    print(a,'roads',len(Q),'points',sum(len(q)//2 for q in Q),'km',round(sum(math.dist(q[i:i+2],q[i+2:i+4]) for q in Q for i in range(1,len(q)-3,2))/1000),'parks',len(K),'bytes',os.path.getsize(d+'roads.json'))
if __name__=='__main__':
    sys.setrecursionlimit(20000)
    if sys.argv[1]=='fetch':fetch(sys.argv[2])
    else:
        for a in sys.argv[2:] or AREAS:build(sys.argv[1],a)
