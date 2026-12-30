# off-piste and tour lines: geometry, danger points, texts
import sys,re,json,pickle,math,heapq,numpy as np
exec(open('vec.py').read().split("slug=lambda")[0])          # frame, terrain, helpers
from PIL import Image,ImageDraw
slug=lambda s:re.sub(r'[^a-z0-9]+','-',__import__('unicodedata').normalize('NFD',(s.replace('–','-').replace('’','-') if n=='verbier' else s).lower().replace('ß','ss')).encode('ascii','ignore').decode()).strip('-')
NY,NX=A.shape;ASPN=['N','NE','E','SE','S','SW','W','NW']
asp_i=(np.round(np.degrees(np.arctan2(-gx,gy))%360/45)%8).astype(int)      # downhill direction
# glacier mask on the raster
gm=Image.new('1',(NX,NY));dr=ImageDraw.Draw(gm)
def rings(b):
    out=[]
    def rd(o):
        e='<' if b[o] else '>';t,=struct.unpack_from(e+'I',b,o+1);o+=5
        if t==3:
            k,=struct.unpack_from(e+'I',b,o);o+=4;rs=[]
            for _ in range(k):
                m,=struct.unpack_from(e+'I',b,o);o+=4;v=struct.unpack_from(e+f'{2*m}d',b,o);o+=16*m;rs.append(list(zip(v[::2],v[1::2])))
            out.append(rs)
        elif t==6:
            k,=struct.unpack_from(e+'I',b,o);o+=4
            for _ in range(k):o=rd(o)
        return o
    rd(0);return out
for x in pickle.load(open(f'{n}-glacier.pkl' if os.path.exists(f'{n}-glacier.pkl') else 'glacier.pkl','rb')):
    try:R_=rings(x['geometry'])
    except Exception:continue
    for rs in R_:
        for k,r in enumerate(rs):
            X,Y=raw([loc(p) for p in r]);dr.polygon(list(zip(X.tolist(),Y.tolist())),fill=0 if k else 1)
GL=np.asarray(gm);print(n,'glacier km2',round(GL.sum()/1e4,1))
cliff=SL>=45
def fromLV(p):lo,la=transform('EPSG:2056','EPSG:4326',[a[0] for a in p],[a[1] for a in p]);return [loc(q) for q in zip(lo,la)]
T={r['fid']:r for r in pickle.load(open(f'{n}-tours.pkl' if os.path.exists(f'{n}-tours.pkl') else 'tours.pkl','rb'))[n]}
def tour(i):return max((fromLV(p) for p in T[i]['P']),key=L)
OSM=collections.defaultdict(list);inb_=lambda x:c['box'][0]<x['bbox']['xmin'] and c['box'][2]>x['bbox']['xmax'] and c['box'][1]<x['bbox']['ymin'] and c['box'][3]>x['bbox']['ymax']
for x in D['land_use']:
    t=dict(x['source_tags'] or [])
    if t.get('piste:difficulty')=='freeride' and inb_(x):
        p=geom(x['geometry']);k=t.get('ref') or (x['names'] or {}).get('primary')
        if p and k:
            p=[loc(v) for v in p];h=at(A,[p[0],p[-1]]);OSM[k].append(p if h[0]>=h[1] else p[::-1])
def osm(k):return max(join(OSM[k]),key=L)
def cut(p,q0=None,q1=None):
    i=0 if q0 is None else min(range(len(p)),key=lambda i:math.dist(p[i],q0));j=len(p)-1 if q1 is None else min(range(len(p)),key=lambda i:math.dist(p[i],q1))
    return p[i:j+1] if i<=j else p[j:i+1][::-1]
def least(W,avoid=None):
    """cheapest way over the 10 m terrain through the given points: dear on steep ground, near cliffs and uphill"""
    from PIL import ImageFilter
    near=np.asarray(Image.fromarray((cliff*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>0
    cost=1+np.clip(SL-33,0,None)**1.5*.12+near*6+cliff*60
    if avoid is not None:cost=cost+avoid*4
    out=[]
    for a,b in zip(W,W[1:]):
        (x0,x1),(y0,y1)=[[int(v) for v in q] for q in raw([a,b])];s=(y0,x0);g=(y1,x1);H_={s:0};P={};Q=[(0,s)];bx=(min(y0,y1)-60,max(y0,y1)+60,min(x0,x1)-60,max(x0,x1)+60)
        while Q:
            d,u=heapq.heappop(Q)
            if u==g:break
            if d>H_[u]:continue
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    v=(u[0]+dy,u[1]+dx)
                    if v==u or not(bx[0]<=v[0]<bx[1] and bx[2]<=v[1]<bx[3]):continue
                    st=10*math.hypot(dx,dy);up=max(0,float(A[v]-A[u]));e=d+st*float(cost[v])+up*25
                    if e<H_.get(v,1e18):H_[v]=e;P[v]=u;heapq.heappush(Q,(e,v))
        z=[g]
        while z[-1]!=s:z.append(P[z[-1]])
        z=z[::-1];E=[bb[0]+(q[1]+.5)*10 for q in z];N=[bb[3]-(q[0]+.5)*10 for q in z];r=fromLV(list(zip(E,N)));out+=r if not out else r[1:]
    s=np.array(out);k=np.ones(9)/9;m=np.pad(s,((4,4),(0,0)),'edge');s2=np.column_stack([np.convolve(m[:,i],k,'valid') for i in(0,1)]);s2[0]=s[0];s2[-1]=s[-1];return [tuple(v) for v in s2]
def above(px,py,h):
    """steep ground over this spot that faces it: aspect sector and height of the highest release point"""
    x,y=int(px),int(py);r=40;j0,j1,i0,i1=max(0,y-r),min(NY,y+r+1),max(0,x-r),min(NX,x+r+1);jj,ii=np.mgrid[j0:j1,i0:i1];dx=(x-ii)*10.;dy=(jj-y)*10.;dist=np.hypot(dx,dy)+1e-6
    dh=A[j0:j1,i0:i1]-h;s=SL[j0:j1,i0:i1];fx=-gx[j0:j1,i0:i1];fy=gy[j0:j1,i0:i1];cs=(fx*dx+fy*(dy*1.))/(np.hypot(fx,fy)*dist+1e-6)
    ok=(dist>20)&(dist<400)&(s>=30)&(s<=55)&(dh>25)&(dh/dist>math.tan(math.radians(24)))&(cs>.8)
    if ok.sum()<14:return None
    q=np.where(ok,dh,-1);k=np.unravel_index(q.argmax(),q.shape);return ASPN[asp_i[j0+k[0],i0+k[1]]],int(round((h+dh[k])/10)*10)
def analyse(p):
    ln=L(p);m=max(60,int(ln/20));s=res(p,m);X,Y=raw(s);h=at(A,s);sl=at(SL,s);i=np.clip(np.round(X).astype(int),0,NX-1);j=np.clip(np.round(Y).astype(int),0,NY-1)
    k=np.digitize(sl,[30,35,40,45]);cl=[]
    for x,y in zip(i,j):
        q=cliff[max(0,y-5):y+6,max(0,x-5):x+6];w=np.argwhere(q);cl.append(None if not len(w) else round(float(min(math.hypot(a-min(5,y),b-min(5,x)) for a,b in w))*10))
    cl=[v if v is not None and v<=50 else None for v in cl];run=[above(X[t],Y[t],float(h[t])) for t in range(m)]
    hot=[k[t]>0 or cl[t] is not None or run[t] is not None for t in range(m)];S=[];t=0;mx=max(6,int(m*.09))
    while t<m:
        if not hot[t]:t+=1;continue
        e=t
        while e+1<m and e-t<mx and any(hot[e+1:e+3]):e+=1
        S.append((t,e));t=e+1
    hz=[]
    for a,b in S:
        if b-a<2 and max(k[a:b+1])<2:continue
        r=range(a,b+1);w=max(r,key=lambda q:sl[q]);z=dict(a=round(a/(m-1),3),b=round(b/(m-1),3),hi=int(round(max(h[a:b+1])/10)*10),lo=int(round(min(h[a:b+1])/10)*10),k=int(max(k[a:b+1])),asp=ASPN[asp_i[j[w],i[w]]],m=round(w/(m-1),3))
        rr=[run[q] for q in r if run[q]]
        if rr:v=max(rr,key=lambda v:v[1]);z['run']=[v[0],v[1]]
        cc=[cl[q] for q in r if cl[q] is not None]
        if cc:z['cl']=int(min(cc))
        hz.append(z)
    g=GL[j,i];return dict(steep=[int(round(100*(sl>=v).mean())) for v in(30,35,40,45)],hz=hz,gl=round(ln*float(g.mean())/100)*100,cf=float(np.mean([v is not None for v in cl])),h=h)
def feat(t,name,p,**kw):
    q=analyse(p);s=res(p,90);pr=at(A,s);X,Y=raw(s);i=np.clip(X.astype(int),0,NX-1);j=np.clip(Y.astype(int),0,NY-1)
    asp=ASPN[round((math.degrees(math.atan2(-gx[j,i].mean(),gy[j,i].mean()))%360)/45)%8]
    f=dict(id=f'{n}-{t}-{slug(name)}',t=t,name=name,path=[[[round(a),round(b)] for a,b in rdp(p,2.5)]],len=round(L(p)/50)*50,top=round(float(q['h'].max())/10)*10,bot=round(float(q['h'].min())/10)*10,asp=asp,prof=[round(float(v)) for v in pr],cls=np.digitize(at(SL,s),[30,35,40,45]).tolist(),steep=q['steep'],hz=q['hz'])
    if q['gl']>=200:f['gla']=q['gl']
    s1=q['steep'][1];dd=[0 if s1<1 else 1 if s1<8 else 2 if s1<20 else 3,0 if q['cf']==0 else 1 if q['cf']<.12 else 2 if q['cf']<.35 else 3]
    f['diff']=dd+list(kw.pop('df'));
    if t=='o':z=sum(f['diff']);f['grade']=1 if z<=3 else 2 if z<=8 else 3
    f.update(kw);return f
