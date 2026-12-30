import sys;ONLY=sys.argv[1:]
from wide import *
src=open('img.py').read();src=src[:src.index('make(13')].replace("n=sys.argv[1];f=json.load(open(f'{H}/out/{n}/frame.json'));w=json.load(open(f'{H}/out/{n}/dem-wide.json'))","f=json.load(open(f'{H}/out/engelberg/frame.json'))");exec(src)
P=[(-1,0),(0,0)]+[(c,1) for c in range(-2,3)]+[(c,2) for c in range(-3,3)]
if 'wide' in ONLY:make(13,-35000,-14000,70000,55000,3600,2829,'big-wide')
for c,r in P:
    if (c,r)!=(0,0) and f'{c},{r}' in ONLY:make(15,c*f['w'],r*f['h'],f['w'],f['h'],4096,round(4096*f['h']/f['w']),f'big{c}_{r}-hi')
