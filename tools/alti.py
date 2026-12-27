from wide import *;import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES',GDAL_NUM_THREADS='4')
n=sys.argv[1]
with rasterio.open('/vsicurl/https://data.geo.admin.ch/ch.swisstopo.swissaltiregio/swissaltiregio/swissaltiregio_2056_5728.tif') as d:
    print(d.bounds,d.res,d.nodata,d.block_shapes[0],d.shape)
    f=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'));ck=math.cos(f['lat']*math.pi/180)
    X0=w['x0']/ck+f['bx0'];Y1=f['by1']-w['z0']/ck;s=w['w']/ck
    xs,ys=transform('EPSG:3857','EPSG:2056',[X0,X0+s,X0,X0+s],[Y1,Y1,Y1-s,Y1-s])
    x0,y1=min(xs)-300,max(ys)+300;c,r=(x0-d.bounds.left)/d.res[0],(d.bounds.top-y1)/d.res[1]
    W=Window(int(c),int(r),int((max(xs)-min(xs)+600)/d.res[0]),int((max(ys)-min(ys)+600)/d.res[1]))
    a=d.read(1,window=W,boundless=True,fill_value=-9999);b=d.window_bounds(W);np.savez_compressed(f'{H}/{n}-alti.npz',a=a,b=b,res=d.res[0]);print(n,a.shape,'missing',round(float((a<0).mean()),3),a.max())
