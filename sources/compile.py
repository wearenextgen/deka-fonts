from pathlib import Path
from fontTools.ttLib import TTFont,newTable
import sys,shutil,subprocess
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, flagOnCurve
from fontTools.ttLib.removeOverlaps import removeOverlaps
from array import array
import soft123, bold123, serif123, spacing123
import accents122, languages122, outline122

def clean_rounding(font):
 # Round-to-grid can create a sliver where two paths meet. Never delete
 # punctuation, dots, or an entire glyph. Remove only sub-2-unit debris.
 for name in font.getGlyphOrder():
  glyph=font['glyf'][name]
  if glyph.numberOfContours < 1:continue
  start=0;segments=[]
  for end in glyph.endPtsOfContours:
   group=list(range(start,end+1));start=end+1
   x,y=zip(*(glyph.coordinates[i] for i in group))
   if max(x)-min(x)<=1 and max(y)-min(y)<=1:continue
   j=0
   while len(group)>3 and j<len(group):
    ix=[group[(j+offset)%len(group)] for offset in (-1,0,1)]
    if all(glyph.flags[idx]&flagOnCurve for idx in ix):
     (ax,ay),(bx,by),(cx,cy)=[glyph.coordinates[idx] for idx in ix]
     if (bx-ax)*(cy-by)==(by-ay)*(cx-bx) and (bx-ax)*(cx-bx)+(by-ay)*(cy-by)>=0:
      group.pop(j);j=max(j-1,0);continue
    j+=1
   segments.append(group)
  kept=[idx for group in segments for idx in group]
  if kept and len(kept)!=len(glyph.coordinates):
   glyph.coordinates=GlyphCoordinates(glyph.coordinates[idx] for idx in kept)
   glyph.flags=array('B',(glyph.flags[idx] for idx in kept))
   glyph.numberOfContours=len(segments)
   glyph.endPtsOfContours=[]
   n=0
   for group in segments:
    n+=len(group);glyph.endPtsOfContours.append(n-1)
   glyph.recalcBounds(font['glyf'])

for p in sorted(Path('sources').glob('*.ufo')):
 family=p.stem.split('-')[0].lower()
 if len(sys.argv)>1 and family not in sys.argv[1:]:continue
 d=Path('fonts/ttf')/family;d.mkdir(exist_ok=True,parents=True)
 dest=d/(p.stem+'.ttf')
 subprocess.run([sys.executable,'-m','fontmake','-u',str(p),'-o','ttf','--output-path',str(dest),'--overlaps-backend','pathops','--no-production-names'],check=True)
 shutil.copyfile('OFL.txt',d/'OFL.txt')
 f=TTFont(dest,recalcTimestamp=False)
 removeOverlaps(f,glyphNames=['Theta','aogonek'])
 clean_rounding(f)
 f['gasp']=newTable('gasp');f['gasp'].version=1;f['gasp'].gaspRange={65535:15}
 f['meta']=newTable('meta');f['meta'].data={'dlng':'Grek,Latn','slng':'Grek,Latn'}
 for id in (16,17):
  if 'Light' not in p.stem:f['name'].removeNames(nameID=id)
 f['OS/2'].fsType=0
 f['OS/2'].fsSelection|=384
 wt=f['OS/2'].usWeightClass
 axes=[dict(tag='wght',name='Weight',values=[dict(value=wt,name={400:'Regular',300:'Light',700:'Bold'}[wt],flags=2 if wt==400 else 0)])]
 axes.append(dict(tag='ital',name='Italic',values=[dict(value=1,name='Italic')] if 'Italic' in p.stem else [dict(value=0,name='Roman',flags=2,linkedValue=1)]))
 buildStatTable(f,axes)
 accents122.refine(f)
 languages122.refine(f)
 outline122.refine(f)
 for module in (soft123, bold123, serif123, spacing123):
  module.refine(f)
 import marks124, json
 marks124.change(f)
 marks124.apply_fit(f,json.loads((Path('sources/fit')/(p.stem+'.json')).read_text()))
 # Finish against the same 1.124 master used by the prior production step.
 import polytonic
 polytonic.upgrade(f, version='1.125')
 f.save(dest)
 web=Path('fonts/woff2')/family;web.mkdir(exist_ok=True,parents=True)
 f.flavor='woff2';f.save(web/(p.stem+'.woff2'))
