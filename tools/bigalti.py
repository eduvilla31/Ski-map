from wide import *;import rasterio
from rasterio.warp import transform
from rasterio.windows import from_bounds,Window
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES',GDAL_NUM_THREADS='4')
f=json.load(open(f'{H}/out/engelberg/frame.json'));ck=math.cos(f['lat']*math.pi/180)
X=[f['bx0']+x/ck for x in(-35000,35000)];Y=[f['by1']-z/ck for z in(-14000,41000)]
with rasterio.open('/vsicurl/https://data.geo.admin.ch/ch.swisstopo.swissaltiregio/swissaltiregio/swissaltiregio_2056_5728.tif') as d:
    xs,ys=transform('EPSG:3857','EPSG:2056',[X[0],X[1],X[0],X[1]],[Y[0],Y[0],Y[1],Y[1]])
    x0,y1=min(xs)-300,max(ys)+300;W=Window(int((x0-d.bounds.left)/d.res[0]),int((d.bounds.top-y1)/d.res[1]),int((max(xs)-min(xs)+600)/d.res[0]),int((max(ys)-min(ys)+600)/d.res[1]))
    a=d.read(1,window=W,boundless=True,fill_value=-9999);b=d.window_bounds(W);np.savez(f'{H}/big-alti.npz',a=a,b=b,res=d.res[0]);print(a.shape,'missing',(a<0).mean(),a.max())
