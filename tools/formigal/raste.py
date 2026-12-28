from wide import *
from rasterio.warp import transform
from PIL import ImageFilter
n=sys.argv[1];CRS='EPSG:25830' if n=='formigal' else 'EPSG:2056';fr=json.load(open(f'{H}/out/{n}/frame.json'));q=np.load(f'{H}/{n}-alti.npz');a=q['a'].astype(np.float32);b=q['b'];res=float(q['res'])
assert a.min()>0 and a.max()<4700
ck=math.cos(fr['lat']*math.pi/180);O=f'{H}/out/{n}/'
p=np.pad(a,1,'edge')
gx=((p[:-2,2:]+2*p[1:-1,2:]+p[2:,2:])-(p[:-2,:-2]+2*p[1:-1,:-2]+p[2:,:-2]))/(8*res)
gy=((p[2:,:-2]+2*p[2:,1:-1]+p[2:,2:])-(p[:-2,:-2]+2*p[:-2,1:-1]+p[:-2,2:]))/(8*res)
sl=np.degrees(np.arctan(np.hypot(gx,gy)))
nz=1/np.sqrt(1+gx**2+gy**2);hs=np.clip((gx*.5+gy*.5+.75)*nz,0,1.2)   # light from north-west
def grid(x0,z0,w,h,nx,ny,centre):
    fx=(np.arange(nx)+.5)/nx if centre else np.linspace(0,1,nx);fy=(np.arange(ny)+.5)/ny if centre else np.linspace(0,1,ny)
    # exact transform on a coarse lattice, then interpolate
    cx=np.linspace(0,1,41);cy=np.linspace(0,1,41);xx,yy=np.meshgrid(cx,cy)
    E,N=transform('EPSG:3857',CRS,((x0+xx*w)/ck+fr['bx0']).ravel(),(fr['by1']-(z0+yy*h)/ck).ravel())
    def up(v):
        v=np.array(v).reshape(41,41);t=np.array([np.interp(fx,cx,r) for r in v]);return np.array([np.interp(fy,cy,t[:,i]) for i in range(nx)],dtype=np.float32).T
    return (up(E)-b[0])/res-.5,(b[3]-up(N))/res-.5
def samp(m,c,r):
    i=np.clip(c.astype(int),0,m.shape[1]-2);j=np.clip(r.astype(int),0,m.shape[0]-2);u=c-i;v=r-j
    return m[j,i]*(1-u)*(1-v)+m[j,i+1]*u*(1-v)+m[j+1,i]*(1-u)*v+m[j+1,i+1]*u*v
PAL=[(0,0,0,0),(250,220,20,150),(255,130,20,175),(225,20,30,190),(150,60,175,200)]
def dem(x0,z0,w,h,nx,ny,out,first):
    v=samp(a,*grid(x0,z0,w,h,nx,ny,False));base=int(v.min()//100*100);u=np.round((v-base)*10).astype('<u2')
    d=dict(nx=nx,ny=ny);d.update({} if first else dict(x0=x0,z0=z0));d.update(w=w,h=h,base=base,step=.1,z=base64.b64encode(u.tobytes()).decode());json.dump(d,open(O+out,'w'));return v
def pal(ix,cols,out):
    im=Image.fromarray(ix.astype(np.uint8),'P');im.putpalette([c for k in cols for c in k[:3]]);im.save(O+out,optimize=True,transparency=bytes(k[3] for k in cols))
def layers(x0,z0,w,h,tag,sat,pw):
    ph=round(pw*h/w);s=samp(sl,*grid(x0,z0,w,h,pw,ph,True));pal(np.digitize(s,[30,35,40,45]),PAL,f'slope{tag}.png');pal(s>=50,[(0,0,0,0),(122,0,38,255)],f'cliffs{tag}.png')
    im=Image.open(f'{H}/{n}-{sat}.png').convert('RGB');W,Ht=im.size;c,r=grid(x0,z0,w,h,W,Ht,True);S=samp(sl,c,r);E=samp(a,c,r);L=samp(hs,c,r)
    im.save(O+('satellite-hi.jpg' if not tag else 'satellite-wide.jpg'),quality=80)
    I=np.asarray(im).astype(np.float32);lum=I.mean(2);bl=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32)
    snow=np.array([214,228,248],np.float32)*(.52+.52*L)[...,None]+np.clip(lum-bl,-45,45)[...,None]*.28
    g=I[...,1]-(I[...,0]+I[...,2])/2
    tree=np.clip((98-lum)/28,0,1)*np.clip((g+3)/7,0,1)*np.clip((2330-E)/150,0,1)*(S>.6)
    tree=np.asarray(Image.fromarray((tree*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255
    rock=np.clip((S-46)/10,0,1)*(.45+.4*np.clip((130-lum)/70,0,1))
    rc=np.array([88,86,92],np.float32)*(.6+.55*L)[...,None]+(lum-bl)[...,None]*.4
    tc=np.array([50,72,68],np.float32)*(.72+.4*L)[...,None]+(lum-bl)[...,None]*.6
    out=snow*(1-rock[...,None])+rc*rock[...,None];out=out*(1-tree[...,None]*.88)+tc*tree[...,None]*.88
    lake=((S<.12)&(E<900)).astype(np.uint8)*255;lake=np.asarray(Image.fromarray(lake).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255
    out=out*(1-lake)+np.array([58,84,108],np.float32)*lake
    o=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
    if tag:o.save(O+'winter-wide.jpg',quality=80)
    else:o.save(O+'winter-hi.jpg',quality=80);o.resize((W//2,Ht//2),Image.LANCZOS).save(O+'winter.jpg',quality=80)
    o.resize((900,round(900*Ht/W))).save(f'{H}/prev-{n}{tag}.png')
w=json.load(open(O+'dem-wide.json'))
layers(0,0,fr['w'],fr['h'],'','hi',2400)
v=dem(0,0,fr['w'],fr['h'],801,round(800*fr['h']/fr['w'])+1,'dem.json',True)
layers(w['x0'],w['z0'],w['w'],w['h'],'-wide','wide',2400)
v2=dem(w['x0'],w['z0'],w['w'],w['h'],561,561,'dem-wide.json',False)
def top(la,lo,g=a):
    E,N=transform('EPSG:4326',CRS,[lo],[la]);c=int((E[0]-b[0])/res);r=int((b[3]-N[0])/res);return round(float(g[r-15:r+16,c-15:c+16].max()))
print(n,v.min(),v.max(),v2.min(),v2.max(),{k.rsplit(' ',1)[0]:(int(k.rsplit(' ',1)[1]),top(*p)) for k,p in A[n]['peaks'].items()})
