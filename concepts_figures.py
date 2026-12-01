"""Build local bilingual figures: exact toy geometry + adapted discussion SVGs."""
from pathlib import Path
from html import escape as e
import json,re,textwrap
INK='#30213b';BLUE='#2563eb';ORANGE='#b45309';GREEN='#15803d';MUTED='#526779'

def generate(root):
 assets=root/'assets';assets.mkdir(exist_ok=True)
 sources=json.loads((root/'discussion_figures.json').read_text())
 translations={
 '生成短秘密多项式 f、g':'Short secrets f, g','计算公钥 h = g/f mod q':'Public h = g/f mod q','公开 NTRU 格：v = hu mod q':'Public lattice: v ≡ hu mod q','合法持有者':'Key holder','已知秘密短向量':'Knows short secrets','攻击者':'Attacker','面对高维短向量问题':'High-dimensional search',
 '高位部分':'High part','低位部分':'Low part','写入公钥 PK':'Stored in public PK','写入私钥 SK':'Stored in signing SK','短向量 x₁':'Short vector x₁','短向量 x₂':'Short vector x₂','相同的 H(x)':'Same H_A(x)','平行分量 μ₂₁b₁*':'Parallel μ₂₁b₁*','投影':'Projection'}
 for zh in (False,True):
  t=lambda en,cn:cn if zh else en
  suffix='.zh' if zh else ''
  def text(x,y,s,size=22,color=INK,anchor='middle',bold=False):return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}"'+(' font-weight="700"' if bold else '')+'>'+e(s)+'</text>'
  def box(x,y,w,h,title,detail='',color=BLUE):
   width=max(7,int(w/(24 if any('\u4e00'<=c<='\u9fff' for c in title) else 13)))
   lines=textwrap.wrap(title,width=width,break_long_words=False) or ['']
   out=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{color}" stroke-width="2"/>'
   first=y+36 if len(lines)==1 else y+27
   for i,label in enumerate(lines):out+=text(x+w/2,first+i*29,label,24,color,bold=True)
   if detail:out+=text(x+w/2,y+h-22,detail,20)
   return out
  def line(x1,y1,x2,y2,color=MUTED,dash=False):return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#arrow-{color[1:]})"'+(' stroke-dasharray="6 5"' if dash else '')+'/>'
  def save(name,title,body,height=420,width=1000):
   defs=''.join(f'<marker id="arrow-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="{c}"/></marker>' for c in (BLUE,ORANGE,GREEN,MUTED))
   svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc"><title id="title">{e(title)}</title><desc id="desc">{e(t("Bilingual teaching figure. Toy coordinates are computed, not a cryptographic security estimate.","双语教学图。小参数坐标由计算生成，不代表密码安全估计。"))}</desc><defs>{defs}</defs><rect width="{width}" height="{height}" fill="#f7faf5"/><g font-family="system-ui,sans-serif">{text(width/2,42,title,27,bold=True)}{body}</g></svg>'
   (assets/f'{name}{suffix}.svg').write_text(svg)
  # These four source layouts were returned as SVG text by the supplied chats.
  for name,original in sources.items():
   s=original
   if not zh:
    for cn,en in translations.items():s=s.replace(cn,en)
   s=s.replace('相同的 H(x)','相同的 H_A(x)')
   s=s.replace('width="100%"','').replace('font-size="11"','font-size="13"')
   s=s.replace('viewBox="0 0 340 220"','viewBox="0 0 390 240"') if name=='gso-projection' else s
   s=s.replace('<svg ', '<svg role="img" style="color:#30213b;background:#fff;font-family:system-ui,sans-serif" ',1)
   s=s.replace('><defs>', '><title>'+e(t('Projection decomposition','投影分解'))+'</title><defs>',1) if name=='gso-projection' else s.replace('><rect','><title>'+e(name)+'</title><rect',1)
   (assets/f'discussion-{name}{suffix}.svg').write_text(s)
  # Exact Z² lattice: the two panels contain exactly the same visible points.
  title=t('LLL changes the basis, not the points','LLL 改变的是基，不是格点')
  b=''
  for panel,basis in enumerate([[(4,1),(7,2)],[(-1,0),(0,1)]]):
   ox=110+500*panel;oy=310;unit=36
   b+=f'<g data-plot="lll-{panel}">'
   b+=text(250+500*panel,90,t('Original basis' if panel==0 else 'Reduced basis','约减前' if panel==0 else '约减后'),24,bold=True)
   for x in range(-2,9):
    for y in range(-2,5):b+=f'<circle data-u="{x}" data-v="{y}" cx="{ox+x*unit}" cy="{oy-y*unit}" r="3" fill="#a5b0a5"/>'
   for (x,y),color in zip(basis,(ORANGE,BLUE)):b+=line(ox,oy,ox+x*unit,oy-y*unit,color)
   b+=text(ox+10,oy+21,'0',17)
   b+=text(250+500*panel,425,'b₁='+str(basis[0])+'   b₂='+str(basis[1]),20)
   b+='</g>'
  b+=text(500,477,t('det = ±1 · same Z² · dimension stays 2','|det| = 1 · 同一个 Z² · 维度仍为 2'),22,GREEN,bold=True)
  save('lll-same-lattice',title,b,510)
  # NTRU scalar analogy; public column basis and a short column basis.
  title=t('Public equation, same NTRU toy lattice','公开方程，确定同一个 NTRU 教学格')
  b=text(500,78,'v ≡ 10u (mod 17) · (f,g)=(2,3)',23)
  for panel,basis in enumerate([[(1,10),(0,17)],[(2,3),(-3,4)]]):
   ox=240+500*panel;oy=450;unit=17
   b+=f'<g data-plot="ntru-{panel}">'+text(250+500*panel,120,t('Public column basis' if panel==0 else 'Short column basis','公开列基' if panel==0 else '短列基'),23,bold=True)
   for u in range(-10,11):
    for v in range(-4,19):
     if (v-10*u)%17==0:b+=f'<circle data-u="{u}" data-v="{v}" cx="{ox+u*unit}" cy="{oy-v*unit}" r="4" fill="#7f938b"/>'
   for (u,v),color in zip(basis,(BLUE,ORANGE)):b+=line(ox,oy,ox+u*unit,oy-v*unit,color)
   b+=f'<circle cx="{ox+34}" cy="{oy-51}" r="7" fill="{GREEN}"/>'+text(ox+80,oy-63,'(2,3)',20,GREEN,bold=True)
   b+=text(ox+13,oy+22,'0',17)
   b+=text(250+500*panel,560,str(basis[0])+' · '+str(basis[1]),22)
   b+='</g>'
  b+=text(500,605,t('Same points · determinant 17 · green: a shortest nonzero toy vector','格点完全相同 · 行列式 17 · 绿色：教学例子的最短非零向量'),21,GREEN)
  save('ntru-same-lattice',title,b,635)
  title=t('Module-LWE: public inputs and hidden small values','Module-LWE：公开输入与隐藏的小量')
  b=''
  for x,a,d,c in [(30,'A',t('Public matrix','公开矩阵'),BLUE),(275,'s',t('Secret, small','秘密，系数小'),ORANGE),(520,'e',t('Hidden error','隐藏误差'),ORANGE),(765,'t',t('Public result','公开结果'),BLUE)]:b+=box(x,100,205,115,a,d,c)
  for x,label in [(255,'×'),(500,'+'),(745,'=')]:b+=text(x,165,label,30,bold=True)
  b+=text(500,275,'t = As + e (mod q)',29,bold=True)+text(500,323,t('Public: (A,t) · core secret: s · full encoded keys need more fields','公开：(A,t) · 核心秘密：s · 完整编码密钥还包含其他字段'),21)
  save('module-key-flow',title,b,360)
  title=t('Related equations, different search goals','相关的方程，不同的寻找目标')
  b=''
  entries=[('Ring-LWE','t = a·s + e',t('Polynomials with error','带误差的多项式关系')),('Module-LWE','t = A·s + e',t('Matrix of polynomials; recover or distinguish','多项式矩阵；恢复秘密或区分')),('Module-SIS','A·z = 0, z ≠ 0',t('Find a short relation','寻找短关系')),('NTRU','h·f − g = 0',t('Find suitable short secrets','寻找合适的短秘密'))]
  for i,(name,formula,detail) in enumerate(entries):
   y=85+i*105;b+=box(30,y,240,85,name,color=BLUE)+box(300,y,315,85,formula,color=ORANGE)+box(645,y,325,85,detail,color=GREEN)
  b+=text(500,543,t('All relations are in the specified ring modulo q; not identical assumptions','均在指定环中模 q 运算，但困难性假设不能画等号'),21)
  save('problem-families',title,b,575)
  title=t('Multiplication by x: shift and change the wrapped sign','乘以 x：移动系数，并改变绕回项符号')
  b=''
  for row,(label,values) in enumerate([('f',[1,-1,2,3]),('x·f',[-3,1,-1,2]),('x⁴·f',[-1,1,-2,-3])]):
   y=105+row*135;b+=text(95,y+42,label,25,bold=True)
   for j,value in enumerate(values):b+=box(190+j*160,y,135,85,str(value),color=ORANGE if j==0 and row==1 else BLUE)
  b+=text(500,520,'R = Z[x]/(x⁴+1) · x⁴ = −1 · ||f||² = 15',24,GREEN,bold=True)
  save('negacyclic-shift',title,b,555)
  title=t('As is a lattice point; s describes its coefficients','As 是格点，s 是产生它的系数')
  b=''
  ox,oy,unit=150,340,65
  for x in range(0,8):
   for y in range(0,5):b+=f'<circle cx="{ox+x*unit}" cy="{oy-y*unit}" r="4" fill="#93a49a"/>'
  px,py=ox+4*unit,oy-2*unit;tx,ty=px+38,py-32
  b+=f'<circle cx="{px}" cy="{py}" r="8" fill="{BLUE}"/><circle cx="{tx}" cy="{ty}" r="8" fill="{ORANGE}"/>'+line(px,py,tx,ty,ORANGE)
  b+=text(px-20,py+33,'As',24,BLUE)+text(tx+35,ty-8,'t',24,ORANGE)+text(tx+22,py+7,'e',22,ORANGE)
  b+=box(660,110,300,100,t('s: hidden coefficients','s：隐藏系数'),t('Not the plotted point itself','不是图上的格点本身'),GREEN)
  b+=text(500,420,t('Local geometric analogy: t = As + e; not a concrete LWE attack embedding','局部几何类比：t = As + e；不是具体 LWE 攻击嵌入'),22)
  save('lwe-geometry',title,b,455)
  title=t('ML-KEM-768: what is actually encoded?','ML-KEM-768：实际编码了什么？')
  b=text(500,93,'ek = Encode₁₂(t̂) || ρ = 1184 B',26,BLUE,bold=True)
  for x,w,a,d in [(60,650,'t̂','1152 B'),(730,210,'ρ','32 B')]:b+=box(x,115,w,95,a,d,BLUE)
  b+=text(500,270,'dk = Encode₁₂(ŝ) || ek || H(ek) || z = 2400 B',24,ORANGE,bold=True)
  for x,w,a,d,c in [(60,250,'ŝ','1152 B',ORANGE),(325,250,'ek','1184 B',BLUE),(590,170,'H(ek)','32 B',BLUE),(775,165,'z','32 B',ORANGE)]:b+=box(x,295,w,95,a,d,c)
  b+=text(500,450,t('Schematic widths · public matrix regenerated from ρ · e not retained in dk','宽度为示意 · 从 ρ 重建公开矩阵 · dk 不保留 e'),21)
  save('ml-kem-key-layout',title,b,485)
