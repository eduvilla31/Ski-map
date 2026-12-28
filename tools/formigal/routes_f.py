import sys;sys.argv=['x','formigal'];src=open('routes.py').read().split("OF=[];GW=")[0].replace("open('route.py')","open('routee.py')").replace("/home/user/Ski-map/areas/{n}/geo.json","out/{n}/geo.json");exec(src)
import gr
AR=['Aramón Formigal','https://www.aramon.com/en/formigal'];OS=['OpenStreetMap','https://www.openstreetmap.org/'];NV=['Nevasport','https://www.nevasport.com/mevoyaformigal/art/6973/Fuera-pista-en-Formigal-con-R-Montoro/'];SK=['Skiresort.info','https://skiresort.info/ski-resort/formigal/test-result/experts-freeriders']
OF=[];I='Izas, Furco & Sextas'
OL='The line is from OpenStreetMap, where it is mapped as an ungroomed freeride run, and is simplified. Expect it to be tens of metres off.'
HW=' Check on the resort map and at the lifts that the freeride area is open.'
RK='The resort says its freeride areas are natural ground outside its control. Nobody grooms, secures or checks them.'
def longest(k):return max(join(OSM[k]),key=L)
def op(k,df,text,risk,src):p=longest(k);OF.append(feat('o',k,p,df=df,sec=I,fix=1,lift='Collado chair',text=text,how=ends(p)+HW,risk=RK+risk,src=src,line=OL))
op('Garmo la Mina',(2,2),'The long freeride descent from the Collado side towards the valley, on the gentler of two neighbouring lines.',' It ends far below the start and away from the lifts, so ask how to get back before you drop in.',[OS,AR])
op('Arrigal',(2,2),'The steeper neighbour of Garmo la Mina, from the same start to the same finish.',' It ends far below the start and away from the lifts, so ask how to get back before you drop in.',[NV,OS])
op('Chinepros',(1,1),'A short, steep freeride run on the Collado side, back towards the pistes.',' It is short, but steep enough to slide.',[OS,SK])
op('Saleras',(1,1),'The shortest freeride run here, with a steep face for its length.',' It is short, but most of it is steep enough to slide.',[OS,SK])
CP='Anayet car park';AN='Anéou car park, on the French side of the Portalet pass';RD='the D934 road on the French side of the Portalet pass'
A0=(-.414,42.7795);P0=(-.4214,42.8145)
SAR=['Sarrio78','http://sarrio1978.blogspot.com/2023/01/espelunciecha-2399-m-desde-la-estacion.html'];DAN=['Crónicas Montañeras','https://danielmurmarin.blogspot.com/2025/02/vertice-anayet-2559-m-y-espelunciecha.html'];PEG=['Montaña Pegaso','https://montanapegaso.es/carteles/2024/Iniesqui2024_info.pdf'];MPI=['MisPirineos','https://rondapyrene.blogspot.com/2019/03/pico-royo-formigal-una-empresa-relajada.html'];ISO=['iso-maps','https://www.iso-maps.com/en/ski-de-randonnee/france/bearn-balaitous-partacua/pic-de-peyrelue-par-cabane-dous-boues-279591'];LIM=['Limbo Blanco','http://limboblanco.blogspot.com/2011/03/pico-royo-vertice-de-anayet.html'];ENT=['Entre Rimayas','https://entrerimayas.com/vertice-de-anayet-2-555mts-y-punta-espelunciecha-2-399mts-con-esquis/'];TOP=['Topo Pyrénées','https://www.topopyrenees.com/skirando-pic-de-peyreget-2487m-par-le-col-de-liou']
TL='<b>Line from OpenStreetMap, simplified.</b> Volunteers mapped it as a ski tour. It shows the usual way, not today’s safe way. Snow, cornices and avalanche danger decide.'
H1='Leave the car park past the pistes and follow the mapped line up the Anayet valley.'
TF=[]
def to(name,W,g,df,frm,sec,text,how,extra,src,pub=None):
    p=[loc(q) for q in gr.path(*W)];h=at(A,res(p,250));up=float(np.clip(np.diff(h),0,None).sum())
    f=feat('t',name,p[::-1],df=df,sec=sec,fix=1,lift=frm,grade=g,climb=int(round(up/10)*10),src=src,text=text,how=how);b=f['steep'];k=[extra] if extra else []
    k.append(f"{b[1]}% of the line is on ground of 35° or more." if b[1] else 'No part of the line is on ground of 35° or more, but slopes above it can still slide.')
    k.append('There is no patrol out here.');f['risk']=' '.join(k);f['line']=TL
    if pub:f['pub']=pub
    TF.append(f)
S1='Anayet valley';S2='French side of the Portalet'
to('Col de Bious',[P0,(-.4527,42.8198)],0,(1,1),AN,S2,'A gentle tour across the wide Anéou bowl to a pass at 2,083 m, with the Midi d’Ossau in view.','From the car park cross the Anéou bowl to the west and climb easily to the pass. Come back the same way.','The bowl is open and has few landmarks, so it is easy to get lost in fog.',[OS])
to('Col de l’Iou',[P0,(-.4491,42.8294)],0,(1,1),AN,S2,'An easy tour across the Anéou bowl to a pass at 2,194 m, facing the Midi d’Ossau.','From the car park cross the Anéou bowl to the north-west and climb to the pass. Come back the same way.','The bowl is open and has few landmarks, so it is easy to get lost in fog.',[TOP,OS])
to('Punta Espelunciecha',[A0,(-.4379,42.7815)],1,(1,2),CP,S1,'The most accessible summit above the Anayet valley, at 2,399 m.',H1+' People report reaching the top without taking their skis off.','The last part below the summit is the steepest.',[SAR,ENT,OS],'Sarrio78: 685 m of climbing and 3 hours up, 4 h 20 min in total for a loop.')
to('Vértice de Anayet',[A0,(-.4608,42.775)],2,(2,2),CP,S1,'A 2,555 m summit beside the Anayet peak, above the Anayet lakes.',H1+' Go past the lakes, then up to the ridge and the summit.','The slopes to the passes below the summit are steep and can carry a cornice. People report needing crampons for the last slope.',[DAN,ENT,OS],'Personal reports: an easy climb in good snow, with a steep finish.')
to('Pico Arroyetas',[A0,(-.4389,42.7661)],2,(2,2),CP,S1,'A 2,556 m summit south of the Anayet valley, with north-facing slopes.',H1+' Turn south below the lakes and climb to the pass, then to the summit.','North-facing slopes keep weak layers for a long time.',[LIM,OS])
to('Pico Culivillas',[A0,(-.4268,42.7651)],2,(2,3),CP,S1,'A 2,509 m summit between Arroyetas and Pico Royo, and the steepest tour here from the Anayet car park.',H1+' Turn south towards the summit ridge.','Steep ground close to cliffs. A mountain club lists crampons for the pass near Pico Royo.',[PEG,OS],'Montaña Pegaso club: EB S3, about 10 km and 850 m of climbing, 7 to 8 hours, by a different way over the Pico Royo pass.')
to('Pico Royo',[(-.415,42.7703),(-.4196,42.7595)],2,(1,2),'Glera de Anayet, reached by the Anayet pistes',S1,'A short, steep climb to a 2,431 m summit right above the pistes.','Start from the pistes in the Glera de Anayet and climb the north side to the summit.','Short, but steep and close to cliffs. A slide here could carry you onto rocks.',[MPI,OS],'MisPirineos: a north side with few difficulties.')
to('Pic de Peyrelue',[(-.3978,42.8196),(-.3821,42.8077)],2,(2,2),RD,S2,'A 2,441 m border summit, with the steepest slopes of the tours in this list.','Leave the road and follow the mapped line south-east to the summit. Check first where you can park.','Long steep slopes. This is a tour for days with a low avalanche level.',[ISO,OS],'iso-maps: a loop of 11 km with 841 m of climbing, about 5 hours.')
G0=json.load(open('fo/geo0.json'))
ids=[f['id'] for f in OF+TF];assert len(ids)==len(set(ids))
json.dump(dict(f=G0['f']+OF+TF,lab=G0['lab']),open(f'out/{n}/geo.json','w'),ensure_ascii=False,separators=(',',':'))
for f in OF+TF:print(f['t'],f['name'],'gr',f['grade'],f['diff'],'len',f['len'],f['top'],f['bot'],f['asp'],f['steep'],'climb',f.get('climb'),'hz',len(f['hz']),f['how'][:110] if f['t']=='o' else '')
