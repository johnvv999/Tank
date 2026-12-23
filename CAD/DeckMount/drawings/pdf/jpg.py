import re, os
from PIL import Image
src='/home/user/tank/CAD/DeckMount/images/'; dst='/tmp/claude-0/pdf/img/'; os.makedirs(dst, exist_ok=True)
h=open('/tmp/claude-0/pdf/assembly.html').read()
def rep(m):
    n=m.group(1); im=Image.open(src+n).convert('RGB'); im.thumbnail((1500,1500))
    o=dst+n.replace('.png','.jpg'); im.save(o, quality=85); return 'src="file://'+o+'"'
h=re.sub(r'src="images/([^"]+\.png)"', rep, h); open('/tmp/claude-0/pdf/assembly.html','w').write(h)
