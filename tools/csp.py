"""Run after any change to the scripts inside index.html or map.html: browsers run only scripts whose fingerprint is listed in the page's security policy."""
import base64,hashlib,pathlib,re
R=pathlib.Path(__file__).resolve().parent.parent
for f in('index.html','map.html'):
    s=(R/f).read_bytes().decode();h=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.replace('\r\n','\n').encode()).digest()).decode()+"'" for x in re.findall(r'<script>(.*?)</script>',s,re.S))
    n=re.sub(r"(script-src 'self')[^;]*",lambda m:m[1]+' '+h,s,count=1);(R/f).write_bytes(n.encode());print(f,'updated' if n!=s else 'already right')
