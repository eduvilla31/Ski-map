"""New pistes, lifts, off-piste runs and SAC tours around Engelberg, added to the features already in the app."""
import sys,json,pickle,collections,re,struct,math,sqlite3
APP='/home/user/Ski-map/areas/engelberg/geo.json';OLD=json.loads(__import__('subprocess').check_output(['git','-C','/home/user/Ski-map','show','4f3c0f1:areas/engelberg/geo.json']) if len(sys.argv)>1 else open(APP).read())
sys.argv=['x','engelberg']
def sec_(lo,la):
    if la>46.745 and 8.33<=lo<=8.48:return 'Brunni' if la>46.8215 else 'Titlis & Jochpass'
    if la>46.70 and 8.15<lo<8.345:return 'Melchsee-Frutt' if la>46.763 and lo>8.235 else 'Meiringen-Hasliberg'
    if 7.97<lo<8.1 and la>46.69:return 'Axalp'
    if lo<8.12:return 'Grindelwald First & Bussalp' if la>46.632 and lo>8.0 else 'Kleine Scheidegg & Männlichen'
    if lo<8.54:return 'Realp & Furka'
    if la<46.632 and lo<8.66:return 'Andermatt Gemsstock'
    return 'Andermatt, Oberalp & Sedrun'
def skip_(lo,la):return la<46.552 or lo<7.905 or lo>8.785 or la>46.862 or (lo<8.15 and la>46.76) or (8.325<lo<8.485 and la>46.742)
src=open('vec.py').read()
src=src.replace("D={k:pickle.load(open(f'{H}/{k}.pkl','rb')) for k in('land_use','infrastructure','land','division','segment')}","D={k:pickle.load(open(f'{H}/rp/big-{v}.pkl','rb')) for k,v in dict(land_use='src-land_use',infrastructure='src-infrastructure',land='land',division='division',segment='rail').items()};D['land']=[x for x in D['land'] if x['class']=='peak']")
src=src.replace("n=sys.argv[1];c=CFG[n];","n=sys.argv[1];c=dict(box=(7.88,46.50,8.80,46.90),skip=skip_,sec=sec_);").replace("open(f'{H}/out/{n}/dem-wide.json')","open(f'{H}/out/big/dem-wide.json')").replace("np.load(f'{H}/{n}-alti.npz')","np.load(f'{H}/big-alti.npz')")
src=src.replace("f'{n}-'+('u' if un","f'ca-'+('u' if un").replace("id=f'{n}-l-","id=f'ca-l-")
A1=src[:src.index("TR={'zermatt'")];LABS=src[src.index("lab=[];X0"):src.index("pickle.dump(dict(rail)")]
R1=open('route.py').read();R1=R1.replace("""exec(open('vec.py').read().split("slug=lambda")[0])""","pass").replace("'glacier.pkl'","'rp/big-glacier.pkl'")
pickle.dump([x for x in pickle.load(open('rp/big-land.pkl','rb')) if x['class']=='glacier'],open('rp/big-glacier.pkl','wb'))
exec(A1);NEWP=F;print('new',collections.Counter((f['t'],f.get('sec') or f['g']) for f in F),dict(drop))
# mountain railways that skiers use
for nm,cl,bx in(('Wengernalp and Jungfrau railways','narrow_gauge',(7.90,46.54,8.06,46.63)),('Matterhorn Gotthard railway, Andermatt–Oberalp–Sedrun','narrow_gauge',(8.585,46.625,8.785,46.69)),('Matterhorn Gotthard railway, Andermatt–Realp','narrow_gauge',(8.49,46.59,8.60,46.64))):
    P=[]
    for x in D['segment']:
        g=x['bbox']
        if x['class']!=cl or any(set(q['values'] or [])&{'is_disused','is_abandoned'} for q in x['rail_flags'] or []) or not(g['xmin']>=bx[0] and g['ymin']>=bx[1] and g['xmax']<=bx[2] and g['ymax']<=bx[3]):continue
        if 'Furka-Bergstrecke' in str(x['names']) or 'Dampfbahn' in str(x['names']):continue
        P.append([loc(v) for v in geom(x['geometry'])])
    J=[l for l in join(P) if L(l)>250];print('rail',nm,round(sum(map(L,J))),len(J),collections.Counter((x['names'] or {}).get('primary') for x in D['segment'] if x['class']==cl and x['bbox']['xmin']>=bx[0] and x['bbox']['xmax']<=bx[2] and x['bbox']['ymin']>=bx[1] and x['bbox']['ymax']<=bx[3]).most_common(4))
    if J:F.append(dict(id=f'ca-l-{slug(nm)}',t='l',g='train',name=nm,path=[[[round(a),round(b)] for a,b in rdp(l,4)] for l in J]))
LABS=LABS.replace("ok=lambda p:X0+800<p[0]<X0+sz-800 and Z0+800<p[1]<Z0+sz-800","ok=lambda p:X0+800<p[0]<X0+sz-800 and Z0+800<p[1]<Z0+w['h']-800").replace("(('peak',2300,40),('v',1500,22))","(('peak',2300,95),('v',1500,45))").replace("inn=0<p[0]<fr['w'] and 0<p[1]<fr['h']","inn=False")
exec(LABS);print('labels',len(lab))
pickle.dump((NEWP,lab),open('big-stage1.pkl','wb'))
exec(R1);T={}
d=sqlite3.connect('st/ski_routes_2056.gpkg');d.row_factory=sqlite3.Row
wk=open('/home/user/Ski-map/tools/str.py').read();exec(wk[wk.index('def wkb'):wk.index('out={n:')])
import numpy as _n
X,Y=transform('EPSG:4326','EPSG:2056',[7.905,8.785],[46.53,46.862]);OLDSRC={u for f in OLD['f'] if f['t']=='t' for _,u in f['src']}
gr=lambda d:0 if d[0]=='F' else 1 if d.startswith('PD') else 2 if d.startswith('AD') else 3
V=[(loc(geom(x['geometry'])[0]),x['names']['primary'].split(' - ')[0].split(' / ')[0]) for x in D['division'] if x['names']]
OF,TF,seenid,drp=[],[],set(),collections.Counter()
def uniq(f,n0):
    i=f"ca-{f['t']}-{slug(n0)}";k=i;j=2
    while k in seenid:k=f'{i}-{j}';j+=1
    seenid.add(k);f['id']=k;return f
def tsec(p):
    N=46.862-p[1]/111200;lo=8.33+p[0]/76200;la=46.862-p[1]/111100
    if lo>8.625 and la<46.72:return 'Oberalp & Sedrun'
    if 8.33<lo<8.52 and la>46.745:return 'Engelberg valley'
    if la<46.545 and lo>8.45:return 'Airolo & Gotthard'
    if lo>8.40 or lo>8.34 and la>46.655:return 'Andermatt, Realp & Furka' if la<46.655 else 'Göschenen, Susten & Maderan'
    if la>46.715:return 'Haslital, Brienz & Sörenberg'
    if lo>8.17:return 'Grimsel & Susten west'
    return 'Grindelwald & Rosenlaui'
ROWS=[]
for r in d.execute('select * from ski_routes_2056 where url_sac_en is not null and ascent_altitude>0 and target_name is not null'):
    ev=struct.unpack_from('<4d',r['geom'],8)
    if ev[0]>X[0] and ev[1]<X[1] and ev[2]>Y[0] and ev[3]<Y[1]:ROWS.append(r)
for r in ROWS:
    r=dict(r);u=r['url_sac_en']
    if u in OLDSRC or not r['difficulty_en']:drp['already there']+=1;continue
    P,_=wkb(r['geom'],8+{0:0,1:32,2:48,3:48,4:64}[(r['geom'][3]>>1)&7]);P=[fromLV(p) for p in P];q=[list(P.pop(0))]
    go=True
    while P and go:                                                   # chain the pieces end to end
        go=False
        for i,p in enumerate(P):
            for c in(p,p[::-1]):
                if math.dist(q[0][-1],c[0])<8:q[0]+=c[1:];P.pop(i);go=True;break
                if math.dist(q[0][0],c[-1])<8:q[0]=list(c[:-1])+q[0];P.pop(i);go=True;break
            if go:break
    p=q[0]
    if P and sum(map(L,P))>.3*L(p):drp['broken line']+=1;continue
    h=at(A,[p[0],p[-1]]);p=p if h[0]>h[1] else p[::-1]
    name=re.sub(r'\s*\((?![A-Z]{2}\))[^)]*\)','',re.sub(r'\s*\([^)]*/[^)]*\)','',r['target_name']).split(' / ')[0]).replace(' SAC','').replace(' CAS','').strip();name=re.sub(r'\s*\([A-Z]{2}\)','',name)
    m=re.match(r'(?i)(?:von den|von der|vom|von|ab der|ab|dal|dalla|dallo|dall.|da|depuis)\s+(.+)$',r['name'] or '')
    frm=re.split(r' (?:via|über|durch|oder|nach|zur|zum|per|und|auf|in die|mit|bzw|ins|von|vom|attraverso|sopra|entlang)\b|[(,/]',m[1])[0].replace(' SAC','').replace(' CAS','').strip() if m else ''
    frm=re.sub(r'^(?:dem|der|den) ','',frm);frm=re.sub(r'^Skigebiet (.+)$',r'\1 ski area',frm);frm=re.sub(r'^Talstation (?:der |des )?(.+)$',r'\1 valley station',frm);frm=re.sub(r'^Bergstation (?:der |des )?(.+)$',r'\1 top station',frm);frm=re.sub(r'^(?:Station|Bahnhof) (.+)$',r'\1 station',frm);frm=re.sub(r'^Zwischenstation (.+)$',r'\1 middle station',frm)
    if not(3<len(frm)<40):frm='the start near '+min(V,key=lambda v:math.dist(v[0],p[-1]))[1]
    f=feat('t',name,p,df=(2 if gr(r['difficulty_en'])<2 else 3,min(3,1+gr(r['difficulty_en']))),sec=tsec(p[-1]),fix=1,lift=frm,grade=gr(r['difficulty_en']),rating=r['difficulty_en'],climb=int(r['ascent_altitude']),src=[['SAC Route Portal',u]])
    if f['climb']<150:drp['tiny']+=1;continue
    dz=f['top']-f['bot']
    if f['climb']<dz-150:f['climb']=round(sum(max(0,b-a) for a,b in zip(f['prof'][::-1],f['prof'][::-1][1:]))/10)*10;drp['climb fixed']+=1
    b=f['steep'];t=r['ascent_time'];hh=t and max(1,round(t/30));tm=hh and (f'{hh//2}½ h' if hh%2 and hh>1 else '½ h' if hh==1 else f'{hh//2} h')
    f['text']=f"An official ski tour from {frm} to {name}{', '+format(int(r['target_altitude']),',')+' m' if r['target_altitude'] else ''}. SAC grade {r['difficulty_en']}"+(f", about {tm} up." if tm else '.')
    f['how']='Read the full description on the SAC Route Portal before you go. This map shows only the line.';k=[]
    if f.get('gla'):k.append(f"About {f['gla']/1000:.1f} km of the line is on glacier. Crevasses can be hidden: rope up and carry rescue gear.")
    k.append(f"{b[1]}% of the line is on ground of 35° or more." if b[1] else 'No part of the line is on ground of 35° or more, but slopes above it can still slide.')
    if f['diff'][1]>=2:k.append('Cliffs are close for much of the way.')
    k.append('There is no patrol out here.');f['risk']=' '.join(k);f['line']='<b>Official ski touring line from swisstopo and SAC.</b> It shows the usual way, not today’s safe way. Snow, crevasses and avalanche danger decide.'
    f['hut']=1 if re.search(r'(?i)h[üu]tte|biwak|bivacco|capanna|camona|\bhut',frm) else 0
    if not f['hut']:del f['hut']
    f['_n']=name;TF.append(f)
cn=collections.Counter(f['_n'] for f in TF)|collections.Counter(f['name'] for f in OLD['f'] if f['t']=='t')
have={f['name'] for f in OLD['f'] if f['t']=='t'}
for f in TF:
    n0=f.pop('_n')
    if cn[n0]>1 or n0 in have:f['name']=f"{n0} from {f['lift'].replace('the start near ','')}"
    uniq(f,f['name'])
nm=collections.Counter(f['name'] for f in TF)
for f in sorted(TF,key=lambda f:f['id']):
    if nm[f['name']]>1:f['name']+=f", {f['rating']}, {f['climb']:,} m up"
print('tours',len(TF),dict(drp),collections.Counter(f['sec'] for f in TF),'same names',[k for k,v in collections.Counter(f['name'] for f in TF).items() if v>1])
pickle.dump(TF,open('big-tours.pkl','wb'))
for f in TF[::9]:print(f['name'],'|',f['lift'],'|',f['sec'],f['climb'],f['top'],f['bot'],f['len'],f.get('gla'),f['steep'],f['text'][-40:])

# off-piste: only lines that OpenStreetMap has as ungroomed freeride runs, under the names used there
G_=collections.defaultdict(list)
for x in D['land_use']:
    t=dict(x['source_tags'] or [])
    if t.get('piste:type')=='downhill' and (t.get('piste:difficulty')=='freeride' or t.get('piste:grooming')=='backcountry'):
        p=geom(x['geometry'])
        if not p or not(46.55<p[0][1]<46.742 and 7.9<p[0][0]<8.785):continue
        q=[loc(v) for v in p];h=at(A,[q[0],q[-1]]);G_[t.get('piste:name') or (x['names'] or {}).get('primary') or t.get('ref') or '?'].append(q if h[0]>=h[1] else q[::-1])
OS=['OpenStreetMap','https://www.openstreetmap.org/'];MYG=['My Switzerland, Gemsstock','https://www.myswitzerland.com/en/experiences/gemsstock/'];ANF=['Andermatt, off-piste skiing','https://andermatt-swissalps.ch/en/things-to-do/sports-activities/off-piste-skiing'];BW=lambda n:['Bergwelten',f'https://www.bergwelten.com/t/s/{n}'];JF=['Jungfrau, slope data','https://www.jungfrau.ch/en-gb/live/slope-data'];SR=lambda k,n:[f'Skiresort.info, {n}',f'https://www.skiresort.info/ski-resort/{k}/test-result/experts-freeriders/']
GEMS='Andermatt Gemsstock';OB='Andermatt, Oberalp & Sedrun';GF='Grindelwald First & Bussalp';KS='Kleine Scheidegg & Männlichen'
OPN='High alpine ground with no patrol. It can slide, and there are drops and possibly hidden crevasses near the way. Cloud makes it very hard to find. Go with a guide or someone who knows it.'
NRM='Ungroomed. Ask at the lift whether it is open and marked today. When it is closed, treat it as open mountain with no avalanche protection.'
W1='<b>The line comes from OpenStreetMap,</b> where volunteers mapped it as an ungroomed freeride run. It is simplified, and nobody official checks it. Do not follow it by GPS alone.'
def off(key,name,sec,lift,df,text,risk,src,how=''):
    p=max(join(G_[key],6),key=L);h=at(A,[p[0],p[-1]]);v=lambda z:f'{int(round(float(z)/10)*10):,}'
    f=feat('o',name,p,df=df,sec=sec,fix=1,lift=lift,text=text,how=f'The line starts at about {v(h[0])} m and ends at about {v(h[1])} m.'+(' '+how if how else ''),risk=risk,src=src,line=W1);OF.append(uniq(f,name))
off('Guspis-Route','Guspis',GEMS,'Gemsstock cable car',(3,2),'One of the famous long descents from the Gemsstock, through the Guspis valley to Hospental.',OPN,[BW(35177),MYG,OS],'It leaves the ski area for good. Go on to Hospental and take the train or bus back.')
off('Unteralptal-Route','Unteralptal',GEMS,'Gemsstock cable car',(3,2),'A long, remote descent from the Gemsstock into the Unteralp valley.',OPN,[BW(35186),ANF,OS],'From the valley floor it is still a long, flat way out to Andermatt.')
off('Felsental-Route','Felsental',GEMS,'Gemsstock cable car',(2,2),'One of the best-known off-piste runs in central Switzerland, from the Gemsstock through the Felsental towards Andermatt.',OPN,[BW(35076),MYG,OS],'Bergwelten advises it as a first run of the day, because it is easy to reach and soon tracked out.')
off('Gurschenstock Abfahrtsroute','Gurschenstock run',GEMS,'Gemsstock cable car',(1,1),'An ungroomed run below the Gurschenstock, on the Gemsstock.',NRM,[OS,ANF])
off('Lutersee Abfahrtsroute','Lutersee run',GEMS,'Gurschen, Gemsstock',(0,0),'A short ungroomed run beside the Lutersee, in the lower part of the Gemsstock ski area.',NRM,[OS,ANF])
off('Zielegg','Zielegg',OB,'Gütsch, above Nätschen',(0,0),'An ungroomed run on the Gütsch and Nätschen side of Andermatt.',NRM,[OS,SR('andermatt-oberalp-sedrun','Andermatt–Sedrun')])
off('Grind','Grind',OB,'Nätschen',(0,0),'The ungroomed valley run from Nätschen towards Andermatt. Skiresort.info calls it a challenging end to the day.',NRM,[SR('andermatt-oberalp-sedrun','Andermatt–Sedrun'),OS])
off('Schijenstock Abfahrt','Schijenstock run',OB,'Schneehüenerstock',(0,0),'A short ungroomed mogul run, number 25 in OpenStreetMap, between Andermatt and the Oberalp Pass.',NRM,[OS,SR('andermatt-oberalp-sedrun','Andermatt–Sedrun')])
off('Harte Plangge','Harte Plangge',OB,'Schneehüenerstock',(1,1),'An ungroomed run between Andermatt and the Oberalp Pass.',NRM,[OS,SR('andermatt-oberalp-sedrun','Andermatt–Sedrun')])
off('Gemsberg West','14 Gemsberg West',GF,'Schreckfeld, First',(0,0),'Run 14 on First, ungroomed. The Jungfrau lifts list it with their ungroomed runs, and Skiresort.info calls it the hardest run there.',NRM,[JF,SR('first-grindelwald','First'),OS])
off('Gummi Nord','Gummi Nord',KS,'Gummi chair, Männlichen',(0,0),'A short ungroomed run on the north side of the Gummi, on Männlichen. The Jungfrau lifts list it with their ungroomed runs.',NRM,[JF,OS])
off('4b','4b, Männlichen',KS,'Männlichen',(0,0),'An ungroomed variant on Männlichen, number 4b in OpenStreetMap.',NRM,[OS,JF])
off('Stalden','Stalden',"Axalp",'Axalp chairlifts',(0,0),'An ungroomed run in the small Axalp ski area above Lake Brienz.',NRM,[OS,['Axalp','https://www.axalp.ch/']])
NP=[f for f in NEWP if not(f['t']=='p' and f['g']=='y')]
hx=lambda f:[(p[k]) for p in f['path'] for k in(0,-1)]
for f in OF:
    q=f['path'][0][0];e=sorted((round(math.dist(q,v)),g['name']) for g in NP if g['t']=='l' and g['g']!='train' for v in hx(g))[:3];print(f['name'],'gr',f['grade'],f['diff'],f['len'],f['top'],f['bot'],f['steep'],'gla',f.get('gla'),e)
ids=[f['id'] for f in OLD['f']+NP+OF+TF];assert len(ids)==len(set(ids)),[k for k,v in collections.Counter(ids).items() if v>1]
json.dump(dict(f=OLD['f']+NP+OF+TF,lab=lab),open('out/big/geo.json','w'),ensure_ascii=False,separators=(',',':'));print(len(ids),os.path.getsize('out/big/geo.json'))
