from drawing import U,L,P
from display import block,recut,lastcuts
from generated import paths
from repairs import repair
from modifications import sculpt,story,marquee,west,puff
import pathops as po,math,unicodedata as ud,string,sys,hashlib,io,json
from fontTools.svgLib.path import parse_path
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL
from pathlib import Path
from fontTools.pens.basePen import BasePen
styles=[
('Neraida Parade',.78,62,.52,1,0,30),
('Tremoula Jelly',1.22,126,1,1,0,34),
('Rima Topsy',.76,88,.78,1,2,41),
('Matinee Kefi',1.26,180,.82,0,0,24),
('Outpost Pindos',.93,146,.66,0,3,29),
('Pitsilia Club',1.64,248,1,1,0,16),
('Kerasaki Dot',1.06,56,1,1,2,42),
('Daphne Ribbon',.84,93,.39,0,4,36),
('Lemonaki Soft',1,86,1,1,0,37),
('Tram Glyfada',.665,89,.94,0,0,36),('Stili Press',1.31,226,.76,0,0,19),('Plaka Massive',1.45,239,.86,0,0,23)]
def clean(p):
 p.convertConicsToQuads(.45);return po.simplify(p,clockwise=True)
def join(*ps):
 p=po.Path()
 for q in ps:p.addPath(clean(q))
 return clean(p)
def trans(p,x=0,y=0,s=1,k=None):return p.transform(s,0,0,k if k!=None else s,x,y)
def raw(d):
 z=po.Path();parse_path(d,z.getPen());return z
def line(p,v,rounding=True):
 p.stroke(v,po.LineCap.ROUND_CAP if rounding else po.LineCap.BUTT_CAP,po.LineJoin.ROUND_JOIN if rounding else po.LineJoin.BEVEL_JOIN,3);return clean(p)
def disk(x,y,r):return clean(raw(f'M{x-r} {y} q0 {r} {r} {r}t{r} {-r}t{-r} {-r}t{-r} {r}Z'))
def fit(p,w,h,x=0,y=0):
 a,b,c,d=p.bounds
 return trans(p,x-a*w/(c-a),y-b*h/(d-b),w/(c-a),h/(d-b))
class Wig(BasePen):
 def __init__(self,phase):
  super().__init__(None);self.shape=po.Path();self.dest=self.shape.getPen();self.phase=phase
 def warp(self,x,y):
  if i==1:return (x+29*math.sin(y*.014+self.phase),y+22*math.sin(x*.019+self.phase))
  if i==2:return (x+23*math.sin(y*.007+self.phase)+.00021*(y-330)**2,y+26*math.sin(x*.009+self.phase))
  if i==5:return (x+17*math.sin(y*.012+self.phase),y+18*math.sin(x*.012+self.phase))
  return x,y
 def _moveTo(self,pt):self.prev=pt;self.dest.moveTo(self.warp(*pt))
 def _lineTo(self,pt):
  a,b=self.prev;c,d=pt;n=max(1,math.ceil(math.hypot(c-a,d-b)/58))
  for j in range(n):
   x=a+(c-a)*j/n;y=b+(d-b)*j/n;dx=(c-a)/n;dy=(d-b)/n
   l=self.warp(x,y);r=self.warp(x+dx,y+dy);h=self.warp(x+dx*.5,y+dy*.5)
   self.dest.qCurveTo(tuple(2*h[k]-(l[k]+r[k])*.5 for k in (0,1)),r)
  self.prev=pt
 def _curveToOne(self,a,b,c):self.dest.curveTo(self.warp(*a),self.warp(*b),self.warp(*c));self.prev=c
 def _closePath(self):self.dest.closePath()
 def _endPath(self):self.dest.endPath()
def letter(ch,d):
 p=raw(d);phase=ord(ch)*1.8
 main=ch in U or ch in L or ch.isdigit()
 wt=weight if main else min(82,weight)
 if i>=10 and ch in "ΒBβδeξωθ8φ69":wt*=.77
 if i==3 and ch in 'βδB8ξ6θ9ωe':wt*=.85
 if i==5 and ch in 'AΑΦφξβΜM4ωδ8Bθe69':wt*=.77
 if ch in 'ΘθΦΨΞξΩωβδζεμ' or ch in 'B8e':wt*=.85
 if ch in '.,:;··;!iȷjı…' and not rounding:
  d=d.replace('V682','V758').replace('V8','V76').replace('V12','V77').replace('V373','V440').replace('V294','V365').replace('V5 ','V75 ')
  if ch=='…':d=d.replace('V5','V76')
  p=raw(d)
 if main and i in (1,2):
  g=Wig(phase);p.draw(g);p=g.shape
 if main and i in (3,5,2):
  ht=1+math.sin(phase)*.078;lean=math.sin(phase+2)*.10+(.11 if i==3 else 0)
  p=p.transform(1,0,lean,ht,0,12*math.cos(phase))
 ends=[]
 for part in p.contours:
  seg=list(part.segments)
  if seg[-1][0]!='closePath':
   pts=[q[-1] for cmd,q in seg if q]
   if len(pts)>1:
    for (x,y),(xx,yy) in ((pts[0],pts[1]),(pts[-1],pts[-2])):
     if abs(y-yy)>abs(x-xx)*.62 and abs(y-yy)>22:ends.append((x,y))
 if ch in 'iȷj.' and not rounding:p=raw(d.replace('V682','V758'))
 sx=width if main else max(.88,width);sy=contrast if main else .93
 z=line(p.transform(sx,0,0,1/sy),wt,rounding or not main).transform(1,0,0,sy)
 if ch=='Ξ' and i not in (7,10,11):
  z=line(p.transform(sx,0,0,1/sy),weight*1.04,rounding).transform(1,0,0,sy)
 if i==0 and main:
  for x,y in {'M':[(-75,590),(563,75)],'Μ':[(-75,590),(563,75)],'ρ':[(0,-163)],'φ':[(96,-157)],'F':[(-56,80)],'κ':[(368,423)],'ε':[(298,361)],'ι':[(180,104)],'ν':[(279,442)],'λ':[(0,653)],'a':[(449,29)],'α':[(449,29)],'y':[(36,-95)],'f':[(239,604)],'T':[(0,589)],'Τ':[(0,589)]}.get(ch,[]):z=join(z,disk(x*sx,y,38))
 if i==7 and ch in 'αμι':
  if ch=='α':z=join(line(raw(L['ο']).transform(sx,0,0,1/sy),wt,False).transform(1,0,0,sy),raw('M239 475H332Q287 46 374 0C232 -17 230 104 239 475Z'))
  if ch=='μ':z=join(line(raw("M0 -195V475 M0 242C0 -65 303 -73 303 242").transform(sx,0,0,1/sy),wt,False).transform(1,0,0,sy),raw('M213 475H306V131Q306 14 373 0C247 -12 213 19 213 136Z'))
  if ch=='ι':z=raw('M0 475H93V129Q93 16 168 5C42 -18 0 17 0 124Z')
 if main and serif and ch not in 'OoΟοΘθ0':
  for x,y in ends:
   if not (abs(y)<30 or 445<=y<=505 or 660<=y<=720):continue
   if ch in 'yijγιςζξδλυ0123456789' and serif in (3,4):continue
   if i==7:
    # Paired feet on straight stems only.
    if ch not in 'BDEFGHIKLMNPRTUYΒΕΗΙΚΜΝΡΤΥΓΠΨΦbdfhkmnpruκηπ':continue
    if ch in 'ηπ' and (x!=67 or y!=0):continue
    if ch in 'κKΚk' and x!=0:continue
    if ch in 'R' and x!=0:continue
   x*=sx
   if serif==2:z=join(z,disk(x,y,wt*(.84 if i==6 else .76)))
   if serif==1:
    w=wt*1.04
    z=join(z,raw(f'M{x-w} {y}l{w} 42l{w} -42l{-w} -42Z'))
   if serif in (3,4):
    a=1 if y<=55 else -1;w=wt*.98
    if serif==3:
     if ch not in 'ABDEFHIKLMNPRTUVWXZYΓΑΙΚΡΝΜΗΤΕΥΛΧbdfhklmnpruκμπ':continue
     z=join(z,raw(f'M{x-w} {y-24*a}q{w} {23*a} {w*2} 0v{84*a}h{-2*w}Z'))
    else:z=join(z,raw(f'M{x-w} {y-8*a}h{w*2}v{17*a}q{-w*.5} 0 {-w*.57} {60*a}h{-w*.86}q{-w*.07} {-60*a} {-w*.57} {-60*a}Z'))
 if i==4 and ch in 'FΕELΓ':
  z=join(z,raw('M-97 322L0 380L97 322L0 264Z'))
 if i==4 and ch in 'Λ':
  for x in [98,283]:z=join(z,trans(raw('M-97 322L0 374L97 322L0 270Z'),x))
 if i==0 and ch in 'ΚKΡPFRΑAΤT':
  a,b,c,e=z.bounds;z=join(z,disk(c-32,e-18,39)) if ch in 'FTΤ' else z
 if i==6 and ch in 'ij':z=join(z,disk(15*sx if ch=='i' else 132*sx,679,57))
 if i in (3,5) and main:
  a,b,c,e=z.bounds
  z=z.transform(1,0,0,1,0,0)
 if main:
  alt=block(ch,i==11) if i>=10 else puff(ch) if i==5 else west(ch) if i==4 else marquee(ch) if i==3 else sculpt(i,ch)
  alt=repair(i,ch) or alt
  if i==11:alt=recut(ch) or alt
  alt=lastcuts(i,ch,weight) or alt
  if i==5 and ch in 'AΑ':alt='M26 217L178 594C236 755 448 744 518 577L669 215C743 16 514 -54 440 65L403 128H267L223 58C116 -79 -52 27 26 217Z M270 326C258 200 431 215 396 347C370 458 296 467 270 326Z'
  if i==5 and ch=='ε':alt='M554 378C496 536 73 556 72 355Q74 289 126 261C-76 169 -8 3 264 0Q585 -7 564 116C541 220 234 76 251 158C262 211 422 150 429 252C435 364 251 281 274 352C291 397 575 251 554 378Z'
  if i==5 and ch in 'ij':
   dot=disk(156,626,91);body=raw('M47 340C28 488 291 517 279 321L265 117C258 -54 0 -12 32 156Z' if ch=='i' else 'M47 343C27 499 292 495 279 321L270 61C283 -298 -152 -197 -53 -13C19 7 61 -55 47 343Z')
   z=join(dot,body);alt=True
  elif alt:z=clean(raw(alt))
  if ch in paths.get(i,{}):
   v=clean(raw(paths[i][ch]));a,b,c,e=z.bounds
   if i>=10:w=(c-a) if ch not in '23689' else 459 if i==10 else 815
   elif i==5:w={'ι':339,'ρ':600,'β':580,'χ':605,'h':645,'b':598,'r':496,'π':705,'α':647,'ν':601,'σ':636,'δ':602}.get(ch,640 if ch.isdigit() else 587)
   else:w={'μ':629,'ι':203,'λ':488,'ε':397,'ζ':418,'τ':441,'ρ':414,'Τ':603,'T':603}.get(ch,469 if ch.isdigit() else 451)
   if i==10:
    w={'C':451,'G':466,'Q':476,'R':469,'S':448,'t':340,'e':413,'g':422,'a':423,'s':421}.get(ch,w)
    edge=po.Path();edge.addPath(v);edge=line(edge,4.7)
    v=clean(po.op(v,edge,po.PathOp.DIFFERENCE))
   if i==11:w={'Φ':949,'Ψ':930,'C':860,'G':869,'Q':889,'R':877,'S':858,'t':621,'e':724,'g':733,'a':732,'s':724}.get(ch,w)
   z=fit(v,w,e-b);alt=True

  a,b,c,e=z.bounds
  # Fit consistent baseline and cap band, retain natural descenders
  low=-189 if ch in 'gjpqyβγζημξρςφχψ' else -56 if ch=='Q' else -20 if ch=='Φ' else 0
  top=703 if ch in U or ch.isdigit() or ch in 'bdfhijkltβδζθλξ' else 505
  if ch in 'φψ':top=564
  if ch=='f' and i==8 and d.startswith('M-61'):low=-183
  if ch=='t':top=626
  if ch in 'OoCΘΟο0σ':low-=8;top+=7
  if i in (3,5,2):top+=25*math.sin(phase);low+=17*math.cos(phase)
  if i==0:
   if top>670:top=806 if ch in U else 768
   elif top==505 or top==512:top=428 if ch not in 'οo' else 433
   if ch in 'φψ':top=437
   if ch in 'ij':top=670
   if ch=='t':top=562
   if ch in 'αaρκ':z=fit(z,(c-a)*.91,e-b,a,b);c=a+(c-a)*.91
   if low< -100:low=-236
   if ch in 'ΜMΑARTΤΚK':low=-42
   if ch in 'F':low=-25
  if i==5 and not alt:
   q=po.Path();q.addPath(z)
   z=join(z,line(q,46 if ch not in 'ΒBθ8e6φωβ9&' else 17))
   a,b,c,e=z.bounds
  if i>=10:
   if not alt:
    z=fit(z,(c-a)*(.64 if i==10 else 1.07),e-b);a,b,c,e=z.bounds
   elif i==11 and not recut(ch) and c-a<660 and ch not in 'IΙ23689t':z=fit(z,(c-a)*1.78,e-b);a,b,c,e=z.bounds
   if top==505:top=547
   if low== -189:low=-145
  z=fit(z,(c-a)*(.84 if i==4 else .8 if i==5 and not alt else 1),top-low,0,low)
  if i==10 and ch=='Φ':
   z=raw('M225 -20V52H137Q0 52 0 202V481Q0 631 137 631H225V703H388V631H476Q613 631 613 481V202Q613 52 476 52H388V-20Z M225 202V481H197Q138 481 138 418V265Q138 202 197 202Z M388 202H416Q475 202 475 265V418Q475 481 416 481H388Z')
  if ch=='Θ' and (i in (1,4,9) or (i==8 and weight>=66)):
   x0,y0,x1,y1=z.bounds
   z=join(z,line(raw(f'M{.14*x1} {(y0+y1)/2}H{.86*x1}'),min(weight*.65,83),True))
  if ch=='γ':
   from generated import gammastudies
   key=[0,7,6,8,9,7,2,1,2 if weight<66 else 4 if weight>100 else 3,3,10,11][i]
   z=fit(clean(raw(gammastudies[key])),[362,531,398,536,443,638,433,387,435,340,468,750][i],top+210,0,-210)
   adjust=[8,-9,10,26,28,40,22,15,20 if weight<66 else 2,19,23,36][i]
   q=po.Path();q.addPath(z)
   z=po.op(z,line(q,abs(adjust)),po.PathOp.UNION if adjust>0 else po.PathOp.DIFFERENCE)
   large=po.Path()
   for loop in clean(z).contours:
    if abs(loop.area)>1:large.addPath(loop)
   z=fit(clean(large),[362,531,398,536,443,638,433,387,435,340,468,750][i],top+210,0,-210)
  if i==0 and ch=='F':
   z=po.simplify(z,clockwise=True)
   remaining=[part for part in z.contours if abs(part.area)>750]
   z=po.Path()
   for part1 in remaining:z.addPath(part1)
 return clean(z)
def center(z):
 a,b,c,d=z.bounds;return trans(z,-(a+c)/2)
def part(d):return line(raw(d),min(85 if i in (3,5,10,11) else 56,weight*.8),True)
def extra(g):
 g['¡']=g['!'].transform(1,0,0,-1,0,521);g['¿']=g['?'].transform(1,0,0,-1,0,521)
 for k,c in zip('ªº','ao'):g[k]=trans(g[c],0,385,.6)
 for k,c in zip('©®','CR'):g[k]=join(fit(g[c],250,352,-125,170),fit(g['O'],680,698,-340,0))
 g['™']=join(fit(g['T'],211,268,0,426),fit(g['M'],236,268,245,426))
 for k,c,h in [('Æ','A',701),('æ','a',502),('Œ','O',700),('œ','o',505)]:
  a=fit(g[c],339,h);b=fit(g['E' if k.isupper() else 'e'],323,h,297,0);g[k]=join(a,b)
 for k,c in zip('ØøŁłÐĐđĦħÞþ','OoLlDDdHhPp'):
  z=g[c];a,b,e,t=z.bounds
  if k in 'Þþ':g[k]=join(fit(z,e-a,506,0,100),part('M30 0V700'))
  elif k in 'Øø':g[k]=join(z,part(f'M{a} -20L{e} {t+20}'))
  else:g[k]=join(z,part(f'M{a-60} 306l{(e-a)*.64+80} {105 if k in "Łł" else 0}'))
 shapes={'´':'M-20 0L42 106','`':'M20 0L-42 106','ˆ':'M-75 0L0 77L75 0','ˇ':'M-75 77L0 0L75 77','ˆ':'M-75 0L0 77L75 0','¯':'M-77 0H77','˜':'M-90 8C-35 111 42 -35 90 43','˘':'M-80 69Q0 -61 80 69','¸':'M0 0L-47 -50Q51 -44 20 -115Q0 -140 -58 -132','˛':'M0 0Q-123 -133 0 -117','˝':'M-72 0L-20 95 M33 0L85 95'}
 accents={c:part(s) for c,s in shapes.items()};accents['˙']=disk(0,0,44);accents['¨']=join(disk(-82,0,41),disk(82,0,41));accents['˚']=line(oval(63),37,True)
 accents['΄']=accents['´'];accents['΅']=join(trans(accents['´'],0,-47),disk(-117,0,38),disk(117,0,38))
 for k,z in accents.items():g[k]=trans(z,0,715 if k not in '¸˛' else 0)
 for k,mark in zip('̧̨̦̀́̂̃̄̆̇̈̊̋̌','`´ˆ˜¯˘˙¨˚˝ˇ‚¸˛'):
  g[k]=trans(g[mark],-180,0)
 g['•']=disk(0,294,89)
 g['ð']=join(g['δ'],part('M96 528L300 688'))
 for ch in sorted(codes):
  if ch in g:continue
  j=ud.normalize('NFD',ch)
  if len(j)==1:continue
  base=j[0]
  if base=='i':base='ı'
  if base=='j':base='ȷ'
  z=g[base];a,b,c,h=z.bounds
  mk=j[1];adj=''.join(j[1:])
  mark=accents['΅'] if len(adj)>1 else g[mk]
  l,u,r,v=mark.bounds
  x=(a+c)/2-(l+r)/2;y=h+58-u
  if mk in '̧̨̦':
   x+=.19*(c-a) if mk=='̨' else 0;y=b-v+(10 if mk!='̦' else -34)
  if base in 'ΑΕΗΙΟΥΩ' and mk=='́':x=a-r-26;y=h-v
  if ch=='Ά':x+=(c-a)*.16
  if ch=='ģ':mark=part('M16 0L-22 -83');x=(a+c)*.5;y=h+150
  if ch in 'ĽľŤď':mark=part('M0 0L26 99');x=c+65;y=h-103
  g[ch]=join(z,trans(mark,x,y))
def oval(r):return raw(f'M{-r} 0 q0 {r} {r} {r}t{r} {-r}t{-r} {-r}t{-r} {r}Z')
latin=set(' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\xa0¡¢£¥§¨©ª«®¯°´¶·¸º»¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿĀāĂăĄąĆćĊċČčĎďĐđĒēĖėĘęĚěĞğĠġĢģĦħĪīĮįİıĶķĹĺĻļĽľŁłŃńŅņŇňŐőŒœŔŕŘřŚśŞşŠšŤťŪūŮůŰűŲųŴŵŶŷŸŹźŻżŽžȘșȚțȷˆˇ˘˙˚˛˜˝̧̨̦̀́̂̃̄̆̇̈̊̋̌ẀẁẂẃẄẅẞỲỳ–—‘’‚“”„•…‹›€™−')
greek=set(chr(o) for o in [894,900,901,902,903,904,905,906,908,910,911,912,*range(913,930),*range(931,975)])
codes=latin|greek|set(string.printable[:-6])|set('΄΅₹')
def build(num,style):
 global i,width,weight,contrast,rounding,serif,pad
 i=num;family,width,weight,contrast,rounding,serif,pad=styles[i]
 italic=style=='Italic'
 if style=='Light':weight*=.65
 if style=='Bold':weight*=1.33
 slash=.2 if italic else 0
 masters={**U,**L,**P}
 # Parallel cap bars, curved shoulder and an open diagonal foot.
 masters['₹']='M0 686H460 M0 523H460 M90 686C403 686 412 327 100 327H35L367 0'
 masters['β']='M0 -200V493C0 794 325 747 315 536Q311 373 0 358C445 378 409 -81 0 21'
 if italic:
  masters.update({'a':L['o']+' M336 478V82Q336 -19 403 4','f':'M-61 -183Q65 -188 65 -52V550Q65 743 244 696 M0 456H208','κ':'M0 475V0 M307 475L0 193 M119 295Q272 -53 371 19','l':'M42 706V110Q42 -35 155 17'})
 if i==0:
  story(masters)
  # Normalise the bowl before fitting the full ascender, keeping the
  # downstroke at the same width as the straight strokes on n and p.
  for c in 'bdhk':
   masters[c]=masters[c].replace('V707','V894')
  masters['δ']=masters['δ'].replace('78 627Q60 709 301 695','78 780Q60 891 301 886')
  masters['i']=masters['i'].replace('639V690','706V757')
  masters['j']='M130 449V-72Q120 -260 0 -151 M130 639V690'
 if i==7:
  masters.update({'α':'M330 472C286 235 299 -4 407 0 M310 272C301 561 0 575 0 231C0 -65 269 -74 308 176','η':'M-9 451Q67 501 67 358V0 M67 230C67 576 376 549 376 282V-196','μ':'M0 -197V474 M0 210C0 -80 314 -88 314 218 M314 474V123Q314 4 392 0','ι':'M0 477V124Q0 -30 128 11'})
 g={c:letter(c,d) for c,d in masters.items()}
 extra(g);missing=codes-g.keys()-set(' \xa0');assert not missing,missing
 glyphs={};metrics={};mapping={};pathmap={}
 def put(n,q,adv):
  pp=TTGlyphPen(None)
  if q is not None:clean(q).draw(Cu2QuPen(pp,.65))
  z=pp.glyph();z.recalcBounds(None)
  glyphs[n]=z;metrics[n]=(int(adv),getattr(z,'xMin',0));pathmap[n]=q
 put('.notdef',line(raw('M42 20V680H434V20Z'),46,True),477)
 for c in sorted(codes):
  n=UV2AGL.get(ord(c),'uni%04X'%ord(c));mapping[ord(c)]=n
  if c in ' \xa0':put(n,None,235 if i==0 else 280);continue
  q=g[c];l,b,r,u=q.bounds
  if ud.combining(c):put(n,q,0);continue
  gap=pad+(8 if c in 'ilιΙI' else -6 if c in 'ΟΘCΟοOοoe' else 0)
  if i==0 and c in "ιil":gap=31
  adv=math.ceil(r-l+2*gap)
  if c.isdigit():adv=math.ceil(max(g[j].bounds[2]-g[j].bounds[0] for j in string.digits)+2*pad)
  q=q.transform(1,0,slash,1,(adv-l-r)/2,0)
  put(n,q,adv)
 fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(list(glyphs));fb.setupCharacterMap(mapping);fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(metrics)
 fb.setupHorizontalHeader(ascent=1040,descent=-320)
 ps=family.replace(' ','')+'-'+style
 bold=style=='Bold';islight=style=='Light';sn=style if not islight else 'Regular'
 fb.setupNameTable(dict(familyName=family+(' Light' if islight else ''),styleName=sn,typographicFamily=family,typographicSubfamily=style,fullName=family+' '+style,psName=ps,uniqueFontIdentifier='1.125;NGCS;'+ps,version='Version 1.125',manufacturer='Next Gen Creative Systems',designer='Next Gen Creative Systems',copyright=Path('OFL.txt').read_text().splitlines()[0],licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1.',licenseInfoURL='https://openfontlicense.org',vendorURL='https://wearenextgen.io/'))
 fb.setupOS2(sTypoAscender=1040,sTypoDescender=-320,sTypoLineGap=0,usWinAscent=1080,usWinDescent=340,sxHeight=505,sCapHeight=703,usWeightClass=700 if bold else 300 if islight else 400,fsSelection=128+(1 if italic else 32 if bold else 64),version=4,achVendID='NGCS')
 fb.font['head'].macStyle=(1 if bold else 0)+(2 if italic else 0)
 fb.font['head'].fontRevision=1.125;fb.setupPost(italicAngle=-11.31 if italic else 0);fb.setupMaxp()
 ker=[]
 for a in 'ATVYWFOΓΑΔΤΥΦΛ':
  for b in 'ΑΟΥΔΛΤΙVAWYOTaoeουα':
   if ('GREEK' in ud.name(a))!=('GREEK' in ud.name(b)):continue
   if a+b not in 'AV AW AY AT TA VA WA YA TO YO To Ta Te Wa Vo Yo ΓΑ ΓΛ ΑΥ ΑΤ ΑΦ ΤΟ ΤΑ ΤΛ ΛΥ ΔΥ ΥΑ ΥΟ Υο Τα Το ΛΤ ΦΑ'.split():continue
   val=int(min(pad*1.38,70))
   if i>=10 and a+b in ('ΤΟ','TO'):val=16
   ker.append('pos %s %s -%d;'%(mapping[ord(a)],mapping[ord(b)],val))
 if i==0:
  for left,right,kval in [('MΜ','ιi',-26),('ΜM','αάa',-11),('ιίi','αάaοόoδ',-11),('αaά','ιίi',-9),('οόoεέ','ρ',-36),('αάειί','ρ',-15),('ρ','οάόα',-9),('φ','οόαά',-8),('ΓΤT','οαεοιae-'.replace('οιa','ιa'),-35),('F','aeior',-39),('ΑA','lnιι'.replace('ιι','ι'),-13),('L','iι',-21),('r','y',-23),('κ','αά',-9),('υ','φ',-6),('ΝN','εέe',7),('κ','ιί',-12)]:
   for a in left:
    for b in right:
     if a=='T' and b in 'a':continue
     if a=='Γ' and b=='α':continue
     ker.append('pos %s %s %d;'%(mapping[ord(a)],mapping[ord(b)],kval))
 # Seat lowercase Greek nu in the triangular space after alpha.
 # These are optical pair adjustments, independent of Latin A/n.
 tuck=[108,48,130,16,92,44,138,142,125,81,62,165][i]
 for left in 'ΑΆ':
  ker.append('pos %s %s -%d;'%(mapping[ord(left)],mapping[ord('ν')],tuck))
 fea='languagesystem DFLT dflt; languagesystem latn dflt; languagesystem grek dflt; feature kern {'+' '.join(ker)+'} kern;'
 export(fb.font,fea,family,style,ps)
 return ps

def export(font,fea,family,style,ps):
 import ufoLib2
 u=ufoLib2.Font()
 u.info.familyName=family
 u.info.styleName=style
 u.info.versionMajor=1
 u.info.versionMinor=125
 u.info.unitsPerEm=1000
 u.info.ascender=1040
 u.info.descender=-320
 u.info.capHeight=703
 u.info.xHeight=505
 u.info.italicAngle=font['post'].italicAngle
 u.info.openTypeOS2WeightClass=font['OS/2'].usWeightClass
 u.info.copyright=Path('OFL.txt').read_text().splitlines()[0]
 u.info.openTypeNameLicense='SIL Open Font License, Version 1.1'
 u.info.openTypeNameLicenseURL='https://openfontlicense.org'
 u.info.openTypeNameDesigner='Next Gen Creative Systems'
 u.info.openTypeOS2VendorID='NGCS'
 u.info.postscriptFontName=ps
 cmap=font.getBestCmap()
 for n in font.getGlyphOrder():
  g=u.newGlyph(n)
  g.width=font['hmtx'][n][0]
  g.unicodes=[c for c,k in cmap.items() if k==n]
  font['glyf'][n].draw(g.getPen(),font['glyf'])
 u.glyphOrder=font.getGlyphOrder()
 u.features.text=fea.replace('; ',';\n')
 tune(u,font,cmap)
 out=Path('sources')
 out.mkdir(exist_ok=True)
 u.save(out/(ps+'.ufo'),overwrite=True)


def tune(u,font,cmap):
 info=u.info
 info.openTypeOS2Type=[]
 info.openTypeOS2CodePageRanges=[0,3]
 info.openTypeOS2Selection=[7,8]
 info.openTypeOS2WinAscent=1080
 info.openTypeOS2WinDescent=340
 info.openTypeOS2TypoAscender=1040
 info.openTypeOS2TypoDescender=-320
 info.openTypeOS2TypoLineGap=0
 info.openTypeHheaAscender=1040
 info.openTypeHheaDescender=-320
 info.openTypeHheaLineGap=0
 info.openTypeNameLicense='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
 info.openTypeNameManufacturer='Next Gen Creative Systems'
 info.openTypeNameManufacturerURL='https://wearenextgen.io/'
 info.openTypeNameDesignerURL=info.openTypeNameManufacturerURL
 info.capHeight=font['glyf'][cmap[ord('H')]].yMax
 info.xHeight=font['glyf'][cmap[ord('x')]].yMax
 info.styleMapFamilyName=info.familyName+(' Light' if info.styleName=='Light' else '')
 info.styleMapStyleName=info.styleName.lower() if info.styleName!='Light' else 'regular'
 for cp in [0x200b,0x200c,0x200d,0x2028,0x2029,0x2060,0xfeff]:
  g=u.newGlyph('uni%04X'%cp);g.width=0;g.unicodes=[cp]
 # Orthographic helpers. Restore the dot on Lithuanian i-ogonek by default,
 # then use the undotted form only if an above mark follows.
 from copy import deepcopy
 alt=u.newGlyph('iogonek.dotless')
 og=u[cmap[303]]
 alt.width=og.width
 alt.contours=deepcopy(og.contours)
 dotradius=round(max(23,min(54,alt.width*.153)))
 ogbox=font['glyf'][cmap[303]]
 def round_dot(g,x,y,r):
  disk(x,y,r).draw(Cu2QuPen(g.getPen(),.5))
 round_dot(og,round(alt.width*.5)+(100 if info.styleName=='Italic' else 0),ogbox.yMax+52+dotradius,dotradius)
 # Default base for isolated marks.
 circle=u.newGlyph('uni25CC')
 circle.width=590;circle.unicodes=[0x25cc]
 for ia in range(14):
  angle=ia*math.tau/14
  round_dot(circle,295+round(225*math.cos(angle)),272+round(225*math.sin(angle)),24)
 signs=[u[cmap[ord(c)]] for c in '+−×÷=<>']
 advance=max(g.width for g in signs)
 for glyph in signs:
  glyph.move((round((advance-glyph.width)*.5),0));glyph.width=advance
 marks=[]
 for c,n in cmap.items():
  if ud.combining(chr(c)) and ud.combining(chr(c))==230:
   g=font['glyf'][n]
   marks.append('markClass %s <anchor %d %d> @TOP;'%(n,(g.xMin+g.xMax)//2,g.yMin))
  elif ud.combining(chr(c)) in (202,220):
   g=font['glyf'][n]
   marks.append('markClass %s <anchor %d %d> @BOTTOM;'%(n,(g.xMin+g.xMax)//2,g.yMax))
 bases=['pos base uni25CC <anchor 295 565> mark @TOP <anchor 295 -22> mark @BOTTOM;',
        'pos base iogonek.dotless <anchor %d %d> mark @TOP;'%(alt.width//2,ogbox.yMax+48)]
 for c,n in cmap.items():
  if not chr(c).isalpha():continue
  g=font['glyf'][n]
  bases.append('pos base %s <anchor %d %d> mark @TOP <anchor %d %d> mark @BOTTOM;'%(n,(g.xMin+g.xMax)//2,g.yMax+48,(g.xMin+g.xMax)//2,g.yMin-28))
 u.features.text+='\n'+'\n'.join(marks)+'''
feature ccmp {
 sub i' @TOP by %s;
 sub j' @TOP by %s;
 sub %s' @TOP by iogonek.dotless;
} ccmp;
feature mark {
%s
} mark;
'''%(cmap[305],cmap[567],cmap[303],'\n'.join(bases))
 from contrast import widths
 widths(u,cmap)
if __name__=='__main__':
 for n,s in enumerate(styles):
  if len(sys.argv)>1 and str(n) not in sys.argv[1:]:continue
  for style in (['Regular','Light','Bold','Italic'] if n==8 else ['Regular']):
   print(build(n,style))
