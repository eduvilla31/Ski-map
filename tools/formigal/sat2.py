from wide import *;import rasterio,shutil
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_bounds
from scipy.ndimage import uniform_filter,gaussian_filter
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES')
n='formigal';f=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'));ck=math.cos(math.radians(f['lat']))
S=['XN/2024/8/S2A_30TXN_20240820_0_L2A','XN/2024/8/S2B_30TXN_20240822_0_L2A','YN/2024/8/S2B_30TYN_20240822_0_L2A']
def do(tag,x0,z0,ww,hh):
    p=f'{H}/{n}-{tag}.png';im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);h,wd=im.shape[:2];X0=x0/ck+f['bx0'];Y1=f['by1']-z0/ck
    out=np.zeros((3,h,wd),np.uint8);T=from_bounds(X0,Y1-hh/ck,X0+ww/ck,Y1,wd,h)
    for s in (S[2:] if tag=='hi' else S):
        with rasterio.open(f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/30/T/{s}/TCI.tif') as d:
            for b in(1,2,3):
                t=np.zeros((h,wd),np.uint8);reproject(rasterio.band(d,b),t,dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.cubic,num_threads=4);out[b-1]=np.where(t>0,t,out[b-1])
    s2=out.transpose(1,2,0).astype(np.float32);g=im.mean(2);k=max(24,wd//60)
    flat=((np.abs(np.diff(g,axis=1,append=g[:,-1:]))<.34)&(np.abs(np.diff(g,axis=0,append=g[-1:]))<.34)).astype(np.float32)
    fine=uniform_filter(np.abs(g-gaussian_filter(g,1.5)),k);bad=(uniform_filter(flat,k)>.45)|(fine<1.1)
    bad=uniform_filter(bad.astype(np.float32),k*2)>.25;good=~bad
    if tag=='wide':bad[:]=True;s2=np.clip((s2/255)**.86*255*1.04,0,255)
    else:
        nb=(gaussian_filter(bad.astype(np.float32),wd/14)>.04)&good
        for c in range(3):
            v=s2[...,c];g0=min(1.0,im[...,c][nb].std()/v[nb].std());s2[...,c]=np.clip((v-np.median(v[nb]))*g0+np.median(im[...,c][nb]),0,235)
    m=np.clip(gaussian_filter(bad.astype(np.float32),k/3)*2,0,1)[...,None];r=Image.fromarray((im*(1-m)+s2*m).astype(np.uint8));r.save(p,compress_level=1);r.resize((900,round(900*h/wd))).save(f'fo/p-{tag}.png');print(tag,'filled',round(float(bad.mean()),3),'s2 empty',(out.max(0)==0).mean())
do('hi',0,0,f['w'],f['h']) if sys.argv[1]=='hi' else do('wide',w['x0'],w['z0'],w['w'],w['h'])
