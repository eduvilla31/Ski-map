import os;exec(open('route.py').read())
G0=json.load(open(f'out/{n}/geo0.json' if n=='verbier' else f'/home/user/Ski-map/areas/{n}/geo.json'));PP=[f for f in G0['f'] if f['t']=='p' and f['g']!='y' and not f.get('u')];LL=[f for f in G0['f'] if f['t']=='l']
def st(sub,top=True):
    f=[f for f in LL if sub in f['name']];assert f,sub;e=[tuple(q) for x in f for p in x['path'] for q in(p[0],p[-1])];return (max if top else min)(e,key=lambda q:at(A,[q])[0])
def near(q):
    b=min(((min(math.dist(q,v) for p in f['path'] for v in res(p,60)),f) for f in PP),key=lambda v:v[0]);return b if b[0]<120 else None
def ends(p):
    h=at(A,[p[0],p[-1]]);a,b=near(p[0]),near(p[-1]);r=lambda v:f'{int(round(float(v)/10)*10):,}'
    return f"Starts at about {r(h[0])} m"+(f", beside piste {a[1]['name']}" if a else '')+f", and ends at about {r(h[1])} m"+(f", beside piste {b[1]['name']}" if b else '')+'.'
OF=[];GW='Glacier: hidden crevasses anywhere. Rope, harness and crevasse rescue gear, and people who know how to use them. '
ZP=['Real Zermatt on yellow runs','https://realzermatt.com/skiing-zermatts-yellow-runs'];MY=['My Switzerland','https://www.myswitzerland.com/en-us/experiences/36-kilometres-of-secured-freeride-trails/'];OSMS=['OpenStreetMap','https://www.openstreetmap.org/']
YL='<b>Marked yellow freeride run.</b> The line is from OpenStreetMap and is simplified. Follow the markers on the ground, not this line. Yellow runs are secured against avalanches only while they are open. They are not groomed, and nobody checks them at the end of the day.'
def itin(k,name,sec,lift,text,src):
    p=osm(k);OF.append(feat('o',name,p,df=(0,0),sec=sec,fix=1,lift=lift,text=text,how=ends(p)+' Check that it is open on the lift boards first, then follow the yellow markers.',risk='When it is closed, treat it as open mountain with no avalanche protection. Snow is never prepared, so expect moguls, ice or rocks.',src=src,line=YL))
if n=='zermatt':
    S='Rothorn & Sunnegga';T_='Stockhorn & Gornergrat';M_='Schwarzsee & Glacier'
    itin('16','16 Chamois',S,'Rothorn','A marked freeride run off the Rothorn, between the pistes.',[ZP,MY,OSMS]);itin('17','17 Marmotte',S,'Rothorn','A marked freeride run below the Rothorn. It needs a lot of snow because the ground is rocky, so it opens rarely.',[ZP,MY,OSMS]);itin('18','18 Arbzug',S,'Kumme side of the Rothorn','A short marked freeride run near Tufternkumme.',[ZP,OSMS])
    itin('32','32 Grieschumme',T_,'Gant–Hohtälli cable car','The lower marked run below Hohtälli, on north-facing ground.',[ZP,OSMS]);itin('33','33 Triftji',T_,'Gant–Hohtälli cable car','Zermatt’s long mogul run, steep and tiring from top to bottom.',[['Powder Byrne','https://www.powderbyrne.com/stories/a-guide-to-advanced-skiing-in-zermatt/'],ZP]);itin('34','34 Stockhorn',T_,'Gant–Hohtälli cable car','The marked run on the Stockhorn side, the best-known freeride ground in Zermatt.',[['Valais tourism','https://www.valais.ch/en/explore/activities/ski-snowboard/secured-freeride-runs/stockhorn-freeride-area'],ZP])
    for k,nm,tx in(('58','58 Hermetje','A marked run on the slopes between Schwarzsee and Furi.'),('59','59 Tiefbach','A marked run from the Schwarzsee side towards the trees, with changeable snow.'),('60','60 Momatt','A marked run from the Schwarzsee side towards the trees, with changeable snow.'),('67','67 Garten Buckelpiste','A short marked mogul run in the Garten area.'),('68','68 Tumigu','A short marked freeride run in the Garten area.')):itin(k,nm,M_,'Matterhorn Express, Schwarzsee side',tx,[ZP,OSMS] if k in('59','60') else [OSMS])
    itin('49','49 Bielti',M_,'Furi','A short marked run in the forest near Furi.',[OSMS]);itin('43','43 Moos',M_,'Furi','A low marked run from the Furi area towards Zermatt.',[OSMS])
    exit_=tour(560);h=at(A,[exit_[0],exit_[-1]]);exit_=exit_ if h[0]>h[1] else exit_[::-1]
    ZT=['Zermatt Tourism','https://zermatt.swiss/en/p/schwarztor-01tVj000005EvgLIAS'];OA=['Outdooractive','https://www.outdooractive.com/en/route/ski-touring/walliser-alpen/breithorn-4164m-with-schwarztor-descent/13446636/'];SE=['SAC, glacier exit','https://www.sac-cas.ch/en/huts-and-tours/sac-route-portal/monte-rosa-huette-sac-2147000182/ski-touring/abfahrt-ueber-den-gornergletscher-nach-zermatt-3280/']
    def viaexit(i,top):
        p=tour(i)
        if math.dist(p[0],top)>math.dist(p[-1],top):p=p[::-1]
        d=[(min(math.dist(a,b) for b in exit_),k) for k,a in enumerate(p)];k=next(k for v,k in d if v<25 and k>5);m=min(range(len(exit_)),key=lambda q:math.dist(exit_[q],p[k]));return p[:k+1]+exit_[m:]
    top=st('Matterhorn glacier paradise');sch=viaexit(2430,top)
    OF.append(feat('o','Schwarztor',sch,df=(3,3),sec=M_,fix=1,lift='Matterhorn Glacier Paradise',text='The great glacier descent of Zermatt: across the Breithorn plateau, through the Schwarztor gap beside Pollux, and down the Schwärze and Gorner glaciers to Furi.',how='Cross the Breithorn plateau below the Breithorn and Roccia Nera to the Schwarztor. Descend the Schwärzegletscher to the Gornergletscher, then leave through the Gorner gorge to Furi. Go with a mountain guide.',risk=GW+'The way leads through a maze of crevasses and ice towers that changes every year. The gorge at the end can be impassable, usually from the middle or end of April. There is no lift and no easy way out once you are down.',src=[ZT,OA,SE],pub='SAC grade AD+ for the way over the Schwarztor. Zermatt Tourism: moderate, with difficult route finding.',line='<b>Official ski route line from swisstopo and SAC.</b> Crevasses open and close, so nobody can promise that this line is safe today. Do not follow it by GPS alone. Go with a guide.'))
    th=viaexit(2968,st('Testa Grigia') if any('Testa Grigia' in f['name'] for f in LL) else loc((7.709,45.944)))
    OF.append(feat('o','Lower Theodul glacier',th,df=(3,3),sec=M_,fix=1,lift='Theodulpass side of the glacier pistes',text='A quieter glacier descent from the Theodulpass area down the lower Theodul glacier, joining the Gorner glacier exit to Furi.',how='Leave the pistes near the Theodulpass and follow the lower Theodul glacier down to the Gorner glacier, then the gorge to Furi. Go with a mountain guide.',risk=GW+'The gorge at the end can be impassable, usually from the middle or end of April.',src=[['SAC, lower Theodul glacier',T[2968]['url_sac_en']],SE],pub='SAC grade PD+ for the way over the lower Theodul glacier.',line='<b>Official ski route line from swisstopo and SAC.</b> Crevasses change. Do not follow it by GPS alone. Go with a guide.'))
    TS=[(104,'Breithorn','Matterhorn Glacier Paradise'),(928,'Pollux','Matterhorn Glacier Paradise'),(933,'Castor','Matterhorn Glacier Paradise'),(393,'Monte Rosa hut','Rotenboden station'),(2950,'Pfulwe','Blauherd'),(385,'Schönbiel hut','Schwarzsee'),(2949,'Äbihorn','Schwarzsee'),(509,'Rothorn hut','Zermatt village'),(3007,'Mettelhorn','Zermatt village'),(3060,'Mont Durand (Arbenhorn)','Schönbiel hut'),(1462,'Signalkuppe','Monte Rosa hut'),(747,'Dufourspitze','Monte Rosa hut'),(2969,'Liskamm east summit','Monte Rosa hut'),(1419,'Alphubel','Täsch hut')]
    sec=lambda f:'From the lifts' if f in(104,928,933,393,2950,385,2949) else 'From the village' if f in(509,3007) else 'From huts'
elif n=='verbier':
    VF=['Verbier 4Vallées, freeriding','https://verbier4vallees.ch/en/experiences-in-verbier/freeriding'];MGL=['Verbier 4Vallées, Mont-Gelé','https://verbier4vallees.ch/en/experiences-in-verbier/freeriding/mont-gele'];CHT=['Verbier 4Vallées, Chassoure–Tortin','https://verbier4vallees.ch/en/experiences-in-verbier/freeriding/chassoure-tortin'];NG=['New Generation, Verbier off-piste guide','https://www.skinewgen.com/ski-blog/ski-resorts/verbier-off-piste-and-ski-touring-an-insiders-guide/']
    WAY={x['sources'][0]['record_id'].split('@')[0]:x for x in D['land_use'] if x['sources']}
    def way(ids):
        """chain OpenStreetMap ways, given in order, whatever way round each was drawn"""
        q=[]
        for i in ids.split():
            v=[loc(a) for a in geom(WAY['w'+i]['geometry'])]
            if not q:q=v;first=1;continue
            if first:
                if min(math.dist(q[0],e) for e in(v[0],v[-1]))<min(math.dist(q[-1],e) for e in(v[0],v[-1])):q=q[::-1]
                first=0
            if math.dist(q[-1],v[-1])<math.dist(q[-1],v[0]):v=v[::-1]
            g=math.dist(q[-1],v[0])
            if g>30:print('GAP',i,round(g))
            q+=v[1:] if g<3 else v
        h=at(A,[q[0],q[-1]]);return q if h[0]>=h[1] else q[::-1]
    MK='<b>Marked yellow itinerary.</b> The line is from OpenStreetMap and is simplified. Follow the markers on the ground, not this line. Itineraries are not groomed, and they are open mountain when they are closed.'
    UN='<b>The line comes from OpenStreetMap,</b> where volunteers mapped it as an ungroomed freeride run. It is simplified, and nobody official checks it. Do not follow it by GPS alone.'
    RK='When it is closed, treat it as open mountain with no avalanche protection. Snow, ice and rocks change it from day to day. Carry avalanche gear.';UK='Ungroomed. Ask at the lift whether it is open and marked today. When it is closed, treat it as open mountain with no avalanche protection. Carry avalanche gear.'
    def run(ids,name,sec,lift,text,src,mk=1,df=(0,0)):
        p=way(ids);OF.append(feat('o',name,p,df=df,sec=sec,fix=1,lift=lift,text=text,how=ends(p)+(' Check that it is open on the lift boards first, then follow the yellow markers.' if mk else ''),risk=RK if mk else UK,src=src,line=MK if mk else UN))
    VM='Verbier & Mont-Fort';SL_='Savoleyres & La Tzoumaz';NS='Nendaz & Siviez';VT='Veysonnaz & Thyon';BR='Bruson'
    run('911298245 1396458984 1391597414 683587714 180399396 158850886 158850887 215634360','Chassoure–Tortin',VM,'Chassoure, above Lac des Vaux','The famous mogul face above Tortin, steep from the first turn. It faces north and is often in the shade. The resort gives 33° as its steepest part and says it is for good skiers only.',[CHT,NG,OSMS])
    run('257012966 31154045 257012968','Gentianes–Tortin',VM,'Col des Gentianes','The long itinerary from the Col des Gentianes down to Tortin, under the cable car.',[VF,NG,OSMS])
    run('28235365 911298246 257012968','Mont-Gelé–Tortin',VM,'Mont-Gelé cable car','Also called La Grande Journée. It leaves the top of Mont-Gelé, which has no groomed piste at all, down the east side to Tortin. The resort gives 34° as the steepest part and says it is for good skiers only.',[MGL,VF,OSMS])
    run('257012967','Mont-Gelé–La Chaux',VM,'Mont-Gelé cable car','The south side of Mont-Gelé, down to La Chaux and the Mont-Fort hut side. The resort gives 34° as the steepest part and says it is for good skiers only.',[MGL,VF,OSMS])
    run('28769745 28769744 683589292 911298247 683589293 1361882108 1361882109 32887633 32887631 1443419404 1443419403 365353889 50413394 185444936 910556938 914821233 914821232 472460323','Vallon d’Arbi',SL_,'Attelas, on the way to Lac des Vaux','The quiet valley itinerary to La Tzoumaz, far from the lifts. It starts with a long traverse shared with Col des Mines.',[VF,NG,OSMS],1,(2,1))
    run('28769745 28769744 683589292 53588953','Col des Mines',VM,'Attelas, on the way to Lac des Vaux','The sunny itinerary back towards Verbier. It shares the traverse with Vallon d’Arbi, then turns down the south-west side.',[VF,NG,OSMS],1,(1,0))
    run('135754697','Creblet',VM,'Attelas','A short ungroomed run below the Attelas side of the ski area.',[OSMS],0)
    run('93354319','Les Ottanes',BR,'La Pasay, Bruson','An ungroomed run on the quiet Bruson side, facing Verbier.',[OSMS],0)
    run('255543781','Bruson itinerary',BR,'La Pasay, Bruson','An ungroomed run through the forest side of Bruson.',[OSMS],0)
    run('255550466','Le Châble itinerary',BR,'Mayens de Bruson gondola','An ungroomed run from the Bruson side down to the valley at Le Châble. It is low, so it often has too little snow.',[OSMS],0,(1,1));OF[-1]['how']+=' It starts in the woods above Bruson village, away from the lifts and pistes. I found no mapped way to it, so ask at the lift.'
    run('1375779129 1578280900','Jean Blanc',VT,'Greppon Blanc drag lifts','An ungroomed itinerary between the Greppon Blanc lifts and the Veysonnaz side.',[OSMS],0)
    run('1392884242 1392884241 1392884239 1575067144 1392884238 1489155843 1392884224 1489155844 1396775979 1489155845 1396775984','L’Eteygeon',VT,'Greppon Blanc drag lifts','A long ungroomed run from the Greppon Blanc side down into the Val d’Hérémence. It ends far from the lifts, so plan the way back first.',[OSMS],0,(2,1));OF[-1]['how']+=' It ends in the Val d’Hérémence, far from any lift. Arrange a pick-up, and check that the road is open.'
    TS=[(94,'Six Blanc','the Bruson ski area'),(937,'Les Louèrettes','Siviez'),(2166,'Le Métailler','Siviez'),(2544,'Bec de la Montau','Mayens des Plans'),(2574,'Les Louèrettes from Mayens des Plans','Mayens des Plans'),(2865,'Tête de la Payanne','Bruson'),(2903,'Rosablanche','Col des Gentianes'),(2908,'Le Métailler from Pralong','Pralong'),(2904,'Rosablanche, descent to Fionnay','Col des Gentianes'),(2907,'Le Métailler, descent to Pralong','Siviez')]
    DOWN={2904:(1060,'Rosablanche'),2907:(1480,'Le Métailler')}
    sec=lambda f:'Bruson & Val de Bagnes' if f in(94,2865,2904) else 'Siviez, Nendaz & Mont-Fort' if f in(937,2166,2903) else 'Hérémence & Val des Dix'
else:
    B5=['Engelberg Tourism, Big 5','https://www.engelberg.ch/en/winter/ski-tours-freeride/'];MG=['Engelberg Mountain Guide','https://www.engelbergmountainguide.ch/en/winter-2/off-piste/the-big-5/'];BW=lambda i:['Bergwelten',f'https://www.bergwelten.com/t/s/{i}'];ND=['Nidwalden Tourism','https://www.nidwalden.com/de/tour/steinberg'];US=['Ultimate Ski','https://www.ultimate-ski.com/ski-resorts/switzerland/engelberg/ski-area/']
    px=lambda x,y:loc((8.345+x/1700*.13,46.825-y/1336*.07))
    av=Image.new('L',(NX,NY));dd=ImageDraw.Draw(av)
    for f in PP:
        for p in f['path']:
            X,Y=raw(p);dd.line(list(zip(X.tolist(),Y.tolist())),fill=1,width=9)
    av=np.asarray(av).astype(float)
    hand='No free mapped line of this run exists that I could open. I drew it from the published description and steered it around steep ground using official 10 m terrain. Expect it to be tens of metres off, and look for the real entrance on the ground.'
    corr='<b>Corridor only.</b> I drew this from a published description, and no source I could open gives the exact way. Do not follow this line. Go with a guide who knows it.'
    itin('Ristis-Fellenrüti (Talabfahrt)','Ristis valley run','Brunni','Engelberg–Ristis cable car','The ungroomed run from Ristis down towards the valley, on the sunny Brunni side.',[OSMS]);OF[-1]['line']='The line is from OpenStreetMap, where it is mapped as an ungroomed freeride run, and is simplified. Ask at the Brunni lifts whether it is open.';OF[-1]['how']=ends(osm('Ristis-Fellenrüti (Talabfahrt)'))+' Ask at the lift whether it is open and marked.';OF[-1]['risk']='Sunny and low, so snow can be thin, icy in the morning and heavy later.'
    TT='Titlis & Jochpass';J=st('Jochstock-Xpress');K=st('Titlis-Rotair')
    OF.append(feat('o','Laub',least([st('Rindertitlis-Laubersgrat'),px(905,672),px(800,452),px(748,395)],av),df=(1,1),sec=TT,fix=1,lift='Rindertitlis–Laubersgrat chair',text='Engelberg’s signature face: one wide, even, north-facing slope of about 35° for around 1,000 vertical metres.',how='At the top of the chair keep right and follow the ridge towards the Laubersgrat, past a rock outcrop, until you stand above the open face. The easiest line starts on the far right, seen from above. It ends at Gerschnialp.',risk='Laub is an old word for avalanche. The whole face is steep enough to slide, with nowhere to hide. All entrances are steep, and the first part is very rocky when snow is thin.',src=[B5,BW(35375),US],pub='Bergwelten and Engelberg Tourism: about 3 km. Ultimate Ski: a constant 35°.',line=hand+' My line looks for the gentlest ground, so its steepness figures are lower than the face people usually ski.'))
    OF.append(feat('o','Steinberg',least([K,px(975,930),px(850,790),px(705,645)],av),df=(2,3),sec=TT,fix=0,lift='Titlis Rotair',text='A high glacier run from Klein Titlis to Trübsee, over playful ground among crevasses and ice towers.',how='From Klein Titlis the run crosses the glacier and drops towards Trübsee. At the bottom, keep right along Trübsee to the lifts and stay out of the wildlife protection zones.',risk=GW+'Large crevasses and ice falls on the Titlis glacier. Do not go without a guide or someone who knows this year’s way.',src=[B5,MG,ND],pub='Nidwalden Tourism: medium, 4.5 km. Engelberg Mountain Guide: advanced, glacier.',line=corr))
    OF.append(feat('o','Big Sulz',least([J,px(705,905),px(720,780),px(690,650)],av),df=(2,2),sec=TT,fix=0,lift='Jochstock-Xpress chair',text='The widest of the three Sulz variants, a big north-facing bowl between Jochstock and Trübsee.',how='From the top of the Jochstock chair traverse to the right into the open terrain. Lower down it meets the Steinberg descents and runs out to Trübsee.',risk='Large, shady and often wind-loaded. Steep gullies lie next to the easier ground, and other people may be above you.',src=[B5,BW(40726),['Snow Magazine','https://www.snowmagazine.com/features/focus-on/our-guide-to-skiing-engelberg-titlis-switzerland']],pub='Engelberg Tourism and Bergfex: medium, about 2.5 km.',line=corr))
    OF.append(feat('o','Small Sulz',least([st('Jochpass'),px(640,800),px(575,660)],av),df=(1,1),sec=TT,fix=0,lift='Trübsee–Jochpass chair',text='The easiest of the three Sulz variants, starting lower down at Jochpass and needing only one lift.',how='From Jochpass ski the north-facing ground beside the piste and come out at the Trübsee-Hopper or Jochpass chairs.',risk='Still avalanche terrain, although the piste is close. Shady slopes keep weak layers for a long time.',src=[B5,BW(40726)],pub='Described as the easiest Sulz variant.',line=corr))
    OF.append(feat('o','Steintäli',least([J,px(560,985),px(355,955)],av),df=(2,2),sec=TT,fix=0,lift='Jochstock-Xpress chair',text='The quieter valley on the far side of Jochstock, running west towards the Engstlensee.',how='From the top of the Jochstock chair ski west through the Steintäli to the Engstlensee, then take the Engstlensee–Jochpass chair back. Check that chair is running before you drop in.',risk='If the chair back is closed you face a climb out. Steep slopes stand above the valley floor.',src=[B5,['Snow Magazine','https://www.snowmagazine.com/features/focus-on/our-guide-to-skiing-engelberg-titlis-switzerland']],pub='Bergfex: medium, 2.2 km.',line=corr))
    e1=st('Fürenalp',False)
    OF.append(dict(id='engelberg-o-galtiberg',t='o',nl=1,name='Galtiberg',path=[],ends=[[round(K[0]),round(K[1]),'Galtiberg start'],[round(e1[0]),round(e1[1]),'Galtiberg finish']],len=8000,top=3020,bot=1080,asp='NE',grade=3,sec=TT,fix=0,lift='Titlis Rotair',
        text='The longest of the Big 5: about 1,940 vertical metres from Klein Titlis to the valley floor, over glacier and through a wall of cliffs.',
        how='The published order is Klein Titlis, Galtiberg glacier, Galtiberg, Bödmen, Herrenrüti, then flat out of the valley to the Fürenalp cable car valley station, where a bus goes back. Go with a mountain guide.',
        risk=GW+'Below the glacier the way runs between cliffs up to 500 m high, and a wrong turn ends above them. It is long and remote, with no lift and no easy way out.',
        src=[B5,['Lucerne Tourism','https://www.luzern.com/en/tour/galtiberg'],['Bergwelten','https://www.bergwelten.com/t/s/40725']],pub='Lucerne Tourism and Bergwelten: about 8 km. Published as difficult.',
        line='I found no mapped line that is free to use. The pins show only the lift station where it starts and the bus stop area where it ends. Do not ski straight between them.'))
    TS=[(2115,'Wendensattel','the Engstlensee'),(2114,'Reissend Nollen','Jochstock chair'),(51,'Schafberg','Engstlenalp'),(2112,'Graustock, south-east shoulder','Engstlenalp'),(2111,'Fikenloch','Tannalp'),(1781,'Grassen','Fürenalp cable car valley station'),(2146,'Wissberg','Fürenalp'),(2145,'Zieblen','Engelberg village'),(2142,'Walegg','Brunni ski area'),(587,'Rugghubel hut','Bannalp'),(53,'Chaiserstuel','Bannalp'),(2080,'Ruchstock, north side','Bannalp'),(2932,'Alpelenhörnli','Engelberg ski area'),(2086,'Widderfeld Stock','Rugisbalm cable car'),(2105,'Salistock','Eggen')]
    sec=lambda f:'Titlis & Jochpass' if f in(2115,2114,51,2112,2111,2151,2932) else 'Fürenalp & Grassen' if f in(1781,2146) else 'Brunni & Bannalp' if f in(2145,2142,587,53,2080) else 'Engelberg valley'
gr=lambda d:0 if d=='F' else 1 if d.startswith('PD') else 2 if d.startswith('AD') else 3
TF=[]
for i,name,frm in TS:
    r=T[i];p=tour(i);h=at(A,[p[0],p[-1]]);p=p if h[0]>h[1] else p[::-1]
    f=feat('t',name,p,df=(2 if gr(r['difficulty_en'])<2 else 3,min(3,1+gr(r['difficulty_en']))),sec=sec(i),fix=1,lift=frm,grade=gr(r['difficulty_en']),rating=r['difficulty_en'],climb=int(r['ascent_altitude'] or 0),src=[['SAC Route Portal',r['url_sac_en']]])
    fit=i!=2115
    if n=='verbier':f['text_']=f"An official ski tour from {frm} to {name.split(' from ')[0]}"
    if not fit:f['climb']=840
    b=f['steep'];f['text']=f"An official ski tour from {frm} to {name}{', '+format(int(r['target_altitude']),',')+' m' if r['target_altitude'] else ''}. SAC grade {r['difficulty_en']}"+(f", about {r['ascent_time_label'].lstrip('0').replace(':00 h',' h').replace(':30 h','½ h')} up." if r['ascent_time_label'] and fit else '.')
    if n=='verbier':
        f['text']=f['text'].replace(f"An official ski tour from {frm} to {name}",f.pop('text_'))
        if i in DOWN:f['climb']=DOWN[i][0];f['text']=f"An official ski descent from {DOWN[i][1]}. SAC grade {r['difficulty_en']}. You first climb the mountain from {frm}, about {DOWN[i][0]:,} m up."
    f['how']='Read the full description on the SAC Route Portal before you go. This map shows only the line.'
    k=[]
    if f.get('gla'):k.append(f"About {f['gla']/1000:.1f} km of the line is on glacier. Crevasses can be hidden: rope up and carry rescue gear.")
    k.append(f"{b[1]}% of the line is on ground of 35° or more." if b[1] else ('No part of the line is on ground of 35° or more, but slopes above it can still slide.'))
    if f['diff'][1]>=2:k.append('Cliffs are close for much of the way.')
    k.append('There is no patrol out here.');f['risk']=' '.join(k);f['line']='<b>Official ski touring line from swisstopo and SAC.</b> It shows the usual way, not today’s safe way. Snow, crevasses and avalanche danger decide.';TF.append(f)
keep=[f for f in G0['f'] if f['t'] in'pl' and f.get('g')!='y'];ids=[f['id'] for f in OF+TF];assert len(ids)==len(set(ids))
json.dump(dict(f=keep+OF+TF,lab=G0['lab']),open(f'out/{n}/geo.json','w'),ensure_ascii=False,separators=(',',':'))
for f in [f for f in OF+TF if not f.get('nl')]:print(f['t'],f['name'],'gr',f['grade'],f['diff'],f.get('rating',''),'len',f['len'],f['top'],f['bot'],'st',f['steep'],'gla',f.get('gla'),'hz',len(f['hz']),'climb',f.get('climb'),'minclimb', round(sum(max(0,b-a) for a,b in zip(f['prof'][::-1],f['prof'][::-1][1:]))) if f['t']=='t' else round(sum(max(0,b-a) for a,b in zip(f['prof'],f['prof'][1:]))))

