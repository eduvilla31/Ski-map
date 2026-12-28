import json,math,heapq,collections,sys
S=json.load(open('fo/tour.json'));C=math.cos(math.radians(42.78))
d=lambda a,b:math.hypot((a[0]-b[0])*111320*C,(a[1]-b[1])*111320)
G=collections.defaultdict(dict);K=lambda p:(round(p[0],6),round(p[1],6))
for s in S:
    for a,b in zip(s[3],s[3][1:]):
        a,b=K(a),K(b);G[a][b]=G[b][a]=d(a,b)
E=[K(s[3][i]) for s in S for i in(0,-1)]
for a in E:                                   # ends that stop just short of another line
    b=min((v for v in list(G) if v!=a and v not in G[a]),key=lambda v:d(a,v))
    if d(a,b)<15:G[a][b]=G[b][a]=d(a,b)
near=lambda p:min(G,key=lambda v:d(p,v))
def path(*W):
    out=[]
    for a,b in zip(W,W[1:]):
        a,b=near(a),near(b);D={a:0};P={};Q=[(0,a)]
        while Q:
            x,u=heapq.heappop(Q)
            if u==b:break
            if x>D[u]:continue
            for v,l in G[u].items():
                if x+l<D.get(v,1e18):D[v]=x+l;P[v]=u;heapq.heappush(Q,(x+l,v))
        if b not in D:return None
        z=[b]
        while z[-1]!=a:z.append(P[z[-1]])
        out+=z[::-1][1 if out else 0:]
    return out
if __name__=='__main__':
    comp={}
    for v in G:
        if v in comp:continue
        q=[v];comp[v]=v
        while q:
            u=q.pop()
            for t in G[u]:
                if t not in comp:comp[t]=v;q.append(t)
    A_=(-.414,42.7795);Pk=dict(Espel=(-.4379,42.7815),Vert=(-.4608,42.775),Culi=(-.4268,42.7651),Royo=(-.4196,42.7595),Arro=(-.4389,42.7661),Garmet=(-.4304,42.7833),Pira=(-.4396,42.7848),Paso=(-.4472,42.7676),CuelloAnayet=(-.4595,42.7793),Canal=(-.4661,42.8066),Araz=(-.4522,42.823),Iou=(-.4491,42.8294),Peyrelue=(-.3821,42.8077),Astu=(-.4791,42.8123))
    St=dict(Anayet=A_,Espelun=(-.419,42.7819),Glera=(-.415,42.7703),Portalet=(-.4214,42.8145),Araille=(-.3978,42.8196))
    for s,a in St.items():
        for k,p in Pk.items():
            r=path(a,p)
            if r:print(s,'->',k,'end off peak',round(d(near(p),p)),'m len',round(sum(d(x,y) for x,y in zip(r,r[1:]))),'start off',round(d(near(a),a)))
