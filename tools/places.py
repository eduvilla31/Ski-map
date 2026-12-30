"""Makes places.json: areas with routes, their parts, other ski resorts (OpenStreetMap through Overture, land_use class winter_sports), towns and mountain ranges.
usage: places.py <resorts.pkl>"""
import json,math,pickle,re,sys,pathlib,unicodedata
R=pathlib.Path(__file__).resolve().parent.parent;c=json.load(open(R/'catalog.json'));P=[]
AK={'serre':'Briançon Monêtier Villeneuve Chantemerle Serre Che','zermatt':'Matterhorn Cervino Valtournenche','engelberg':'Titlis','formigal':'Aragon Panticosa','verbier':'Nendaz Veysonnaz Thyon Bruson La Tzoumaz Siviez Savoleyres Mont Fort Four Valleys Quatre Vallees'}
N={'engelberg':'Engelberg'}
for k,a in c['areas'].items():P.append(dict(n=a['name'],k='a',a=k,la=a['wx'][0],lo=a['wx'][1],o=AK[k],**({'l':{'zermatt':'Zermatt','engelberg':'Engelberg & Andermatt','verbier':'Verbier'}[k]} if k in('zermatt','engelberg','verbier') else {})))
cosr=lambda la:math.cos(la*math.pi/180)
F={'serre':(718332.5,5618916.5,44.932,''),'zermatt':(846028.130,5788365.379,45.975,'areas/zermatt/'),'engelberg':(927291.358,5919252.373,46.8,'areas/engelberg/'),'verbier':(798160.7489877715,5812457.491341966,46.115,'areas/verbier/'),'formigal':(-52876.758,5285524.6627,42.7805,'areas/formigal/')}
SEC={}
for k,(bx,by,lat,d) in F.items():
    ck=cosr(lat);L=json.load(open(R/d/'geo.json'))['f']+json.load(open(R/d/'geo-wide.json'))['f'];info={i['id']:i for i in json.load(open(R/'info.json'))} if k=='serre' else {}
    for f in L:
        s=f.get('sec') or info.get(f['id'],{}).get('sec')
        if s and f['path'] and f['t'] in'pot':
            x,z=f['path'][0][len(f['path'][0])//2][:2];SEC.setdefault((k,s,f['t']),[]).append((math.degrees(2*math.atan(math.exp((by-z/ck)/6378137))-math.pi/2),math.degrees((x/ck+bx)/6378137)))
seen=set()
for (k,s,t),v in SEC.items():
    if t!='p' or (k,s) in seen:continue
    seen.add((k,s));m=lambda i:sorted(q[i] for q in v)[len(v)//2];P.append(dict(n=s,k='s',a=k,la=round(m(0),4),lo=round(m(1),4)))
P+=[dict(n=n,k='s',a='engelberg',la=la,lo=lo) for n,la,lo in[('Andermatt',46.636,8.594),('Grindelwald',46.624,8.041),('Realp',46.598,8.502),('Meiringen',46.728,8.187),('Sedrun',46.68,8.77),('Engelberg',46.8206,8.4014)]]+[dict(n='Breuil-Cervinia',k='s',a='zermatt',la=45.9349,lo=7.6319)]
T='''Paris 48.857 2.352 1|London 51.507 -0.128 1|Madrid 40.417 -3.703 1|Barcelona 41.387 2.17 1|Lisbon 38.722 -9.139 1|Rome 41.903 12.496 1|Berlin 52.52 13.405 1|Vienna 48.208 16.373 1|Munich 48.137 11.575 1|Zurich 47.377 8.541 1|Oslo 59.914 10.752 1|Stockholm 59.329 18.069 1|Warsaw 52.23 21.012 1|Budapest 47.498 19.04 1|Athens 37.984 23.728 1|Prague 50.075 14.438 1|Brussels 50.85 4.352 1|Copenhagen 55.676 12.568 1|Bucharest 44.427 26.103 1|Sofia 42.698 23.322 1|Dublin 53.35 -6.26 1|Edinburgh 55.953 -3.188 1|Helsinki 60.17 24.938 1|Belgrade 44.787 20.457 1|Zagreb 45.815 15.982 1
Basel 47.56 7.589|Bern 46.948 7.447|Geneva 46.204 6.143|Lausanne 46.52 6.633|Lucerne 47.05 8.309|Interlaken 46.686 7.863|Sion 46.233 7.36|Brig 46.316 7.988|Chur 46.85 9.532|Lugano 46.004 8.951|Lyon 45.764 4.836|Grenoble 45.188 5.724|Marseille 43.296 5.37|Nice 43.71 7.262|Turin 45.07 7.687|Milan 45.464 9.19|Verona 45.438 10.992|Venice 45.441 12.316|Bolzano 46.498 11.355|Trento 46.07 11.121|Aosta 45.737 7.32|Innsbruck 47.269 11.404|Salzburg 47.81 13.055|Graz 47.071 15.44|Ljubljana 46.056 14.506|Annecy 45.899 6.129|Chambéry 45.565 5.918|Gap 44.559 6.079|Briançon 44.898 6.643|Toulouse 43.605 1.444|Bordeaux 44.838 -0.579|Pau 43.295 -0.371|Perpignan 42.689 2.895|Zaragoza 41.649 -0.889|Huesca 42.14 -0.409|Jaca 42.569 -0.549|Pamplona 42.812 -1.646|Bilbao 43.263 -2.935|San Sebastián 43.318 -1.981|Oviedo 43.362 -5.849|León 42.599 -5.572|Santander 43.462 -3.81|Granada 37.177 -3.599|Seville 37.389 -5.984|Valencia 39.47 -0.376|Málaga 36.721 -4.421|Andorra la Vella 42.507 1.522|Lleida 41.618 0.62|Girona 41.979 2.821|Strasbourg 48.573 7.752|Stuttgart 48.776 9.183|Dijon 47.322 5.041|Clermont-Ferrand 45.777 3.087'''
for l in T.replace('\n','|').split('|'):
    m=re.match(r'(.+) (-?[\d.]+) (-?[\d.]+)( 1)?$',l);P.append(dict(n=m[1],k='c',la=float(m[2]),lo=float(m[3]),**({'r':1} if m[4] else {})))
for n,la,lo,d in[('Alps',46.35,9.9,5000),('Pyrenees',42.68,0.75,2600),('Cantabrian Mountains',43.05,-5.2,2200),('Sierra Nevada',37.08,-3.2,700),('Sistema Central',40.55,-4.6,2000),('Dolomites',46.45,11.9,800),('Jura',46.75,6.3,1300),('Vosges',48.0,7.0,900),('Black Forest',47.95,8.05,900),('Massif Central',45.2,2.9,1700),('Apennines',42.45,13.4,3500),('Carpathians',47.3,24.9,6000),('Tatras',49.2,20.0,700),('Dinaric Alps',43.7,17.6,4000),('Scandinavian Mountains',61.6,8.6,6500),('Highlands',57.0,-4.4,1800),('Rila and Pirin',41.95,23.5,900)]:P.append(dict(n=n,k='m',la=la,lo=lo,d=d))
km=lambda a,b:math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.2*cosr(a[0]))
norm=lambda s:re.sub(r'[^a-z0-9]','',''.join(ch for ch in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(ch)))
Q=[]
if len(sys.argv)>1:
    for r in pickle.load(open(sys.argv[1],'rb')):
        nm=(r['names'] or {}).get('primary');b=r['bbox']
        if not nm or re.search(r'[^\x00-\u024f’–]',nm):
            cm=dict((r['names'] or {}).get('common') or []);nm=cm.get('en') or cm.get('es')
            if not nm:continue
        la,lo=(b['ymin']+b['ymax'])/2,(b['xmin']+b['xmax'])/2;Q.append(dict(n=nm.strip(),k='r',la=round(la,4),lo=round(lo,4),r=round(km((b['ymin'],b['xmin']),(b['ymax'],b['xmax'])),1)))
    Q.sort(key=lambda q:-q['r']);G=[]
    for q in Q:
        if q['r']<1.2 or len(q['n'])>42:continue
        if any(norm(g['n'])==norm(q['n']) and km((g['la'],g['lo']),(q['la'],q['lo']))<25 for g in G):continue
        near=[(km((q['la'],q['lo']),p),k) for (k,s,t),v in SEC.items() if t=='p' for p in v if abs(p[0]-q['la'])<.05]
        if near and min(near)[0]<2.5:q['a']=min(near)[1]
        G.append(q)
    for g in G:
        l=re.sub(r"^(Estaci[oó]n?( de| d'| Invernal( de)?)*( ?[Ee]squ[ií])?( y Montaña)?( de| d')? ?|Domaine Skiable (de |du )?)(?=\S)",'',g['n'],flags=re.I)
        if l!=g['n'] and len(l)>3:g['l']=l
    # villages people search for whose ski area has another name in OpenStreetMap
    for l in """Sierra Nevada (Pradollano) 37.095 -3.398|Kitzbühel 47.446 12.392|Chamonix 45.924 6.87|St. Anton am Arlberg 47.128 10.264|Lech 47.208 10.142|Davos 46.8 9.83|Courchevel 45.415 6.634|Méribel 45.397 6.566|Val d’Isère 45.448 6.98|Morzine 46.179 6.709|Les Deux Alpes 45.007 6.122|La Grave 45.046 6.306|Courmayeur 45.797 6.969|St. Moritz 46.497 9.838|Wengen 46.605 7.922|Mürren 46.559 7.892|Crans-Montana 46.311 7.481|Nendaz 46.18 7.29|Obergurgl 46.87 11.027|Garmisch-Partenkirchen 47.49 11.09|Gstaad 46.475 7.286|Puerto de Navacerrada 40.79 -4.005|Boí Taüll 42.478 0.87""".split('|'):
        n,la,lo=l.rsplit(' ',2);q=dict(n=n,k='r',la=float(la),lo=float(lo),r=9)
        if any(norm(g['n'])==norm(n) for g in G):continue
        near=[k for (k,s,t),v in SEC.items() if t=='p' for p in v if km((q['la'],q['lo']),p)<2.5]
        if near:q['a']=near[0]
        G.append(q)
    P+=G;print(len(Q),len(G),[g['n'] for g in G[:60]],[g['n'] for g in G if 'a' in g])
json.dump(P,open(R/'places.json','w'),ensure_ascii=False,separators=(',',':'));print(len(P))
