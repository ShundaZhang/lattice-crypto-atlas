"""Bilingual content parity, navigation and progressive enhancement checks."""
from pathlib import Path
from html.parser import HTMLParser
from glossary_data import TERMS,SYMBOLS
import re,hashlib,subprocess
ROOT=Path(__file__).resolve().parent
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.rows=[];self.links=[];self.scripts=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='tr' and 'data-glossary-row' in a:self.rows.append(a)
  if tag=='a':self.links.append(a)
  if tag=='script':self.scripts.append(a.get('src'))
for path in ROOT.glob('*.html'):
 s=path.read_text();p=Page(s);suffix='.zh' if '.zh.' in path.name else ''
 link=[a for a in p.links if a.get('href')==f'glossary{suffix}.html' and 'data-atlas-lang' not in a]
 assert len(link)==1,(path,len(link))
 if path.name.startswith('glossary'):
  assert len(p.rows)==len(TERMS)==43
  assert len({r['id'] for r in p.rows})==43
  for r,term in zip(p.rows,TERMS):
   for word in term[:5]:assert word in r['data-search']
  assert s.count('<th scope="row">')==len(SYMBOLS)==9
  assert 'glossary.js?v=' in s and 'glossary.css?v=' in s
  assert link[0].get('aria-current')=='page'
  assert sum(a.get('aria-current')=='page' and 'data-atlas-lang' not in a for a in p.links)==1
  assert re.search('class="glossary-search" hidden',s)
  assert all(x not in s for x in ('/Users/','/var/folders/','chatgpt-conversation://'))
  print(f'PASS {path.name}: 43 searchable bilingual terms, 9 symbols, active navigation')
def hashes():
 return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.html')}
before=hashes();subprocess.run(['python3','-B','build_concepts.py'],cwd=ROOT,check=True);assert before==hashes(),'Non-idempotent build'
print('PASS all 10 page glossary links and deterministic combined rebuild')
