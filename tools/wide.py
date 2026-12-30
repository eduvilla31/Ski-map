import math,json,base64,io,os,sys,numpy as np,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R=6378137;H=os.path.dirname(os.path.abspath(__file__))
A={'zermatt':dict(box=(7.60,45.90,7.83,46.05),peaks={'Matterhorn 4478':(45.9764,7.6586),'Dufourspitze 4634':(45.9369,7.8668)}),
   'engelberg':dict(box=(8.33,46.74,8.48,46.86),peaks={'Titlis 3238':(46.7719,8.4378)}),
   'verbier':dict(box=(7.17,46.03,7.42,46.20),peaks={'Mont Fort 3329':(46.0806,7.3187),'Rosablanche 3336':(46.0725,7.3486)})}
mx=lambda lo:lo*math.pi/180*R
my=lambda la:R*math.log(math.tan(math.pi/4+la*math.pi/360))
def tile(z,x,y):
    p=f'{H}/tiles/{z}-{x}-{y}.png'
    if not os.path.exists(p):
        d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=30).read();open(p,'wb').write(d)
    a=np.asarray(Image.open(p).convert('RGB')).astype(float);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def mosaic(z,X0,Y0,X1,Y1):
    res=2*math.pi*R/2**z/256;O=math.pi*R
    tx=range(int((X0+O)/res/256),int((X1+O)/res/256)+1);ty=range(int((O-Y1)/res/256),int((O-Y0)/res/256)+1)
    with ThreadPoolExecutor(12) as e: t=dict(zip([(x,y) for y in ty for x in tx],e.map(lambda q:tile(z,*q),[(x,y) for y in ty for x in tx])))
    m=np.block([[t[x,y] for x in tx] for y in ty])
    def at(X,Y):
        c=(X+O)/res-tx[0]*256-.5;r=(O-Y)/res-ty[0]*256-.5
        i=np.clip(c.astype(int),0,m.shape[1]-2);j=np.clip(r.astype(int),0,m.shape[0]-2);u=c-i;v=r-j
        return m[j,i]*(1-u)*(1-v)+m[j,i+1]*u*(1-v)+m[j+1,i]*(1-u)*v+m[j+1,i+1]*u*v
    return at
def main():
  pass
for n,a in ({} if __name__!="__main__" else {k:v for k,v in A.items() if len(sys.argv)<2 or k==sys.argv[1]}).items():
    lo0,la0,lo1,la1=a['box'];lat=(la0+la1)/2;ck=math.cos(lat*math.pi/180);bx,by=mx(lo0),my(la1)
    cx,cy=mx((lo0+lo1)/2),(my(la0)+my(la1))/2;half=21000/ck;N=561
    X=np.linspace(cx-half,cx+half,N);Y=np.linspace(cy+half,cy-half,N)
    at=mosaic(12,X[0]-500,Y[-1]-500,X[-1]+500,Y[0]+500);h=at(*np.meshgrid(X,Y))
    base=int(h.min()//100*100);u=np.round((h-base)*10).astype('<u2');assert (h-base).max()<6553
    json.dump(dict(nx=N,ny=N,x0=(X[0]-bx)*ck,z0=(by-Y[0])*ck,w=2*half*ck,h=2*half*ck,base=base,step=.1,z=base64.b64encode(u.tobytes()).decode()),open(f'{H}/out/{n}/dem-wide.json','w'))
    json.dump(dict(bx0=bx,by1=by,lat=lat,w=(mx(lo1)-bx)*ck,h=(by-my(la0))*ck),open(f'{H}/out/{n}/frame.json','w'))
    print(n,'range',round(h.min()),round(h.max()),'detail km',round((mx(lo1)-bx)*ck/1000,1),round((by-my(la0))*ck/1000,1),os.path.getsize(f'{H}/out/{n}/dem-wide.json'))
    for p,(la,lo) in a['peaks'].items():
        g=np.linspace(-150,150,31)/ck;xx,yy=np.meshgrid(mx(lo)+g,my(la)+g);print('  ',p,'map says',round(at(xx,yy).max()))
