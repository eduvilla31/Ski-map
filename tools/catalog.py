"""Builds catalog.json, the small route database the start page searches. Run from the repo root after any area's routes change."""
import glob,json,math,os
R=6378137
AREAS={'serre':dict(name='Serre Chevalier',dir='',bx0=718332.5,by1=5618916.5,lat=44.932,wx=[44.937,6.5,2700]),
 'zermatt':dict(name='Zermatt & Cervinia',dir='areas/zermatt/',bx0=846028.130,by1=5788365.379,lat=45.975,wx=[45.98,7.72,3000]),
 'engelberg':dict(name='Engelberg, Andermatt & Grindelwald',dir='areas/engelberg/',bx0=927291.358,by1=5919252.373,lat=46.8,wx=[46.77,8.42,2300]),
 'verbier':dict(name='Verbier & 4 Vallées',dir='areas/verbier/',bx0=798160.7489877715,by1=5812457.491341966,lat=46.115,wx=[46.09,7.29,2700]),
 'formigal':dict(name='Formigal',dir='areas/formigal/',bx0=-52876.75812680494,by1=5285524.662727692,lat=42.7805,wx=[42.77,-0.41,2100])}
# the big map is split into places, each with its own weather and its own card on the Plan page: name, weather point, sections
ZONES={'engelberg':[('Engelberg',[46.77,8.42,2300],[]),('Andermatt & Realp',[46.64,8.60,2300],['Andermatt Gemsstock','Andermatt, Oberalp & Sedrun','Realp & Furka','Andermatt, Realp & Furka','Oberalp & Sedrun','Göschenen, Susten & Maderan','Airolo & Gotthard']),
 ('Grindelwald',[46.63,8.05,2300],['Grindelwald First & Bussalp','Kleine Scheidegg & Männlichen','Grindelwald & Rosenlaui']),('Haslital & Melchsee-Frutt',[46.73,8.23,2100],['Meiringen-Hasliberg','Melchsee-Frutt','Axalp','Haslital, Brienz & Sörenberg','Grimsel & Susten west'])]}
out=dict(v=1,areas={},routes=[])
for k,a in AREAS.items():
    J=lambda n:json.load(open(a['dir']+n))
    F=J('geo.json')['f']+J('geo-wide.json')['f']
    if k=='serre':
        I={i['id']:i for i in J('info.json')}
        for f in F:f.update(I.get(f['id'],{}))
    d=J('dem.json');c=math.cos(math.radians(a['lat']));lon=lambda x:round(math.degrees((x/c+a['bx0'])/R),4);la=lambda z:round(math.degrees(2*math.atan(math.exp((a['by1']-z/c)/R))-math.pi/2),4)
    P=[os.path.basename(os.path.dirname(p)) for p in sorted(glob.glob(a['dir']+'*_*/dem.json'))]     # close-up squares around the first one
    if P:w=J('dem-wide.json');X=[-3*d['w'],3*d['w'],0,3*d['h']];cells=dict(pt=P,cell=[d['w'],d['h']]);B=[la(X[3]),lon(X[0]),la(X[2]),lon(X[1])]
    out['areas'][k]=dict(name=a['name'],wx=a['wx'],box=B if P else [la(d['h']),lon(0),la(0),lon(d['w'])],**(cells if P else {}))
    Z=ZONES.get(k,[])
    if Z:out['areas'][k]['z']=[dict(name=n,wx=w) for n,w,_ in Z]
    zone=lambda f:next((i for i,z in enumerate(Z) if f['sec'] in z[2]),0)
    for f in F:
        if f['t'] in 'ot':
            s=f.get('steep') or [0]*4
            r=dict(a=k,id=f['id'],t=f['t'],n=f['name'],g=f['grade'],from_=f['lift'],len=f['len'],top=f['top'],bot=f['bot'],asp=f['asp'],up=f.get('climb') or 0,
                   k=max([i+1 for i,v in enumerate(s) if v>=1],default=0),above=int(any('run' in z for z in f.get('hz',[]))),way=(f.get('diff') or [0,0,0,3])[3],gla=f.get('gla',0),
                   fix=f.get('fix',0),txt=f['text'],**({'z':zone(f)} if Z else {}))
            if f.get('nl'):r['nl']=1;r['gla']=r['gla'] or 1
            if 'Marked yellow' in (f.get('line') or ''):r['y']=1
            if f['t']=='t' and (f['lift'].endswith(' hut') or f.get('hut')):r['hut']=1
            if f.get('rating'):r['rate']=f['rating']
        elif f['t']=='p' and not f.get('u') and not f.get('closed') and f.get('top') and f.get('path'):
            r=dict(a=k,id=f['id'],t='p',n=f['name'],g=f['g'],len=f['len'],top=f['top'],bot=f['bot'],**({'z':zone(f)} if Z else {}))
        else:continue
        out['routes'].append(r)
json.dump(out,open('catalog.json','w'),ensure_ascii=False,separators=(',',':'))
import collections;print(collections.Counter((r['a'],r['t']) for r in out['routes']),{k:v['box'] for k,v in out['areas'].items()})
