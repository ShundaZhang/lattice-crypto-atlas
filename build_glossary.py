"""Generate the bilingual reference and keep its navigation available site-wide."""
from pathlib import Path
from hashlib import sha256
from html import escape as h
import re
from glossary_data import TERMS, SYMBOLS
ROOT=Path(__file__).resolve().parent

def marker(name,body):
 return f'<!-- GLOSSARY:{name}:START -->{body}<!-- GLOSSARY:{name}:END -->'

def clean(s):
 return re.sub(r'<!-- GLOSSARY:([\w-]+):START -->.*?<!-- GLOSSARY:\1:END -->','',s,flags=re.S)

def url(target,suffix):
 page,anchor=target.split('#');return page+suffix+'.html#'+anchor

def term_id(i):return f'term-{i:02}'

def build():
 for zh in (False,True):
  suffix='.zh' if zh else ''
  label='缩写词汇表' if zh else 'Glossary'
  nav=marker('nav',f'<a href="glossary{suffix}.html">{label}</a>')
  for name in ('index','learn','lab','standards'):
   path=ROOT/f'{name}{suffix}.html';s=clean(path.read_text())
   s=s.replace('<a class="nav-source"',nav+'<a class="nav-source"',1);path.write_text(s)
  shell=(ROOT/f'index{suffix}.html').read_text().split('<main id="main">')[0]
  title='缩写与符号' if zh else 'Abbreviations and notation'
  desc='读论文、标准和代码时，随手查英文全称、中文含义和对应章节。' if zh else 'A quick reference for papers, standards and code: expansions, Chinese meanings and links back to the lessons.'
  shell=re.sub(r'<title>.*?</title>',f'<title>{title} · Lattice Crypto Atlas</title>',shell,flags=re.S)
  shell=re.sub(r'<meta content="[^"]*" name="description"/>',f'<meta content="{desc}" name="description"/>',shell)
  shell=shell.replace(f'data-atlas-lang="en" href="index.html"','data-atlas-lang="en" href="glossary.html"').replace('data-atlas-lang="zh" href="index.zh.html"','data-atlas-lang="zh" href="glossary.zh.html"')
  def active(m):
   s=m[0].replace(' aria-current="page"','');return s.replace(f'<a href="glossary{suffix}.html">',f'<a aria-current="page" href="glossary{suffix}.html">')
  shell=re.sub(r'<nav[^>]*class="site-nav".*?</nav>',active,shell,flags=re.S)
  csshash=sha256((ROOT/'glossary.css').read_bytes()).hexdigest()[:12]
  jshash=sha256((ROOT/'glossary.js').read_bytes()).hexdigest()[:12]
  shell=shell.replace('</head>',f'<link rel="stylesheet" href="glossary.css?v={csshash}"><script defer src="glossary.js?v={jshash}"></script></head>')
  T=lambda en,cn:cn if zh else en
  rows=[]
  for i,(abbr,en,cn,note,notezh,target) in enumerate(TERMS,1):
   cells=[f'<strong>{h(abbr)}</strong>',f'<span lang="en">{h(en)}</span><span class="glossary-meaning" lang="zh">{h(cn)}</span>',h(notezh if zh else note)+f' <a href="{url(target,suffix)}">'+T('Read the lesson ↗','查看章节 ↗')+'</a>']
   labels=[T('Abbreviation / name','缩写 / 名称'),T('English expansion / Chinese meaning','英文全称 / 中文含义'),T('In this site','本站语境')]
   rows.append(f'<tr data-glossary-row id="{term_id(i)}" data-search="{h(" ".join((abbr,en,cn,note,notezh)),quote=True)}">'+''.join(f'<td data-label="{label}">{cell}</td>' for cell,label in zip(cells,labels))+'</tr>')
  symbols=''.join('<tr><th scope="row"><code>'+h(s)+'</code></th><td>'+h(cn if zh else en)+'</td></tr>' for s,en,cn in SYMBOLS)
  sources=[('FIPS 203 / ML-KEM','https://csrc.nist.gov/pubs/fips/203/final'),('FIPS 204 / ML-DSA','https://csrc.nist.gov/pubs/fips/204/final'),('Falcon','https://falcon-sign.info/'),('fplll / LLL, BKZ, GSO','https://fplll.github.io/fplll/'),('Microsoft SEAL / FHE','https://github.com/microsoft/SEAL'),('LWE — Regev','https://cims.nyu.edu/~regev/papers/lwesurvey.pdf')]
  body=f'''<main id="main"><section class="page-hero"><div class="container"><span class="eyebrow">REFERENCE / QUICK LOOKUP</span><h1>{title}</h1><p>{desc}</p><div class="page-jumps"><a href="#abbreviations">{T('Abbreviations','缩写词汇')}</a><a href="#notation">{T('Notation','数学符号')}</a><a href="#reference-sources">{T('Primary sources','原始资料')}</a></div></div></section>
<section class="section white" id="abbreviations"><div class="container glossary-container"><div class="section-head"><div><span class="eyebrow kicker">01 / ABBREVIATIONS</span><h2>{T('From LLL to ML-KEM','从 LLL 到 ML-KEM')}</h2></div><p>{T('Names, problems, interfaces and implementation terms. This is a reading aid, not a standardization-status tracker.','算法名、数学问题、接口与实现术语。这是阅读辅助表，不是标准化状态跟踪表。')}</p></div>
<div class="glossary-search" hidden><label for="glossary-query">{T('Find an abbreviation or concept','搜索缩写或概念')}</label><input id="glossary-query" type="search" placeholder="{T('Try LWE, public key, 格基…','试试 LWE、公钥、格基…')}" autocomplete="off" aria-controls="glossary-body"><p id="glossary-count" role="status" aria-live="polite" data-total="{len(TERMS)}" data-template="{T('{shown} of {total} entries','共 {total} 项，显示 {shown} 项')}">{len(TERMS)} {T('entries','项')}</p></div>
<div class="glossary-table-wrap"><table class="glossary-table"><caption>{T('Bilingual abbreviation reference','中英文缩写对照表')}</caption><thead><tr><th scope="col">{T('Abbreviation / name','缩写 / 名称')}</th><th scope="col">{T('English expansion / Chinese meaning','英文全称 / 中文含义')}</th><th scope="col">{T('Meaning in context','语境与提示')}</th></tr></thead><tbody id="glossary-body">{''.join(rows)}</tbody></table></div><p id="glossary-empty" hidden>{T('No matching entry. Try a shorter term or an English abbreviation.','未找到匹配项，请试试更短的关键词或英文缩写。')}</p>
<aside class="callout"><strong>{T('A name is not always an acronym','不是每个名称都有可靠的“缩写展开”')}</strong><p>{T('NTRU is kept as the algorithm-family name; FN-DSA is identified as the Falcon-derived signature name. Do not infer a definition from an invented expansion. ML in ML-KEM / ML-DSA means module lattice, not machine learning.','NTRU 按算法家族名称列出；FN-DSA 标明为源自 Falcon 的签名名称，不编造全称。ML-KEM / ML-DSA 中的 ML 指 Module Lattice，不是机器学习。')}</p></aside></div></section>
<section class="section" id="notation"><div class="container glossary-container"><div class="section-head"><div><span class="eyebrow kicker">02 / NOTATION</span><h2>{T('Symbols are not abbreviations','符号不是缩写')}</h2></div><p>{T('These conventions follow this guide. Papers can reuse a letter differently; check the local definition, dimensions and modulus.','以下是本站导读的常用记号。同一个字母在不同论文中可能另有含义，请核对局部定义、维数和模数。')}</p></div><div class="glossary-table-wrap"><table class="notation-table"><caption>{T('Common notation in the lessons','导读中的常见数学符号')}</caption><thead><tr><th scope="col">{T('Symbol','符号')}</th><th scope="col">{T('Meaning','含义')}</th></tr></thead><tbody>{symbols}</tbody></table></div></div></section>
<section class="section white" id="reference-sources"><div class="container glossary-container"><span class="eyebrow kicker">03 / PRIMARY SOURCES</span><h2>{T('Check names against their sources','名称与术语核对')}</h2><ul class="glossary-sources">{''.join(f'<li><a href="{link}" target="_blank" rel="noopener noreferrer">{h(label)} ↗</a></li>' for label,link in sources)}</ul><p>{T('Reference reviewed · 1 December 2026. This glossary does not establish algorithm security or certification status.','词汇表核对 · 2026 年 12 月 1 日。本表不构成算法安全性或认证状态的声明。')}</p></div></section></main>
<footer class="footer"><div class="container footer-inner"><strong>Λ / LATTICE CRYPTO ATLAS</strong><a href="learn{suffix}.html">{T('Back to the knowledge guide ↗','返回知识导读 ↗')}</a></div></footer></body></html>'''
  (ROOT/f'glossary{suffix}.html').write_text(shell+body)
 print(f'Built EN/中文 glossary: {len(TERMS)} terms, {len(SYMBOLS)} notation entries; navigation on all 10 pages')

if __name__=='__main__':build()
