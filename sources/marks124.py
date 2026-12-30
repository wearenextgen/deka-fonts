"""Family-specific punctuation, quote direction and monotonic Greek accents."""
import math,unicodedata as ud,re
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates,flagOnCurve
from fontTools.pens.ttGlyphPen import TTGlyphPen
from array import array
from copy import deepcopy
# terminal design, dot size, stem width, slope
STYLE={
 'MatineeKefi':('brush',141,131,.08),'DaphneRibbon':('drop',82,73,0),
 'KerasakiDot':('round',91,53,0),'TramGlyfada':('ticket',92,82,0),
 'PitsiliaClub':('bubble',155,146,.07),'TremoulaJelly':('wave',128,104,.04),
 'RimaTopsy':('pen',107,85,.09),'NeraidaParade':('petal',82,57,.04),
 'StiliPress':('block',141,147,0),'PlakaMassive':('chisel',180,177,0),
 'OutpostPindos':('slab',113,99,0),'LemonakiSoft':('round',94,82,0)}
def loops(g):
 start=0
 for end in g.endPtsOfContours:
  yield [(x,y,int(flag&flagOnCurve)) for (x,y),flag in zip(g.coordinates[start:end+1],g.flags[start:end+1])]
  start=end+1
def bounds(q):
 x,y,_=zip(*q);return min(x),min(y),max(x),max(y)
def draw(g,qs,gs):
 pts=[];g.endPtsOfContours=[]
 for q in qs:
  pts+=q;g.endPtsOfContours.append(len(pts)-1)
 g.coordinates=GlyphCoordinates((x,y) for x,y,_ in pts);g.flags=array('B',(z for _,_,z in pts));g.numberOfContours=len(qs);g.recalcBounds(gs)
def outline(points,x,y,w,h,slant=0,flip=False):
 q=[]
 for pt in points:
  l,b=pt[:2];z=int(len(pt)==2)
  if flip:l,b=100-l,100-b
  p=(round(x+w*l/100+slant*h*(b-50)/100),round(y+h*b/100),z)
  if not q or q[-1][:2]!=p[:2]:q.append(p)
 area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))
 return q if area<0 else q[::-1]
def rect(r):
 if not r:return [(0,0),(0,100),(100,100),(100,0)]
 if r==50:return [(0,50),(0,100,0),(50,100),(100,100,0),(100,50),(100,0,0),(50,0),(0,0,0)]
 return [(0,r),(0,100-r),(0,100,0),(r,100),(100-r,100),(100,100,0),(100,100-r),(100,r),(100,0,0),(100-r,0),(r,0),(0,0,0)]
heart=[(50,0),(0,38,0),(0,69),(0,100,0),(25,100),(41,100,0),(50,84),(59,100,0),(75,100),(100,100,0),(100,69),(100,38,0)]
chisel=[(0,21),(0,79),(19,100),(81,100),(100,79),(100,21),(81,0),(19,0)]
thorn=[(0,43),(37,59,0),(52,100),(64,61,0),(100,52),(65,39,0),(47,0),(38,34,0)]
petal=[(0,31),(0,80,0),(96,100),(111,46,0),(55,7),(0,-12,0)]
brush=[(10,0),(0,78),(5,92,0),(87,100),(100,21),(93,4,0)]
blob=[(2,35),(0,92,0),(46,99),(97,105,0),(99,64),(103,8,0),(48,1),(4,-3,0)]
curl=[(8,3),(44,24,0),(43,42),(0,43,0),(0,70),(0,100,0),(50,100),(100,100,0),(100,69),(100,22,0),(17,0)]
cut=[(0,44),(0,100),(100,100),(100,43),(40,0),(6,0),(40,44)]
def change(t):
 ps=t['name'].getDebugName(6);fam=ps.split('-')[0];kind,d,wt,s=STYLE[fam]
 if ps.endswith('-Light'):d,wt=73,53
 if ps.endswith('-Bold'):d,wt=117,108
 if ps.endswith('-Italic'):s=.2
 flat=kind in ('chisel','ticket','block','slab')
 token={'heart':heart,'ticket':rect(10),'chisel':chisel,'slab':[(0,50),(50,100),(100,50),(50,0)],'block':rect(0),'brush':brush,'thorn':thorn,'pen':blob,'wave':blob,'bubble':blob,'petal':petal,'squircle':rect(31)}.get(kind,rect(50))
 stem={'ticket':rect(7),'chisel':chisel,'block':rect(0),'slab':[(0,0),(0,14),(14,14),(14,86),(0,86),(0,100),(100,100),(100,86),(86,86),(86,14),(100,14),(100,0)],'brush':brush,'thorn':[(0,100),(100,88),(63,4),(40,0),(28,69)],'petal':petal,'drop':[(0,100),(100,100),(65,0),(38,0)],'squircle':rect(28),'pen':blob,'bubble':blob,'wave':[(14,0),(43,23,0),(6,53),(0,100,0),(51,100),(100,100,0),(87,70),(73,54,0),(96,31),(100,3,0),(67,0)]}.get(kind,rect(50))
 quote=cut if flat else curl
 if kind=='thorn':quote=[(0,67),(43,100),(100,86),(76,51),(0,0),(38,51)]
 if kind=='brush':quote=[(4,44),(0,89),(96,100),(100,48),(36,0),(10,4),(40,47)]
 if kind=='heart':quote=[(6,0),(48,23),(0,54,0),(0,77),(0,100,0),(26,100),(42,100,0),(53,89),(59,100,0),(75,100),(100,100,0),(100,76),(100,23,0),(6,0,0)]
 gs=t['glyf'];mt=t['hmtx'];m=t.getBestCmap();cap=gs[m[72]].yMax
 for u in [0x2018,0x2019,0x201c,0x201d]:
  n=m[u]
  if sum(v==n for v in m.values())>1:
   name='uni%04X'%u;gs[name]=deepcopy(gs[n]);mt[name]=mt[n]
   for cm in t['cmap'].tables:
    if cm.isUnicode() and u in cm.cmap:cm.cmap[u]=name
   m=t.getBestCmap()
 t.setGlyphOrder(list(gs.glyphOrder))
 # Retain contours of the base letters. Adapt only the separate accent and diaeresis marks.
 seen=set()
 for u,n in list(m.items()):
  if n in seen:continue
  ch=chr(u);decomp=ud.normalize('NFD',ch)
  special=ch in '΄΅¨\u0301\u0308\u0300\u0344´'
  if not special and not (len(decomp)>1 and set(decomp[1:])<=set('\u0301\u0308\u0300')):continue
  v=gs[n]
  if v.numberOfContours<=0:continue
  qs=list(loops(v));ds=ch in '΅¨\u0308\u0344' or '\u0308' in decomp
  ac=ch in '΄΅\u0301\u0300\u0344´' or '\u0301' in decomp or '\u0300'in decomp
  count=2*ds+int(ac)
  if not count or len(qs)<count:continue
  indices=sorted(range(len(qs)),key=lambda i:sum(bounds(qs[i])[1::2]),reverse=True)[:count]
  for idx in indices:
   x,y,X,Y=bounds(qs[idx]);w=X-x;h=Y-y
   if h>254 or w>245 or not h or not w:continue
   if ds and (not ac or h<123):
    mult=.96 if d>110 else .87
    qs[idx]=outline(token,x+w*(1-mult)/2,y+h*(1-mult)/2,w*mult,h*mult)
   elif ac:
    width=min(w*.76,max(34,wt*.68));delta=min((w-width)/h,.54)
    if '\u0300' in decomp:delta=-delta
    form=stem if kind not in ('petal','wave','drop','pen') else (petal if kind=='petal' else rect(42))
    qs[idx]=outline(form,x+(w-width)/2,y,width,h,delta)
  draw(v,qs,gs);mt[n]=(mt[n][0],v.xMin);seen.add(n)
 def install(ch,qs,side=32):
  n=m.get(ord(ch))
  if not n:return
  v=gs[n];dx=side-min(bounds(z)[0] for z in qs)
  draw(v,[[(x+dx,y,on) for x,y,on in z] for z in qs],gs)
  mt[n]=(v.xMax+side,v.xMin)
 def dot(x,y):return outline(token,x,y,d,d)
 side=35 if d<100 else 26
 for ch in '.··…:':
  install(ch,[dot(j*(d+side*2),y) for j in range(3 if ch=='…' else 1) for y in ([0,round(cap*.56)] if ch==':' else [round(cap*.45-d*.5) if ch in '··' else 0])],side)
 for ch in "’‘'“”\"":
  regular=ch in "'\"";double=ch in '“”"'
  qh=int(max(157,min(246,wt*1.7+45)));qw=max(69,round(d*(.81 if regular else 1.03)))
  install(ch,[outline(stem if regular else quote,i*(qw+max(33,round(qw*.35))),cap-qh,qw,qh,s+(0 if flat else .05),ch in '‘“') for i in range(1+double)],side)
 for ch in ',;;':
  install(ch,[outline(quote,0,-round(d*.67),d,round(d*1.68),s)]+([dot(0,round(cap*.54))] if ch!=',' else []),side)
 # Full-sized exclamation with a distinct gap above the point.
 lo=d+max(48,round(d*.36))
 bar=stem if kind not in ['petal','pen','heart','bubble'] else rect(42)
 if kind=='petal':bar=[(0,89),(0,100,0),(51,100),(100,100,0),(100,90),(63,0),(36,0)]
 install('!',[dot(0,0),outline(bar,(d-wt)*.5+s*cap*.5,lo,wt,cap-lo,0 if kind=="petal" else s)],side)
 if fam in STYLE:
  # A single closed path through the shoulder avoids the seam between stem and bowl.
  qwid=round(max(wt*2.65,min(mt[m[63]][0]-60,wt*3.1+132)))
  half=round(wt/qwid*48);mid=50;th=max(11,round(90*wt/(cap-lo)))
  hp=min(30,round(100*wt/qwid));th=min(th,24)
  if flat:
   form=[(0,66),(0,84),(16,100),(83,100),(100,85),(100,55),(50+half,29),(50+half,0),(50-half,0),(50-half,41),(100-hp,61),(100-hp,97-th),(94-hp,100-th),(hp+6,100-th),(hp,97-th),(hp,66)]
  else:
   form=[(0,71),(2,100,0),(49,100),(100,100,0),(100,70),(100,55,0),(74,41),(50+half,32,0),(50+half,22),(50+half,3),(50,0,0),(50-half,3),(50-half,25),(50-half,42,0),(62,55),(100-hp,63,0),(100-hp,71),(100-hp,100-th,0),(49,100-th),(hp,100-th,0),(hp,71),(hp//2,65,0)]
  install('?',[outline(form,s*cap*.5,lo,qwid,cap-lo,s),dot((qwid-d)*.5,0)],side)
 t['OS/2'].recalcAvgCharWidth(t)
def apply_fit(t,classes):
 from fontTools.otlLib.builder import buildPairPosClassesSubtable,buildValue
 lc,rc,values=classes
 lc=list(map(tuple,lc));rc=list(map(tuple,rc))
 lookup=t['GPOS'].table.LookupList.Lookup[0];assert lookup.LookupType==2
 st=[];chunk=24700//len(rc)
 glyphmap=t.getReverseGlyphMap()
 for first in range(0,len(lc),chunk):
  pairs={(lc[i],rc[j]):(buildValue({'XAdvance':v}),None) for i in range(first,min(first+chunk,len(lc))) for j,v in enumerate(values[i]) if v}
  if pairs:st.append(buildPairPosClassesSubtable(pairs,glyphmap,4,0))
 lookup.SubTable=st;lookup.SubTableCount=len(st)
 version='1.124'
 t['head'].fontRevision=float(version)
 for n in t['name'].names:
  if n.nameID in (3,5):
   s=re.sub(r'1\.\d{3}',version,n.toUnicode());n.string=s.encode(n.getEncoding())
