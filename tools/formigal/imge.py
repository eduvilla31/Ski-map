from wide import *
n=sys.argv[1];f=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'));ck=math.cos(f['lat']*math.pi/180);O=math.pi*R
def get(a):
    z,x,y=a;p=f'{H}/tiles/e{z}-{x}-{y}.jpg'
    if not os.path.exists(p):
        for k in range(3):
            try: d=urllib.request.urlopen(urllib.request.Request(f'https://www.ign.es/wmts/pnoa-ma?service=WMTS&request=GetTile&version=1.0.0&layer=OI.OrthoimageCoverage&style=default&format=image/jpeg&tilematrixset=GoogleMapsCompatible&tilematrix={z}&tilerow={y}&tilecol={x}',headers={'User-Agent':'ski-map-build/1.0'}),timeout=20).read();break
            except urllib.error.HTTPError as e:
                if e.code in(400,404,204): d=b'';break
                d=None
            except Exception: d=None
        if d is None: return 'fail'
        open(p,'wb').write(d)
    b=open(p,'rb').read();return Image.open(io.BytesIO(b)).convert('RGB') if b else None
def make(z,x0,z0,ww,hh,pw,ph,out):
    res=2*O/2**z;X0=x0/ck+f['bx0'];Y1=f['by1']-z0/ck;X1=X0+ww/ck;Y0=Y1-hh/ck
    tx=range(int((X0+O)/res),int((X1+O)/res)+1);ty=range(int((O-Y1)/res),int((O-Y0)/res)+1);L=[(z,x,y) for y in ty for x in tx]
    with ThreadPoolExecutor(10) as e:T=list(e.map(get,L))
    m=Image.new('RGBA',(len(tx)*256,len(ty)*256),(0,0,0,0));miss=fail=0
    for(_,x,y),t in zip(L,T):
        if t=='fail':fail+=1
        elif t is None:miss+=1
        else:m.paste(t,((x-tx[0])*256,(y-ty[0])*256))
    k=256/res;box=[((X0+O)/res-tx[0])*256,((O-Y1)/res-ty[0])*256,((X1+O)/res-tx[0])*256,((O-Y0)/res-ty[0])*256]
    m.resize((pw,ph),Image.LANCZOS,box=box).save(f'{H}/{out}.png',compress_level=1);print(out,len(L),'missing',miss,'failed',fail,pw,ph,flush=True)
make(13,w['x0'],w['z0'],w['w'],w['h'],2560,2560,n+'-wide')
make(15,0,0,f['w'],f['h'],4096,round(4096*f['h']/f['w']),n+'-hi')
