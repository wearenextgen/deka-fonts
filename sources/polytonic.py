"""Next Gen Greek Extended, 1000 UPM. Draw marks over the actual Greek outlines.
Requires fontTools. Input and output are TTFont objects. No file or network IO.
"""
import re
import unicodedata as ud
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.misc.transform import Transform

# Normalised quadratic masters. Points between start and end are controls.
# Flattened ends in the block cut, round brush ends, or a tapered hairline.
block=[(0,12),(0,72),(14,100,30,100),(48,100,55,70,66,70),(76,70,76,96),(100,96),(100,34),(86,0,68,0),(50,0,41,31,30,31),(21,31,20,12)]
brush=[(0,18),(0,64,18,100,32,100),(44,100,64,65,75,65),(87,65,92,96),(100,100,100,83),(100,35,79,0,66,0),(51,0,37,35,22,35),(12,35,6,6),(0,0,0,18)]
fine=[(0,0),(5,47,19,88,34,88),(52,88,64,46,76,46),(90,46,98,100),(100,100),(94,34,80,7,67,7),(51,7,37,56,23,56),(10,56,2,0)]
smooth=[(5,0),(5,9),(45,30,45,54),(27,54,4,66,4,78),(4,93,26,100,48,100),(81,100,100,84,100,67),(100,37,51,7,5,0)]
sub=[(0,100),(53,100),(48,56,48,46),(48,28,61,28),(75,28,94,46),(100,36),(83,0,43,0),(0,0,0,40)]
dot=[(0,50),(0,100,50,100),(100,100,100,50),(100,0,50,0),(0,0,0,50)]
square=[(0,0),(0,100),(100,100),(100,0)]
breve=[(0,100),(17,100),(22,49,50,49),(78,49,83,100),(100,100),(97,0,50,0),(3,0,0,100)]
spacing={'᾽':'\u0313','ι':'ι','᾿':'\u0313','῀':'\u0342','῁':'\u0308\u0342','῍':'\u0313\u0300','῎':'\u0313\u0301','῏':'\u0313\u0342','῝':'\u0314\u0300','῞':'\u0314\u0301','῟':'\u0314\u0342','῭':'\u0308\u0300','΅':'\u0308\u0301','`':'\u0300','´':'\u0301','῾':'\u0314','ͺ':'\u0345'}
def upgrade(font,version='1.125'):
    f=font
    assert f['head'].unitsPerEm==1000
    m=f.getBestCmap().copy()
    g=f['glyf']; metrics=f['hmtx']; gs=f.getGlyphSet()
    family=f['name'].getDebugName(6) or ''
    key=family.replace('-','').lower()
    def has(*parts): return any(word in key for word in parts)
    caps=m[ord('α')]==m[ord('Α')]
    width=metrics[m[ord('ω')]][0]
    heavy=has('plaka','stili','bold','pitsilia','matinee')
    thin=has('light','neraida','kerasaki','daphne')
    straight=has('plaka','stili','outpost','tram')
    slant=0.16 if has('italic') else .09 if has('matinee','rima') else 0
    wt=1.18 if heavy else .84 if thin else 1
    wave=block if straight else fine if thin else brush
    originals=set(f.getGlyphOrder()); order=list(f.getGlyphOrder()); inherited={}
    def glyphcode(u,n):
        for st in f['cmap'].tables:
            if st.isUnicode() and st.format in (4,12,13): st.cmap[u]=n
        m[u]=n
    def path(p,shape,x,y,w,h,flip=False,lean=0):
        q=TransformPen(p,Transform((-w if flip else w)/100,0,(slant+lean)*h/100,h/100,x+(w if flip else 0),y))
        if flip:q=ReverseContourPen(q)
        q.moveTo(shape[0])
        for seg in shape[1:]:
            if len(seg)==2:q.lineTo(seg)
            else:q.qCurveTo(*[seg[i:i+2] for i in range(0,len(seg),2)])
        q.closePath()
    def make(ch,seq,base='',zero=False):
        u=ord(ch)
        n=m.get(u,f'uni{u:04X}')
        if n in originals and any(v==n and k!=u and k<0x1f00 for k,v in m.items()): n=f'uni{u:04X}'
        raw=TTGlyphPen(None);pen=RoundingPen(raw)
        sg=0; advance=0
        if base:
            src=m[ord(base)];bg=g[src]
            advance=metrics[src][0]
            x0,x1,y0,y1=bg.xMin,bg.xMax,bg.yMin,bg.yMax
        else:x0,x1,y0,y1=0,420,0,515
        capital=base.isupper() and not caps
        breath=next((x for x in seq if x in '\u0313\u0314\u0343'),None)
        circ='\u0342' in seq
        dias='\u0308' in seq
        acute=any(v in seq for v in '\u0301\u0300')
        tiny=base in 'ιΙ' or (base and x1-x0<300)
        ctr=(x0+x1)/2+(y1-y0)*slant*.43
        if base=='ι' and not caps:ctr=x0+(x1-x0)*.32+(y1-y0)*slant*.55
        if base=='η' and not caps:ctr=x0+(x1-x0)*.47+(y1-y0)*slant*.37
        if base=='ρ' and not caps:ctr=x0+(x1-x0)*.53+(y1-y0)*slant*.33
        shapes=[]
        def add(kind,x,y,w,h,flip=False,lean=0):
            shapes.append((kind,x,y,w,h,flip,lean))
        if circ:
            ww=min(380,max(176,(x1-x0)*.57)) if base else 240
            if capital:ww=183
            if breath or dias:ww=min(ww,244)
            h=min(136,max(76,ww*.36))*wt**.45
            if breath or dias:h=78 if not heavy else 89
            add(wave,-ww/2,(124 if breath else 100 if dias else 0),ww,h)
        if breath:
            bh=99 if circ else 133 if acute else 148
            bw=(94 if circ else 106 if acute else 116)*wt**.6
            add(smooth,-bw/2-(71 if acute else 0),0,bw,bh,breath=='\u0314')
        if dias:
            d=69*wt**.5
            for z in (-1,1):add(square if straight else dot,z*69-d/2,0,d,d)
        if acute:
            w=56*wt
            height=111 if dias else 143 if breath else 157
            isgrave='\u0300' in seq
            lean=-.38 if isgrave else .38
            add(square,(64 if breath else 0)-w/2-height*lean/2,(98 if dias else 0),w,height,False,lean)
        if '\u0304' in seq:add(square,-110,0,220,53*wt)
        if '\u0306' in seq:add(breve,-108,0,216,96*wt**.5)
        if shapes:
            lo=min(x+min(0,(lean+slant)*h) for _,x,y,w,h,fl,lean in shapes)
            hi=max(x+w+max(0,(lean+slant)*h) for _,x,y,w,h,fl,lean in shapes)
            top=max(y+h for _,x,y,w,h,fl,lean in shapes)
            sy=y1+(42 if straight else 48)
            if capital and (breath or acute):
                sy=y1-top+8
                ctr=24-lo
                sg=max(0,round(ctr+hi+31-x0))
                advance+=sg
            elif not base:
                ctr=-lo+24;advance=round(ctr+hi+24)
                if zero:ctr=-220
            else:
                sy=min(sy,f['hhea'].ascent-top-8)
                ctr=min(advance-hi-12,max(12-lo,ctr))
                sg=max(0,round(13-ctr-lo))
                if sg:ctr+=sg;advance+=sg
            for a,x,y,w,h,fl,lean in shapes:path(pen,a,x+ctr,y+sy,w,h,fl,lean)
        if base:
            from fontTools.pens.recordingPen import DecomposingRecordingPen
            rec=DecomposingRecordingPen(gs);gs[src].draw(rec)
            rec.replay(TransformPen(pen,(1,0,0,1,sg,0)))
            inherited[n]=(src,sg)
        if '\u0345' in seq:
            sw=108*wt**.7;sh=129*wt**.5
            if base:
                by=min(0,y0) if base!='η' else -13
                anchor=x0+(.34 if base=='η' else .5)*(x1-x0)+sg
                if base=='η' and not caps:
                    anchor-=24
                    if has('neraida','rima'):
                        by=-68
                        anchor=x0+(x1-x0)*.46+sg
                anchor-=slant*(y1*.56+70)
                anchor=max(sw/2+6,anchor)
            else:
                advance=round(sw+50);anchor=-220 if zero else advance/2;by=0
            path(pen,sub,anchor-sw/2,by-sh-40,sw,sh)
        gl=raw.glyph();gl.recalcBounds(g)
        if n not in g.glyphs:order.append(n)
        g.glyphs[n]=gl
        metrics[n]=(0 if zero else round(advance),gl.xMin)
        glyphcode(u,n)
    for u in range(0x1f00,0x2000):
        ch=chr(u);name=ud.name(ch,'')
        if not name or ch in spacing:continue
        nfc=ud.normalize('NFC',ch)
        if nfc!=ch and len(nfc)==1 and ord(nfc) in m:
            glyphcode(u,m[ord(nfc)]);continue
        d=ud.normalize('NFD',ch)
        assert ord(d[0]) in m and len(d)>1,(ch,d)
        make(ch,d[1:],d[0])
    for ch,seq in spacing.items():
        if ud.normalize('NFC',ch)!=ch and ord(ud.normalize('NFC',ch)) in m:glyphcode(ord(ch),m[ord(ud.normalize('NFC',ch))])
        else:make(ch,seq)
    for ch in '\u0300\u0301\u0304\u0306\u0308\u0313\u0314\u0342\u0345':
        if ord(ch) not in m:make(ch,ch,zero=True)
    for u,t in [(0x340,0x300),(0x341,0x301),(0x343,0x313),(0x1fee,0x385),(0x1fef,0x60),(0x1ffd,0xb4)]:
        if t in m and u not in m:glyphcode(u,m[t])
        if u in m and t not in m:glyphcode(t,m[u])
    f.setGlyphOrder(order);f['maxp'].numGlyphs=len(order)
    # Propagate left and right kerning classes only when bearings agree.
    if 'GPOS' in f:
        for lookup in f['GPOS'].table.LookupList.Lookup:
            if lookup.LookupType!=2:continue
            for st in lookup.SubTable:
                if st.Format!=2:continue
                l=st.ClassDef1.classDefs;r=st.ClassDef2.classDefs;cov=set(st.Coverage.glyphs)
                for n,(s,shift) in inherited.items():
                    if s in cov:cov.add(n)
                    if s in l:l[n]=l[s]
                    if s in r and not shift:r[n]=r[s]
                st.Coverage.glyphs=sorted(cov,key=f.getGlyphID)
    for name in f['name'].names:
        if name.nameID in (3,5):
            value=re.sub(r'(?<!\d)1\.\d{3}(?!\d)',version,name.toUnicode())
            name.string=value.encode(name.getEncoding())
    if 'GDEF' not in f:
        from fontTools.ttLib import newTable
        from fontTools.ttLib.tables import otTables as ot
        f['GDEF']=newTable('GDEF')
        gd=f['GDEF'].table=ot.GDEF()
        gd.Version=0x10000
        gd.GlyphClassDef=ot.ClassDef()
        gd.GlyphClassDef.classDefs={}
        gd.AttachList=gd.LigCaretList=gd.MarkAttachClassDef=None
    classes=f['GDEF'].table.GlyphClassDef
    if classes:
        for u,n in m.items():
            if ud.category(chr(u))=='Mn' and not metrics[n][0]:
                classes.classDefs[n]=3
    if 'prep' not in f and 'fpgm' not in f:
        from fontTools.ttLib import newTable
        from fontTools.ttLib.tables.ttProgram import Program
        prep=f['prep']=newTable('prep')
        prep.program=Program()
        prep.program.fromBytecode(bytes.fromhex('B8 01 FF 85 B0 04 8D'))
        f['maxp'].maxStackElements=max(1,f['maxp'].maxStackElements)
    f['head'].fontRevision=float(version)
    f['OS/2'].recalcUnicodeRanges(f)
    f['OS/2'].usLastCharIndex=max(m)
    return f
