import sqlite3,struct,pickle
from rasterio.warp import transform
d=sqlite3.connect('st/ski_routes_2056.gpkg');d.row_factory=sqlite3.Row
B={'zermatt':(7.60,45.88,7.88,46.07),'engelberg':(8.30,46.72,8.50,46.88)}
def wkb(b,o=0):
    e='<' if b[o] else '>';t,=struct.unpack_from(e+'I',b,o+1);o+=5;k=t%1000;dim=2+(t//1000 in(1,3))+(t//1000==2)+(t//1000==3 and 0)
    if t//1000==3:dim=4
    n,=struct.unpack_from(e+'I',b,o);o+=4
    if k==2:
        v=struct.unpack_from(e+f'{n*dim}d',b,o);return [list(zip(v[::dim],v[1::dim]))],o+8*n*dim
    R=[]
    for _ in range(n):r,o=wkb(b,o);R+=r
    return R,o
out={n:[] for n in B}
for n,q in B.items():
    X,Y=transform('EPSG:4326','EPSG:2056',[q[0],q[2]],[q[1],q[3]])
    for r in d.execute('select * from ski_routes_2056'):
        g=r['geom'];fl=g[3];env={0:0,1:32,2:48,3:48,4:64}[(fl>>1)&7];ev=struct.unpack_from('<4d',g,8) if env else None
        if ev and (ev[1]<X[0] or ev[0]>X[1] or ev[3]<Y[0] or ev[2]>Y[1]):continue
        P,_=wkb(g,8+env)
        if all(X[0]<x<X[1] and Y[0]<y<Y[1] for p in P for x,y in p):
            r=dict(r);r.pop('geom');r['P']=P;out[n].append(r)
    print(n,len(out[n]))
    for r in sorted(out[n],key=lambda r:(r['target_name'] or '')):print(' ',r['fid'],r['discipline'],'|',r['name'],'|',r['name_de'],'|',r['target_name'],r['target_altitude'],r['difficulty'],r['difficulty_en'],'up',r['ascent_altitude'],'dn',r['descent_altitude'],r['ascent_time_label'],r['source_txt'],r['url_sac_en'] and r['url_sac_en'][:90],len(r['P']))
pickle.dump(out,open('tours.pkl','wb'))
