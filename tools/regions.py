"""Which avalanche bulletin regions each off-piste route and tour crosses: updates regions.json for one area.

python3 tools/regions.py engelberg <CH_micro-regions.geojson.json from gitlab.com/eaws/eaws-regions>
"""
import json,math,sys
sys.path.insert(0,'tools');import roads
a=sys.argv[1];d,bx,by,la,_=roads.AREAS[a];c=math.cos(math.radians(la));R=6378137
ll=lambda p:(math.degrees((p[0]/c+bx)/R),math.degrees(2*math.atan(math.exp((by-p[1]/c)/R))-math.pi/2))
P=[]
for f in json.load(open(sys.argv[2]))['features']:
    if f['properties'].get('end_date'):continue
    g=f['geometry'];M=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for r in M:P.append((f['properties']['id'],r[0],min(q[0] for q in r[0]),max(q[0] for q in r[0]),min(q[1] for q in r[0]),max(q[1] for q in r[0])))
def at(x,y):
    for i,r,x0,x1,y0,y1 in P:
        if x0<=x<=x1 and y0<=y<=y1:
            s=False
            for (a,b),(e,f) in zip(r,r[1:]+r[:1]):
                if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a:s=not s
            if s:return i
G=json.load(open('regions.json'));F=json.load(open(d+'geo.json'))['f'];new=0;ch=[];used=set()
for f in F:
    if f['t'] not in 'ot':continue
    pts=[q for p in f['path'] for q in p[::max(1,len(p)//25)]+[p[-1]]] or [e[:2] for e in f.get('ends',[])];ids=[]
    for q in pts:
        i=at(*ll(q))
        if i and i not in ids:ids.append(i)
    old=G['route'].get(f['id'])
    if old:
        if set(old)!=set(ids):ch.append((f['id'],old,ids))
        continue
    assert ids,f['id'];G['route'][f['id']]=ids;new+=1;used|=set(ids)
print('new',new,'different from before, kept as they were:',ch[:5],'names missing',sorted(used-set(G['name'])));json.dump(G,open('regions.json','w'),ensure_ascii=False,separators=(',',':'))
