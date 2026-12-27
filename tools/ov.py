import re,urllib.request,sys,io,concurrent.futures as cf,pyarrow.parquet as pq,pyarrow.compute as pc,json,collections
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
rel=sorted(re.findall(r'<Prefix>(release/[^<]+)</Prefix>',urllib.request.urlopen(B+'?list-type=2&prefix=release/&delimiter=/',timeout=20).read().decode()))
rel=[r for r in rel if re.match(r'release/\d',r)][-1];print(rel)
class F(io.RawIOBase):
    def __init__(s,k,n):s.k,s.n,s.p=k,n,0
    def readable(s):return True
    def seekable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def read(s,n=-1):
        n=s.n-s.p if n<0 else min(n,s.n-s.p)
        if n<=0:return b''
        for i in range(3):
            try:d=urllib.request.urlopen(urllib.request.Request(B+s.k,headers={'Range':f'bytes={s.p}-{s.p+n-1}'}),timeout=30).read();break
            except Exception:
                if i==2:raise
        s.p+=len(d);return d
BB=(7.45,45.80,8.66,46.98)
def go(a):
    k,n=a;f=pq.ParquetFile(F(k,n),pre_buffer=True);md=f.metadata;ix={md.schema.column(i).path:i for i in range(md.num_columns)};g=[]
    for i in range(md.num_row_groups):
        st=lambda c:md.row_group(i).column(ix['bbox.'+c]).statistics
        if st('xmax').max>=BB[0] and st('xmin').min<=BB[2] and st('ymax').max>=BB[1] and st('ymin').min<=BB[3]:g.append(i)
    out=[]
    for i in g:
        t=f.read_row_group(i,columns=['id','geometry','names','subtype','class','source_tags','bbox'])
        b=t['bbox'].combine_chunks();m=pc.and_(pc.and_(pc.greater(b.field('xmax'),BB[0]),pc.less(b.field('xmin'),BB[2])),pc.and_(pc.greater(b.field('ymax'),BB[1]),pc.less(b.field('ymin'),BB[3])));out+=t.filter(m).to_pylist()
    return out
import pickle
ty=sys.argv[1];x=urllib.request.urlopen(B+f'?list-type=2&prefix={rel}theme=base/type={ty}/',timeout=20).read().decode()
fs=[(k,int(n)) for k,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',x)]
with cf.ThreadPoolExecutor(8) as e:R=[r for l in e.map(go,fs) for r in l]
pickle.dump(R,open(ty+'.pkl','wb'));print(ty,len(fs),'files',len(R))
piste=[r for r in R if any('piste' in k for k,_ in (r['source_tags'] or []))]
print(ty,'pistes',len(piste),collections.Counter(dict(r['source_tags']).get('piste:type') for r in piste),collections.Counter(r['geometry'][1] for r in piste))
if piste:print(dict(piste[0]['source_tags']))
print(collections.Counter((r['subtype'],r['class']) for r in R if r['subtype'] in('aerialway','winter_sports')))
