"""Work out how to reach each off-piste route from the closest lift, and how to get back.

For every area it follows the mapped pistes downhill (heights from the terrain grid). Where a gap
is left between a piste or lift and the route, it looks for a way across ground under 27 degrees (30 at most between grid points).
If there is none, no line is written and the app says so. Writes access.json for the app. Valley finishes use roads and
paths from Overture Maps, saved in access-roads.json.
Run from the repo root: python3 tools/access.py (name areas to only print them)
"""
import base64,glob,heapq,json,math,os,sys
import numpy as np
AREAS={'serre':'','zermatt':'areas/zermatt/','engelberg':'areas/engelberg/','formigal':'areas/formigal/','verbier':'areas/verbier/'}
STEP,JOIN,LIFT,TOUCH,MAXS=20,30,180,60,27
class Dem:
    def __init__(s,b):
        s.g=[]
        for n in['dem.json',*[p[len(b):] for p in sorted(glob.glob(b+'*_*/dem.json'))],'dem-wide.json']:
            d=json.load(open(b+n));h=np.frombuffer(base64.b64decode(d['z']),'<u2').reshape(d['ny'],d['nx'])*d['step']+d['base']
            s.g.append((d.get('x0',0),d.get('z0',0),d['w']/(d['nx']-1),d['h']/(d['ny']-1),h,d['w'],d['h']))
    def at(s,x,z):
        for x0,z0,cx,cz,h,w,H in s.g:
            if x0<=x<=x0+w and z0<=z<=z0+H:
                u=min((x-x0)/cx,h.shape[1]-1.001);v=min((z-z0)/cz,h.shape[0]-1.001);i,j=int(u),int(v);u-=i;v-=j
                return float(h[j,i]*(1-u)*(1-v)+h[j,i+1]*u*(1-v)+h[j+1,i]*(1-u)*v+h[j+1,i+1]*u*v)
        return float('nan')
    def slope(s,x,z,r=10):
        return math.degrees(math.atan(math.hypot(s.at(x+r,z)-s.at(x-r,z),s.at(x,z+r)-s.at(x,z-r))/(2*r)))
def resample(p):
    o=[tuple(p[0])]
    for a,b in zip(p,p[1:]):
        n=max(1,math.ceil(math.dist(a,b)/STEP));o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return o
class Net:
    def __init__(s,area):
        b=AREAS[area];s.area=area;s.dem=Dem(b);s.fs=[f for n in('geo.json','geo-wide.json') for f in json.load(open(b+n))['f']]
        s.inf={i['id']:i for i in json.load(open(b+'info.json'))} if os.path.exists(b+'info.json') else {}
        s.P=[];s.tips=[];s.own=[];s.E=[];s.H=[]
        for f in s.fs:
            if not f['path'] or f['t'] not in'po':continue
            if f['t']=='o' and not(area=='zermatt' and f['id'].split('-')[2].isdigit()):continue
            for p in f['path']:
                if len(p)<2:continue
                q=resample(p);h=[s.dem.at(*v) for v in q];k=np.convolve(np.pad(h,2,'edge'),np.ones(5)/5,'valid');i0=len(s.P)
                for v,y in zip(q,k):s.P.append(v);s.own.append(f);s.H.append(float(y));s.E.append([])
                s.tips+=[i0,len(s.P)-1]
                for i in range(len(q)-1):
                    d=math.dist(q[i],q[i+1])
                    for a,c in((i,i+1),(i+1,i)):
                        g=(k[c]-k[a])/max(d,1)
                        # OpenStreetMap draws pistes downhill, so small bumps in the heights do not block that way
                        if g<.05 or c>a and k[0]-k[-1]>10:s.E[i0+a].append((i0+c,d*(1+(0 if g<=0 else 4 if g<.05 else 40))*(8 if f['t']=='o' else 1)))
        A=np.array(s.P);s.A=A
        from collections import defaultdict
        G=defaultdict(list)
        for i,v in enumerate(s.P):G[int(v[0]//JOIN),int(v[1]//JOIN)].append(i)
        for i,v in enumerate(s.P):
            cx,cz=int(v[0]//JOIN),int(v[1]//JOIN)
            for a in(-1,0,1):
                for c in(-1,0,1):
                    for j in G.get((cx+a,cz+c),()):
                        d=math.dist(v,s.P[j])
                        if s.own[j] is not s.own[i] and d<=JOIN:s.E[i].append((j,d*1.5+10))
        # OpenStreetMap leaves small gaps between pistes that meet
        for i in s.tips:
            for j,d in s.near(s.P[i],90):
                if s.own[j] is not s.own[i] or d>STEP*1.1:
                    for a,c in((i,j),(j,i)):
                        if s.H[c]-s.H[a]<5 and s.own[i]['t']==s.own[j]['t']=='p':s.E[a].append((c,d*2+20))
        s.L=[]
        for f in s.fs:
            if f['t']!='l' or not f['path']:continue
            a,c=f['path'][0][0],f['path'][-1][-1];ha,hc=s.dem.at(*a),s.dem.at(*c)
            if hc<ha:a,c=c,a
            two=f['g'] in('gondola','cable','train') or abs(ha-hc)<40
            s.L.append((f,a,c,two))
    def near(s,p,r):
        if not len(s.A):return[]
        d=np.hypot(s.A[:,0]-p[0],s.A[:,1]-p[1]);return[(int(i),float(d[i])) for i in np.nonzero(d<=r)[0]]
    def grid(s,c,r=1500,C=20):
        """Open ground under MAXS degrees around c."""
        n=int(r//C);ok={}
        for i in range(-n,n+1):
            for j in range(-n,n+1):
                x,z=c[0]+i*C,c[1]+j*C
                if s.dem.slope(x,z)<=MAXS:ok[i,j]=(x,z,s.dem.at(x,z))
        return ok,C
    def solve(s,p,mode,skip=None):
        """mode in: lift top -> p. mode out: p -> lift you can board."""
        ends=[]
        for f,a,c,two in s.L:
            for q in([c,a] if two else[c]) if mode=='in' else([a,c] if two else[a]):ends.append((f,q))
        touch=[(i,d) for i,d in s.near(p,TOUCH) if s.own[i] is not skip]
        direct=[(e,math.dist(e[1],p)) for e in ends if math.dist(e[1],p)<=LIFT]
        ok,C=({},20) if touch or direct else s.grid(p)
        nodes={};adj={}
        def nb(k):
            t=k[0]
            if t=='S':
                for i,(f,q) in enumerate(ends):yield('L',i),(300 if f['g']=='train' else 0)
            elif t=='L':
                q=ends[k[1]][1]
                if mode=='in':
                    for i,d in s.near(q,LIFT):
                        if s.own[i] is not skip:yield('P',i),d*2
                    if math.dist(q,p)<=LIFT:yield('X',),math.dist(q,p)*2
                    g=cell(q)
                    if g in ok:yield('G',*g),100
            elif t=='P':
                i=k[1]
                for j,w in s.E[i]:
                    if s.own[j] is not skip:yield('P',j),w
                v=s.P[i]
                if mode=='in':
                    if touch:
                        d=math.dist(v,p)
                        if d<=TOUCH:yield('X',),d*2
                    else:
                        g=cell(v)
                        if g in ok:yield('G',*g),100
                else:
                    for e in lift_at.get(i,()):yield e
            elif t=='G':
                _,i,j=k;x,z,h=ok[i,j]
                if mode=='in' and i==j==0:yield('X',),0
                if mode=='out':
                    for m in by.get((i,j),()):yield m
                for a in(-1,0,1):
                    for c in(-1,0,1):
                        g=(i+a,j+c)
                        if (a or c) and g in ok:
                            d=C*math.hypot(a,c);u=max(0,ok[g][2]-h)
                            if u/d<.45:yield('G',*g),d*3+u*15
            elif t=='O':
                for i,d in touch:yield('P',i),d*2
                for i,(f,q) in enumerate(ends):
                    if math.dist(q,p)<=LIFT:yield('L',i),math.dist(q,p)*2
                if (0,0) in ok:yield('G',0,0),100
        def cell(q):return round((q[0]-p[0])/C),round((q[1]-p[1])/C)
        lift_at={};by={};tips=set(s.tips)
        if mode=='out':
            for i,(f,q) in enumerate(ends):
                for j,d in s.near(q,LIFT):lift_at.setdefault(j,[]).append((('L',i),d*2))
                for j,d in s.near(q,350):
                    if d>LIFT and j in tips and abs(s.H[j]-s.dem.at(*q))<d*.12:lift_at.setdefault(j,[]).append((('L',i),d*4))
                by.setdefault(cell(q),[]).append((('L',i),0))
            if ok:
                for i,v in enumerate(s.P):
                    if s.own[i] is not skip:by.setdefault(cell(v),[]).append((('P',i),0))
        src=('S',) if mode=='in' else('O',);D={src:0};B={};H=[(0,0,src)];c=0
        while H:
            d,_,k=heapq.heappop(H)
            if d>D[k]:continue
            if k[0]==('X' if mode=='in' else'L'):break
            for m,w in nb(k):
                if d+w<D.get(m,1e18):D[m]=d+w;B[m]=k;c+=1;heapq.heappush(H,(d+w,c,m))
        else:return None
        path=[k]
        while k in B:k=B[k];path.append(k)
        path=path[::-1];li=[k for k in path if k[0]=='L'][0];f,q=ends[li[1]]
        pt=lambda k:q if k[0]=='L' else p if k[0]in'XO' else s.P[k[1]] if k[0]=='P' else ok[k[1:]][:2]
        legs=[]
        for k in path:
            if k[0]=='S':continue
            o=s.own[k[1]]['id'] if k[0]=='P' else 'open' if k[0]=='G' else None;v=pt(k)
            if o and(not legs or legs[-1][0]!=o):legs.append([o,[legs[-1][1][-1]] if legs else[pt(path[path.index(k)-1])] if path.index(k)>0 and path[path.index(k)-1][0]!='S' else[]])
            if not legs:legs.append(['st',[]])
            if o is None and legs[-1][1] and legs[-1][1][-1]==v:continue
            legs[-1][1].append(v)
        return f,q,legs
def tidy(p,e=6):
    if len(p)<3:return p
    a,b=p[0],p[-1];L=math.dist(a,b) or 1;m=max(range(1,len(p)-1),key=lambda i:abs((b[0]-a[0])*(a[1]-p[i][1])-(a[0]-p[i][0])*(b[1]-a[1]))/L if math.dist(a,b)>1 else math.dist(a,p[i]))
    d=abs((b[0]-a[0])*(a[1]-p[m][1])-(a[0]-p[m][0])*(b[1]-a[1]))/L if math.dist(a,b)>1 else math.dist(a,p[m])
    return[a,b] if d<=e else tidy(p[:m+1],e)[:-1]+tidy(p[m:],e)
def measure(n,p):
    q=resample(p) if len(p)>1 else p;h=[n.dem.at(*v) for v in q]
    return{'m':round(sum(math.dist(a,b) for a,b in zip(q,q[1:]))),'a':round(h[0]),'b':round(h[-1]),'up':round(sum(max(0,b-a) for a,b in zip(h[::3],h[3::3]))),'s':round(max(n.dem.slope(*v) for v in q))}
def run(n,p,mode,skip=None):
    r=n.solve(p,mode,skip)
    if not r:return None
    f,q,legs=r;S=[]
    for o,v in legs:
        w=measure(n,v)
        if S and w['m']<25 and o!='open':S[-1]['p']+=v[1:];continue
        if S and S[-1]['r']==o:S[-1]['p']+=v[1:];continue
        S.append({'r':o,'p':v})
    for x in S:x.update(measure(n,x['p']));x['p']=[[round(a),round(b)] for a,b in tidy(x['p'])]
    return{'l':f['id'],'q':[round(v) for v in q],'s':S}
# where the published description names another lift than the shortest way
PREFER={'engelberg-o-small-sulz':'Trübsee – Jochpass','zermatt-o-49-bielti':'Matterhorn Express 2','balme':'Vallons','grotte':'Vallons','prorel':'Prorel','engelberg-o-ristis-valley-run':'Luftseilbahn Engelberg-Ristis',**{'formigal-o-'+k:'Collado' for k in('garmo-la-mina','arrigal','chinepros','saleras')}}
# finishes at a village, and starts that no lift or piste really leads to
VILLAGE={'verbier-o-bruson-itinerary':'Bruson','verbier-o-le-chable-itinerary':'Le Châble'};NOIN={'verbier-o-le-chable-itinerary'}
def town(n,p,skip):
    """Closest village you can reach on pistes alone."""
    T=[l for f in('geo.json','geo-wide.json') for l in json.load(open(AREAS[n.area]+f))['lab'] if not l.get('e')]
    D={i:d for i,d in n.near(p,TOUCH) if n.own[i] is not skip};H=[(d,i) for i,d in D.items()];heapq.heapify(H);M={i:d for i,d in D.items()}
    while H:
        d,i=heapq.heappop(H)
        if d>D[i]:continue
        for j,w in n.E[i]:
            if n.own[j] is not skip and n.own[j]['t']=='p' and d+w<D.get(j,1e18):D[j]=d+w;M[j]=M[i]+math.dist(n.P[i],n.P[j]);heapq.heappush(H,(d+w,j))
    o=[]
    for l in T:
        k=min(M,key=lambda i:math.dist(l['p'],n.P[i]),default=None)
        if k is not None and math.dist(l['p'],n.P[k])<1300 and n.H[k]-n.dem.at(*l['p'])<150:o.append((round(M[k]),l['n']))
    if o:return dict(zip('mn',min(o)))
def clean(r):
    """Drop the few metres around stations, name real gaps."""
    if not r:return r
    o=[]
    for x in r['s']:
        if x['r']=='st':
            if x['m']<=60:continue
            x['r']='open'
        if o and o[-1]['r']==x['r']:o[-1]['p']+=x['p'][1:];o[-1]['m']+=x['m'];o[-1]['b']=x['b'];o[-1]['up']+=x['up'];o[-1]['s']=max(o[-1]['s'],x['s'])
        else:o.append(x)
    for x in o:
        if x['r']!='open':x.pop('s')
        x.pop('a');x.pop('b')
    r['s']=o;return r
if __name__=='__main__':
    ROAD=json.load(open('tools/access-roads.json'));OUT={}
    for area in sys.argv[1:] or AREAS:
        n=Net(area);name={f['id']:f.get('name') or n.inf.get(f['id'],{}).get('name') for f in n.fs}
        for f in n.fs:
            if f['t']!='o' or not f['path']:continue
            i={**f,**n.inf.get(f['id'],{})};s,e=tuple(f['path'][0][0]),tuple(f['path'][-1][-1]);A={}
            all_=n.L;w=PREFER.get(f['id'])
            if f.get('hike'):
                w=w or 'Cucumelle';l,a,c,t=[l for l in n.L if l[0]['name']==w][0];A['in']={'l':l['id'],'q':[round(v) for v in f['hike'][0]],'s':[{'r':'walk','m':f['hlen'],'up':f['climb']}]}
            else:
                if w:n.L=[l for l in all_ if l[0]['name']==w]
                A['in']=clean(run(n,s,'in',f))
                if A['in']:
                    x=A['in']['s'][:1]
                    if x and x[0]['r']=='open' and x[0]['s']>30 and x[0]['m']<=100:A['in']['gap']=x[0]['m'];A['in']['s']=A['in']['s'][1:]
                else:
                    d,l,c=min(((math.dist(c,s),l,c) for l,a,c,t in n.L),key=lambda v:v[0])
                    if d<1500:A['far']={'l':l['id'],'q':[round(v) for v in c],'m':round(d),'up':round(n.dem.at(*s)-n.dem.at(*c))}
            n.L=all_
            if f['id'] in ROAD:
                r=ROAD[f['id']];m=measure(n,r['p']);A['out']={'s':[{'r':'road','p':r['p'],'m':m['m'],'up':m['up'],'main':r['main']}]}
                if r['to'][:2]=='l:':A['out']['l']=[l[0]['id'] for l in n.L if l[0]['name']==r['to'][2:]][0];A['out']['q']=r['p'][-1]
                else:A['out']['v']=r['to']
            else:
                A['out']=clean(run(n,e,'out',f));t=town(n,e,f)
                if A['out'] and t:A['out']['t']=t
                v=[l['n'] for F in('geo.json','geo-wide.json') for l in json.load(open(AREAS[area]+F))['lab'] if not l.get('e') and math.dist(l['p'],e)<700]
                if not A['out'] and v:A['out']={'v':v[0],'s':[]}
            if f['id'] in VILLAGE:
                A['out']={'v':VILLAGE[f['id']],'s':[]}
            if f['id'] in NOIN:A['in']=None
            for m in('in','out'):
                if A.get(m,0) is None:del A[m]
                for x in A.get(m,{}).get('s',()):
                    if x['r']=='open' and x['s']>30:print('STEEP',f['id'],m,x['s'])
            OUT[f['id']]=A
            print('\n#',area,i['name'],'| says:',i['lift'])
            for m,r in A.items():print('  ',m,name.get(r.get('l')),r.get('v',''),[(name.get(x['r'],x['r']),x['m'],'up',x['up'],x.get('s','')) for x in r.get('s',())],r.get('t',''),(r['m'],r['up']) if m=='far' else '')
        if area=='engelberg':
            L={l[0]['name']:l for l in n.L};a=L['Luftseilbahn Titlis-Rotair'];c=L['Luftseilbahn Engelberg-Fürenalp']
            OUT['engelberg-o-galtiberg']={'in':{'l':a[0]['id'],'q':a[2],'s':[]},'out':{'l':c[0]['id'],'q':c[1],'s':[],'bus':1}}
    if len(sys.argv)<2:json.dump(OUT,open('access.json','w'),separators=(',',':'),ensure_ascii=False)
