import sys;ARG=sys.argv[1:];sys.argv=["x","big"]
from wide import *
from rasterio.warp import transform
from PIL import ImageFilter
n='big';fr=json.load(open(f'{H}/out/engelberg/frame.json'));q=np.load(f'{H}/big-alti.npz');a=q['a'].astype(np.float32);b=q['b'];res=float(q['res'])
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
    E,N=transform('EPSG:3857','EPSG:2056',((x0+xx*w)/ck+fr['bx0']).ravel(),(fr['by1']-(z0+yy*h)/ck).ravel())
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
from scipy.ndimage import gaussian_filter
def blur(m,r):return gaussian_filter(m.astype(np.float32),r,truncate=3)
def winter(x0,z0,w,h,tag,sat):
    im=Image.open(f'{H}/{sat}.png').convert('RGB');W,Ht=im.size;c,r=grid(x0,z0,w,h,W,Ht,True);S=samp(sl,c,r);E=samp(a,c,r);k=w/W
    lt=samp(blur(hs,2.2),c,r)*.6+samp(hs,c,r)*.4
    I=np.asarray(im).astype(np.float32);lum=I.mean(2);loc_=blur(lum,40/k);fine=np.clip(lum-loc_,-60,60)
    sh=np.clip((lt-.42)/.42,0,1)[...,None]                             # 0 shade, 1 sun
    snow=np.array([158,181,218],np.float32)*(1-sh)+np.array([222,231,245],np.float32)*sh+fine[...,None]*.22
    g=blur(I[...,1]-(I[...,0]+I[...,2])/2,14/k)
    line=2300 if n=='zermatt' else 1950
    dark=np.clip((104-lum)/26,0,1);tree=dark*np.clip((g+1)/5,0,1)*np.clip((line-E)/180,0,1)*(S>.6)
    dens=blur(tree,22/k);tree=np.clip(tree*np.clip(dens*3.2,0,1)+np.clip(dens-.45,0,1)*.5,0,1)[...,None]
    tc=np.array([44,66,68],np.float32)*(.8+.35*sh)+(lum-blur(lum,9/k))[...,None]*.75
    warm=np.clip((loc_-lum+18)/34,0,1);rock=(np.clip((S-43)/11,0,1)*(.25+.75*warm))[...,None]     # broken up by the photo, not a flat band
    rc=I*np.array([.62,.55,.54],np.float32)+np.array([14,12,16],np.float32);out=snow*(1-rock)+(rc*.8+snow*.2)*rock
    out=out*(1-tree)+tc*tree
    lake=blur(np.asarray(Image.fromarray(((S<.12)&(E<1100)).astype(np.uint8)*255).filter(ImageFilter.MedianFilter(9))),1)[...,None]/255;out=out*(1-lake)+np.array([58,84,108],np.float32)*lake
    o=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
    if tag:o.save(O+'winter-wide.jpg',quality=80)
    else:o.save(O+'winter-hi.jpg',quality=80);o.resize((W//2,Ht//2),Image.LANCZOS).save(O+'winter.jpg',quality=80)
    x=np.asarray(o.resize((800,800)));print(n,tag,x.reshape(-1,3).mean(0).round())

def layers(x0,z0,w,h,tag,sat,pw):
    ph=round(pw*h/w);s=samp(sl,*grid(x0,z0,w,h,pw,ph,True));pal(np.digitize(s,[30,35,40,45]),PAL,f'slope{tag}.png');pal(s>=50,[(0,0,0,0),(122,0,38,255)],f'cliffs{tag}.png')
    Image.open(f'{H}/{sat}.png').convert('RGB').save(O+('satellite-hi.jpg' if not tag else 'satellite-wide.jpg'),quality=80)
fw,fh=fr['w'],fr['h']
for k in ARG:
    if k=='wide':
        O=f'{H}/out/big/';X=(-35000,-14000,70000,55000);layers(*X,'-wide','big-wide',3600);winter(*X,'-wide','big-wide');v=dem(*X,934,734,'dem-wide.json',False)
    else:
        c,r=map(int,k.split(','));O=f'{H}/out/big/{c}_{r}/';os.makedirs(O,exist_ok=True);X=(c*fw,r*fh,fw,fh);s=f'big{c}_{r}-hi';layers(*X,'',s,2400);winter(*X,'',s);v=dem(*X,801,round(800*fh/fw)+1,'dem.json',False)
    print(k,v.min(),v.max(),flush=True)
