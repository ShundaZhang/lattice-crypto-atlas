"""Idempotently extend the established static site, without replacing its base pages."""
from pathlib import Path
from hashlib import sha256
import re
from concepts_figures import generate
ROOT=Path(__file__).resolve().parent

def clear(s):return re.sub(r'<!-- CONCEPTS:[^>]*:START -->[\s\S]*?<!-- CONCEPTS:[^>]*:END -->','',s)
def mark(name,body):return '<!-- CONCEPTS:'+name+':START -->'+body+'<!-- CONCEPTS:'+name+':END -->'

def number_chapters(s):
 # Use one chapter order for the reading index and the matching article labels.
 order=('math','geometry','hardness','reduction','lwe','module','ntru','schemes','beyond')
 def index(match):
  body=match[0]
  for number,ident in enumerate(order,1):
   body=re.sub(r'(<a href="#'+ident+r'">)(?:\d+ / )?([^<]+)',lambda m:m[1]+f'{number:02} / '+m[2],body)
  return body
 s=re.sub(r'<nav[^>]*class="reading-nav".*?</nav>',index,s,flags=re.S)
 for number,ident in enumerate(order,1):
  s=re.sub(r'(<article class="chapter(?: cc-extension)?" id="'+ident+r'"><span class="chapter-number">)(?:\d+ / )?',lambda m:m[1]+f'{number:02} / ',s)
 return s

def build():
 generate(ROOT)
 from concepts_content import sections
 for zh in (False,True):
  suffix='.zh' if zh else '';page=ROOT/f'learn{suffix}.html';s=clear(page.read_text());parts,ntru=sections(zh)
  for ident,body in parts.items():
   start=s.index('<article class="chapter" id="'+ident+'"');end=s.index('</article>',start)
   s=s[:end]+mark(ident,'<div class="cc-content">'+body+'</div>')+s[end:]
  start=s.index('<article class="chapter" id="module"');end=s.index('</article>',start)+len('</article>')
  s=s[:end]+mark('ntru',ntru)+s[end:]
  # Add a stable entry to both chapter navigations, preserving the original links.
  for match in reversed(list(re.finditer(r'<a href="#module">[^<]*</a>',s))):
   label='NTRU 图解' if zh else 'NTRU geometry'
   s=s[:match.end()]+mark('navigation','<a href="#ntru">'+label+'</a>')+s[match.end():]
  s=number_chapters(s)
  style='<link rel="stylesheet" href="concepts.css?v='+sha256((ROOT/'concepts.css').read_bytes()).hexdigest()[:12]+'">'
  s=s.replace('</head>',mark('style',style)+'</head>')
  old='内容核对 · 2026.09.24' if zh else 'Content check · 2026.09.24'
  # First build changes the date; later builds preserve the accurate scoped statement.
  current='基础概念扩展 · 2026.12.01；原有导读 · 2026.09.24' if zh else 'Concept expansion · 2026.12.01; original guide · 2026.09.24'
  s=s.replace(old,current)
  page.write_text(s)
  home=ROOT/f'index{suffix}.html';s=clear(home.read_text())
  if zh:
   title='从具体图像看懂模格、NTRU 与 LLL';desc='新增带坐标的格点图、讨论图改编、可核算的小例子及真实密钥编码布局。';labels=['模格的公钥与私钥','NTRU 图解','LLL 手算与图解']
  else:
   title='See module lattices, NTRU and LLL in concrete pictures';desc='Coordinate-based lattice figures, adapted discussion diagrams, checked toy calculations and real key layouts.';labels=['Module public and private keys','NTRU geometry','LLL worked example']
  block='<section class="section white"><div class="container"><div class="section-head"><div><span class="eyebrow kicker">VISUAL CONCEPTS</span><h2>'+title+'</h2></div><p>'+desc+'</p></div><div class="actions">'+''.join('<a class="button dark" href="learn'+suffix+'.html#'+anchor+'">'+label+'</a>' for anchor,label in zip(['module-keys','ntru','lll-worked'],labels))+'</div></div></section>'
  s=s.replace('</main>',mark('home',block)+'</main>');home.write_text(s)
 from build_glossary import build as build_glossary
 build_glossary()
 print('Built EN/中文 concept extensions: 11 figures/language, 4 adapted source layouts, 7 computed teaching diagrams')

if __name__=='__main__':build()
