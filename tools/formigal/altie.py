from wide import *;import rasterio,concurrent.futures as cf
from rasterio.warp import transform,reproject,Resampling
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter,distance_transform_edt
n='formigal';f=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'));ck=math.cos(f['lat']*math.pi/180)
X0=w['x0']/ck+f['bx0'];Y1=f['by1']-w['z0']/ck;s=w['w']/ck
xs,ys=transform('EPSG:3857','EPSG:25830',[X0,X0+s,X0,X0+s],[Y1,Y1,Y1-s,Y1-s])
x0=int((min(xs)-300)//100*100);x1=int((max(xs)+400)//100*100);y0=int((min(ys)-300)//100*100);y1=int((max(ys)+400)//100*100);nx,ny=(x1-x0)//5,(y1-y0)//5
T=8000;Q=[(a,b) for a in range(x0,x1,T) for b in range(y0,y1,T)];os.makedirs('fo/t',exist_ok=True)
def get(q):
    a,b=q;p=f'fo/t/{a}-{b}.tif'
    if not os.path.exists(p):
        u=f'https://servicios.idee.es/wcs-inspire/mdt?service=WCS&version=2.0.1&request=GetCoverage&CoverageId=Elevacion25830_5&subset=x({a},{min(a+T,x1)})&subset=y({b},{min(b+T,y1)})&format=image/tiff'
        for k in range(3):
            try:
                d=urllib.request.urlopen(u,timeout=50).read()
                if d[:2] in(b'II',b'MM'):open(p,'wb').write(d);break
            except Exception as e:d=str(e).encode()
        else:return q,d[:200]
    return q,None
with cf.ThreadPoolExecutor(4) as e:bad=[r for r in e.map(get,Q) if r[1]]
print(len(Q),'tiles failed',bad[:2])
if bad:sys.exit()
m=np.full((ny,nx),np.nan,np.float32)
for a,b in Q:
    with rasterio.open(f'fo/t/{a}-{b}.tif') as d:
        v=d.read(1).astype(np.float32);j0=round((y1-d.bounds.top)/5);i0=round((d.bounds.left-x0)/5);nd=d.nodata
        if a==x0 and b==y0:print(d.dtypes,nd,d.res,d.bounds,v.min(),v.max())
        v[(v<=0)|(v>4000)]=np.nan
        jj=max(0,j0);ii=max(0,i0);v=v[jj-j0:,ii-i0:];h=min(v.shape[0],ny-jj);k=min(v.shape[1],nx-ii);m[jj:jj+h,ii:ii+k]=np.where(np.isnan(v[:h,:k]),m[jj:jj+h,ii:ii+k],v[:h,:k])
ok=~np.isnan(m);print('spain covers',round(float(ok.mean()),3))
z=gaussian_filter(np.where(ok,m,0),1.0);wt=gaussian_filter(ok.astype(np.float32),1.0);z=np.where(wt>.01,z/np.maximum(wt,.01),0)
a=z[:ny//2*2,:nx//2*2].reshape(ny//2,2,nx//2,2).mean((1,3));o=ok[:ny//2*2,:nx//2*2].reshape(ny//2,2,nx//2,2).all((1,3))
c=np.zeros_like(a);src=[]
for la,lo in((42,'W001'),(43,'W001')):src.append(f'/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N{la}_00_{lo}_00_DEM/Copernicus_DSM_COG_10_N{la}_00_{lo}_00_DEM.tif')
tr=from_origin(x0,y1,10,10)
for p in src:
    with rasterio.open(p) as d:
        t=np.zeros_like(a);reproject(rasterio.band(d,1),t,dst_transform=tr,dst_crs='EPSG:25830',resampling=Resampling.cubic,num_threads=4);c=np.where(t>0,t,c)
df=(a-c)[o];print('Spain minus Copernicus mean/std',df.mean().round(2),df.std().round(2),'cop max',c.max())
dd=distance_transform_edt(o);k=np.clip(dd/20,0,1);out=np.where(o,a*k+(c)*(1-k),c).astype(np.float32)
np.savez_compressed(f'{H}/{n}-alti.npz',a=out,b=np.array([x0,y1-10*out.shape[0],x0+10*out.shape[1],y1]),res=10.);np.save('fo/spain.npy',o)
def top(la,lo):E,N=transform('EPSG:4326','EPSG:25830',[lo],[la]);i=int((E[0]-x0)/10);j=int((y1-N[0])/10);return round(float(out[j-15:j+16,i-15:i+16].max())),bool(o[j,i])
import pickle
fr=[r for r in pickle.load(open('fo/land.pkl','rb')) if r['elevation'] and r['elevation']>2450 and r['class']=='peak'];import struct
for r in sorted(fr,key=lambda r:-r['elevation'])[:40]:
    lo,la=struct.unpack('<2d',r['geometry'][5:21])
    try:print((r['names'] or {}).get('primary'),r['elevation'],*top(la,lo),end='; ')
    except Exception:pass
