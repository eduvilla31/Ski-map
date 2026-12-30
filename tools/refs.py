"""Where each piste, lift and OpenStreetMap route line comes from: writes refs.json, feature id -> OpenStreetMap way numbers.

From the repo root: python3 tools/refs.py <folder with *-src-land_use.pkl and *-src-infrastructure.pkl>
A mapped way counts as a source when at least 60% of it lies within 15 m of our line and it is the same kind of thing,
or when it covers at least 40% of our line. Off-piste routes and tours only get one when their own source list names OpenStreetMap.
"""
import collections,json,math,pickle,struct,sys,numpy as np
sys.path.insert(0,'tools');import roads
R=6378137;SRC={'engelberg':'big'};LIFT={'gondola','cable_car','chair_lift','mixed_lift','t-bar','platter','j-bar','drag_lift','rope_tow','magic_carpet','funicular'}
def geom(b):
    e='<' if b[0]==1 else '>';t,=struct.unpack(e+'I',b[1:5])
    if t==2:n,=struct.unpack(e+'I',b[5:9]);v=struct.unpack(e+f'{2*n}d',b[9:9+16*n]);return list(zip(v[::2],v[1::2]))
    if t==3:n,=struct.unpack(e+'I',b[9:13]);v=struct.unpack(e+f'{2*n}d',b[13:13+16*n]);return list(zip(v[::2],v[1::2]))
def dense(p,s=12):
    o=[]
    for a,b in zip(p,p[1:]):
        k=max(1,int(math.dist(a,b)/s));o+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return np.array(o+[p[-1]],float)
def cells(P,t):
    return {(i+a,j+b) for i,j in (P//t).astype(int) for a in(-1,0,1) for b in(-1,0,1)}
def main():
    from collections import defaultdict
    INF={i['id']:i for i in json.load(open('info.json'))};OUT={};miss=defaultdict(list)
    for area,(d,bx,by,lat,_) in roads.AREAS.items():
        ck=math.cos(lat*math.pi/180);loc=lambda q:((q[0]*math.pi/180*R-bx)*ck,(by-R*math.log(math.tan(math.pi/4+q[1]*math.pi/360)))*ck)
        W=[]
        for k in('land_use','infrastructure'):
            for x in pickle.load(open(f'{sys.argv[1]}/{SRC.get(area,area)}-src-{k}.pkl','rb')):
                t=dict(x['source_tags'] or []);kind='l' if x['class'] in LIFT and x['subtype']=='aerialway' else 'p' if t.get('piste:type') in('downhill','skitour','connection') else None
                if not kind:continue
                r=[s['record_id'] for s in x['sources'] if s['dataset']=='OpenStreetMap'];p=geom(x['geometry'])
                if r and p and r[0][0]=='w':W.append((kind,int(r[0][1:].split('@')[0]),dense([loc(q) for q in p])))
        G=defaultdict(list)
        for i,(k,w,P) in enumerate(W):
            for c in {tuple(v) for v in (P//200).astype(int)}:G[c].append(i)
        F=json.load(open(d+'geo.json'))['f']+json.load(open(d+'geo-wide.json'))['f']
        for f in F:
            if not f['path'] or f['id'] in OUT or f['t'] in'ot' and not any('openstreetmap' in u for _,u in f.get('src') or INF.get(f['id'],{}).get('src') or []):continue
            kind='l' if f['t']=='l' else 'p';hits=collections.Counter()
            for p in f['path']:
                D=dense(p);near={i for c in {tuple(v) for v in (D//200).astype(int)} for a in(-1,0,1) for b in(-1,0,1) for i in G.get((c[0]+a,c[1]+b),())}
                for i in near:
                    if W[i][0]!=kind:continue
                    Q=W[i][2];H=np.hypot(Q[:,None,0]-D[None,:,0],Q[:,None,1]-D[None,:,1])<(25 if kind=='l' else 15)
                    if H.any(1).mean()>=.6 or H.any(0).mean()>=.4:hits[W[i][1]]+=int(H.any(0).sum())
            if hits:OUT[f['id']]=[w for w,c in hits.most_common(5) if c>=.3*max(hits.values())]
            else:miss[area+' '+f['t']].append(f.get('name',f['id']))
        print(area,len(W),{t:f"{sum(f['id'] in OUT for f in F if f['t']==t)}/{sum(f['t']==t for f in F)}" for t in'plot'})
    for k,v in miss.items():print('none:',k,v)
    json.dump(OUT,open('refs.json','w'),separators=(',',':'))
if __name__=='__main__':main()
