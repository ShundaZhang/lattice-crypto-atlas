"""Evidence-backed checks for new lessons and public toy figures, no crypto deployment."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from fractions import Fraction as F
import xml.etree.ElementTree as ET
import re,math
from toy_models import examples,negacyclic_mul,gso,lll,shift_x,dot
ROOT=Path(__file__).resolve().parent
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.images=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='h1':self.h1+=1
  for key in ('href','src'):
   if key in d:self.links.append(d[key])
  if tag=='img':
   assert d.get('alt') and int(d.get('width','0'))>0 and int(d.get('height','0'))>0
   self.images.append(d['src'])
pages={}
for path in ROOT.glob('*.html'):
 page=Page();page.feed(path.read_text());pages[path.name]=page
 assert len(page.ids)==len(set(page.ids)),(path,'duplicate IDs')
 assert page.h1==1,(path,'H1')
for name,page in pages.items():
 for url in page.links:
  parsed=urlsplit(url)
  if parsed.scheme or parsed.netloc:continue
  path=unquote(parsed.path) or name
  assert (ROOT/path).is_file(),(name,url)
  if parsed.fragment and path.endswith('.html'):assert parsed.fragment in pages[path].ids,(name,url)
for suffix in ('','.zh'):
 p=pages[f'learn{suffix}.html'];text=(ROOT/f'learn{suffix}.html').read_text()
 assert len(p.images)==11 and text.count('<article')==9
 for ident in ('lll-worked','lll-gso','lll-trace','module-keys','module-worked','ntru','ntru-polynomials','ntru-falcon','encoded-keys','sis-collision'):assert ident in p.ids
 assert text.count('点击图片查看完整大图。' if suffix else 'Open the image for full size.')==11
 # New chapters must never leave an unnumbered or duplicate reading-index entry.
 index=re.search(r'<nav[^>]*class="reading-nav".*?</nav>',text,re.S)[0]
 entries=re.findall(r'<a href="#([^"]+)">(\d{2}) / [^<]+</a>',index)
 order=['math','geometry','hardness','reduction','lwe','module','ntru','schemes','beyond']
 assert entries==[(ident,f'{i:02}') for i,ident in enumerate(order,1)],(suffix,entries)
 labels=re.findall(r'<article class="chapter(?: cc-extension)?" id="([^"]+)"><span class="chapter-number">(\d{2}) / ',text)
 assert labels==entries,(suffix,'article/index numbering mismatch')
 maths=re.findall(r'<math\b.*?</math>',text,re.S)
 assert len(maths)>=15
 for x in maths:
  tree=ET.fromstring(x);assert tree.attrib.get('aria-label')
 assert 'Anthropic' not in text and 'N-th Degree Truncated Polynomial Ring' not in text
 assert all(x not in text for x in ('/Users/','/var/folders/','chatgpt-conversation://'))
 print(f'PASS: learn{suffix}.html: 11 described figures; 9 articles; {len(maths)} equations; intact links/anchors')
for file in (ROOT/'assets').glob('*.svg'):ET.parse(file)
print('PASS: all local figure SVGs parse')
r=examples();assert r['module_t']==[[8,1],[8,5]] and r['ntru']['h']==10
assert negacyclic_mul([3,2],[1,1])==[1,5]
assert r['lll_row_basis']==[[-1,0],[0,1]]
assert r['lll_trace'][0]['multiple']==2 and r['lll_trace'][1]['operation']=='swap'
assert r['lll_trace'][2]['multiple']==-4
b0=[[4,1],[7,2]];u=r['lll_transform_U']
assert [[sum(u[i][k]*b0[k][j] for k in range(2)) for j in range(2)] for i in range(2)]==r['lll_row_basis']
assert abs(u[0][0]*u[1][1]-u[0][1]*u[1][0])==1
stars,mu=gso(b0);assert mu[1][0]==F(30,17)
red=[b0[0],[-1,0]];stars,mu=gso(red)
assert F(3,4)*dot(stars[0],stars[0])==F(51,4)
assert dot(stars[1],stars[1])+mu[1][0]**2*dot(stars[0],stars[0])==1
assert r['negacyclic_states'][1]==[-3,1,-1,2]
assert r['negacyclic_states'][4]==[-1,1,-2,-3] and r['negacyclic_states'][8]==[1,-1,2,3]
assert all(dot(x,x)==15 for x in r['negacyclic_states'])
# Column-basis NTRU transform and exact congruence points.
B=[[1,0],[10,17]];U=[[2,-3],[-1,2]]
assert [[sum(B[i][k]*U[k][j] for k in range(2)) for j in range(2)] for i in range(2)]==[[2,-3],[3,4]]
assert min(u*u+v*v for u in range(-4,5) for v in range(-4,5) if (u or v) and (v-10*u)%17==0)==13
ns={'s':'http://www.w3.org/2000/svg'}
for suffix in ('','.zh'):
 for name,kind in [('ntru-same-lattice','ntru'),('lll-same-lattice','lll')]:
  svg=ET.parse(ROOT/f'assets/{name}{suffix}.svg').getroot()
  groups=[x for x in svg.findall('.//s:g',ns) if x.attrib.get('data-plot','').startswith(kind)]
  sets=[]
  for group in groups:
   pts={(int(c.attrib['data-u']),int(c.attrib['data-v'])) for c in group.findall('s:circle',ns) if 'data-u' in c.attrib}
   assert pts
   if kind=='ntru':assert all((v-10*u)%17==0 for u,v in pts)
   sets.append(pts)
  assert len(sets)==2 and sets[0]==sets[1]
assert 3*256*12//8+32==1184 and 1152+1184+32+32==2400
print('PASS: exact polynomial keys, LLL trace/GSO/Lovász, unimodular bases, NTRU points, negacyclic norms and encoded sizes')
