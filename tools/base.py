"""The ground under the whole map: snowy relief tiles for Europe, from open height tiles (Mapzen terrain on AWS) and forest from ESA WorldCover 2021.
usage: base.py <level> <part> <parts> [list]   levels: 5 (one picture), 7 (all land), 9 (mountains)
needs wide.py beside it and WorldCover squares of 3 degrees reduced to 2250 px in wc/"""
import sys;ARG=sys.argv[1:]
from wide import *
from scipy.ndimage import gaussian_filter,map_coordinates
O=math.pi*R;OUT=f'{H}/base/';WC={}
def wc(la,lo):
    n=f"{'N' if la>=0 else 'S'}{abs(la):02d}{'E' if lo>=0 else 'W'}{abs(lo):03d}"
    if n not in WC:
        p=f'{H}/wc/{n}.npy';a=np.load(p) if os.path.exists(p) else None
        WC[n]=None if a is None else (a,(gaussian_filter((a==10).astype(np.float32),1)),)
        if len(WC)>8:WC.pop(next(iter(WC)))
    return WC[n]
def cover(X,Y):
    """tree share and water at mercator points"""
    lo=X[0]/R*180/math.pi;la=(2*np.arctan(np.exp(Y[:,0]/R))-math.pi/2)*180/math.pi
    t=np.zeros(X.shape,np.float32);w=np.ones(X.shape,np.float32);s=np.zeros(X.shape,bool)
    for a in range(int(la.min()//3*3),int(la.max()//3*3)+3,3):
        for o in range(int(lo.min()//3*3),int(lo.max()//3*3)+3,3):
            r=np.where((la>=a)&(la<a+3))[0];c=np.where((lo>=o)&(lo<o+3))[0]
            if not len(r) or not len(c):continue
            q=wc(a,o)
            if q is None:continue
            i=((a+3-la[r])/3*2250).astype(int).clip(0,2249);j=((lo[c]-o)/3*2250).astype(int).clip(0,2249);g=np.ix_(r,c);v=np.ix_(i,j)
            t[g]=q[1][v];w[g]=(q[0][v]==80)|(q[0][v]==0);s[g]=True
    return t,w
def tones(h,res,t,w,zf,la):
    """same look as the detailed areas: blue-white snow, dark forest, rock on steep ground, light from the north-west. zf lifts the relief when zoomed out"""
    gx=np.gradient(h,axis=1)/res;gy=np.gradient(h,axis=0)/res;S=np.degrees(np.arctan(np.hypot(gx,gy)));gx,gy=gx*zf,gy*zf
    hs=np.clip((gx*.5+gy*.5+.75)/np.sqrt(1+gx**2+gy**2),0,1.2);lt=gaussian_filter(hs,1)*.5+hs*.5;sh=np.clip((lt-.42)/.42,0,1)[...,None]
    snow=np.array([158,181,218],np.float32)*(1-sh)+np.array([222,231,245],np.float32)*sh
    sl=900+np.clip(45-la,0,9)*130;low=np.clip((sl-h)/700,0,1)[...,None]          # the snow line rises towards the south
    green=np.array([150,170,160],np.float32)*(.72+.42*sh);out=snow*(1-low*.85)+green*low*.85
    rock=(np.clip((S-38)/14,0,1)*.6)[...,None];out=out*(1-rock)+np.array([104,100,108],np.float32)*(.7+.5*sh)*rock
    tr=(np.clip(t*1.15,0,1)*.8)[...,None];out=out*(1-tr)+np.array([54,77,80],np.float32)*(.75+.45*sh)*tr
    w=gaussian_filter(w,.6)[...,None];return np.clip(out*(1-w)+np.array([92,124,152],np.float32)*w,0,255).astype(np.uint8)
def one(z,x,y,px,n):
    p=f'{OUT}{z}/{x}_{y}'
    if os.path.exists(p+'.bin'):return
    s=2*O/2**z;X0=x*s-O;Y1=O-y*s;r=s/px;pad=8;c=(np.arange(-pad,px+pad)+.5)*r;X,Y=np.meshgrid(X0+c,Y1-c)
    zt=int(round(math.log2(2*O/256/r)));at=mosaic(min(zt,12),X0-20*r,Y1-s-20*r,X0+s+20*r,Y1+20*r);h=at(X,Y);t,w=cover(X,Y);w=np.where(h<-5,1,w)
    ck=1/math.cosh((Y1-s/2)/R);im=tones(np.maximum(h,0),r*ck,t,w,{5:5,7:2,9:1}[z],(2*np.arctan(np.exp(Y/R))-math.pi/2)*180/math.pi)[pad:-pad,pad:-pad]
    g=np.linspace(0,s,n);G=np.maximum(at(*np.meshgrid(X0+g,Y1-g)),0);b=io.BytesIO();Image.fromarray(im).save(b,'JPEG',quality=78 if z==9 else 80,optimize=True)
    j=b.getvalue();j+=b'\0'*(len(j)%2);os.makedirs(OUT+str(z),exist_ok=True);u=np.round(G*10).clip(0,65000).astype('<u2')
    open(p+'.bin','wb').write(np.array([len(j),n],'<u4').tobytes()+j+u.tobytes())
if __name__=='__main__':
    z=int(ARG[0])
    if z==5:                                    # 4 x 6 squares in one picture
        T=[(x,y) for y in range(7,13) for x in range(15,19)]
        with ThreadPoolExecutor(4) as e:list(e.map(lambda q:one(5,*q,512,97),T))
    else:
        L=json.load(open(f'{H}/base/tiles.json'))[str(z)][int(ARG[1])::int(ARG[2])]
        for q in L:one(z,*q,*{7:(512,97),9:(1024,193)}[z])
        print(z,ARG[1],len(L))
