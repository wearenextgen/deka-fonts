"""Drawing corrections for the serif and rounded families after grid rounding."""
from array import array
from unicodedata import normalize
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

_FACES = ('DaphneRibbon-Regular','KerasakiDot-Regular','LemonakiSoft-Bold',
          'LemonakiSoft-Italic','LemonakiSoft-Light','LemonakiSoft-Regular',
          'NeraidaParade-Regular')

def _parts(glyph):
    first=0
    for end in glyph.endPtsOfContours:
        yield [(*glyph.coordinates[n],glyph.flags[n]&1) for n in range(first,end+1)]
        first=end+1

def _save(font,name,parts,advance=None):
    g=font['glyf'][name]
    pts=[p for contour in parts for p in contour]
    g.coordinates=GlyphCoordinates((x,y) for x,y,_ in pts)
    g.flags=array('B',(v for x,y,v in pts))
    g.endPtsOfContours=[]
    k=0
    for contour in parts:
        k+=len(contour)
        g.endPtsOfContours.append(k-1)
    g.numberOfContours=len(parts)
    g.recalcBounds(font['glyf'])
    font['hmtx'][name]=(advance or font['hmtx'][name][0],g.xMin)

def _translate(pts,dx,dy=0):
    return [(x+dx,y+dy,b) for x,y,b in pts]

def _stem(p):
    # The uppercase I previously had two overlapping sets of top and foot bars.
    x=p[2][0]
    return _translate([(0,668,1),(0,703,1),(183,703,1),(183,668,1),
                       (153,668,1),(144,661,0),(138,648,1),(138,55,1),
                       (144,42,0),(153,35,1),(183,35,1),(183,0,1)],x)

def _daphne(ch,p):
    if ch in 'IΙ' and p[0][1]==668 and len(p)>=36:
        x=p[2][0]
        hook=p[24:-12]
        p[:]=_stem(p)+hook+_translate([(0,0,1),(0,35,1),(30,35,1),
                                     (39,42,0),(45,55,1),(45,648,1),
                                     (39,661,0),(30,668,1)],x)
    elif ch in 'lł':
        # The same tapered ending occurs under slashed and accented stems.
        a=next(j for j,q in enumerate(p) if q[1:]==(112,1))
        x=p[a][0]
        p[a+1:a+8]=[(x,24,0)]
    elif ch=='π':
        p[6:18]=[(364,26,0)]
    elif ch=='τ':
        p[6:10]=[(221,30,0)]
    elif ch=='J':
        p[:]=[(200,668,1),(200,703,1),(367,703,1),(367,668,1),
              (330,668,1),(330,192,1),(330,0,0),(180,0,1),
              (36,0,0),(36,133,1),(129,133,1),(129,36,0),
              (180,36,1),(237,36,0),(237,192,1),(237,668,1)]
    elif ch=='f':
        p[11:22]=[(153,703,0),(213,703,1),(321,703,0),(321,610,1),
                   (243,610,1),(243,662,0)]
        p[5]=(42,429,1)
        p[6]=(42,463,1)
    elif ch in 'tŧ':
        # The long bar of t-stroke is a second, independent crossbar.
        j=7 if ch=='t' else 19
        p[j:j+16]=[(141,15,0),(246,54,1),(266,23,1),(220,0,0),
                   (174,0,1),(48,0,0)]
        p[:]=[(x+25 if x in (48,141) else x,y,b) for x,y,b in p]
    elif ch in 'BΒ':
        del p[-2:]
        p[0]=(36,0,1)
    elif ch=='α':
        p[4:11]=[(389,193,0),(410,103,1),(425,43,0)]
        del p[7]


def _joined_digits(i,ch,p):
    # The upper and lower portions of the bowl used to meet with a small
    # backwards step. Join at their outer tangents with one quadratic.
    a,b=((33,40),(41 if ch=='6' else 38,50 if ch=='6' else 47),
         (39,49),(40,49),(36,44),(41,51),(37,45))[i]
    x,y,_=p[a]
    X,Y,_=p[b]
    p[a+1:b]=[(x+round(.2*(Y-y)*.51) if i==3 else x,round(.49*y+.51*Y),0)]

def _delta(i,inside):
    # Smooth the inside of the bowl where the ascender joins it.
    a=(29,19,17,19,17,19,20)[i]
    x,y,_=inside[a]
    X,Y,_=inside[0]
    inside[a+1:]=[(round(x-(x-X)*.32),Y,0)]

def _alpha(i,parts):
    p,q=parts[:2]
    # Replace the crossing of the ribbon and bowl with a continuous edge.
    if i==6:
        p[12:23]=[(291,223,0)]
        q[-3:]=[(235,223,0)]
        return
    a,b,c,d=((17,20,14,20),(17,21,14,20),(17,21,14,19),
             (14,17,12,17),(17,21,14,20))[i-1]
    x,y,_=p[a]
    X,Y,_=p[b]
    p[a+1:b]=[(round((x+X)/2)-6,round((y+Y)/2),0)]
    x,y,_=q[c]
    X,Y,_=q[d]
    q[c+1:d]=[(round((x+X)/2)+14,round((y+Y)/2),0)]

def _theta(parts):
    # Remove the steps where the rounded end of the bar meets both sides.
    for p in parts[1:]:
        if p[0][1]<350:
            p[:]=p[5:17]
        else:
            p[7:17]=[]

def _styled_stems(font,face):
    cmap=font.getBestCmap()
    glyf=font['glyf']
    for src,targets in [('j','ȷ'),('i','ıìíîïī')]:
        shape=next(_parts(glyf[cmap[ord(src)]]))
        x0=min(x for x,y,b in shape)
        w=max(x for x,y,b in shape)-x0
        for c in targets:
            name=cmap[ord(c)]
            g=glyf[name]
            parts=list(_parts(g))
            x=min(x for x,y,b in parts[0])
            X=max(x for x,y,b in parts[0])
            off=round((x+X-w)/2)-x0
            advance=font['hmtx'][name][0]
            if face==6 and src=='i':
                off=max(0,off)
                advance=max(advance,281)
                parts[1:]=[_translate(p,round(108+off-(x+X)/2)) for p in parts[1:]]
            elif face==3:
                off=0 if src=='j' else round((advance-176)/2)
            parts[0]=_translate(shape,off)
            _save(font,name,parts,advance)

def refine(font):
    face=font['name'].getDebugName(6)
    if face not in _FACES:return
    i=_FACES.index(face)
    for cp,name in font.getBestCmap().items():
        g=font['glyf'][name]
        if g.numberOfContours<=0:continue
        c=chr(cp)
        base=normalize('NFD',c)[0]
        parts=list(_parts(g))
        p=parts[0]
        if c in '69':
            _joined_digits(i,c,p)
        elif c=='δ':
            _delta(i,parts[1])
        elif i==0 and base in 'IΙlłπτJftŧBΒα':
            _daphne(base,p)
        elif i==1 and c=='β':
            p[6:10]=[]
            parts[1][0:2]=[(106,57,1)]
        elif i==6 and c=='ρ':
            p[9:20]=[(116,5,0),(112,64,1)]
        elif i==6 and base=='R':
            parts[1][1:11]=[(206,401,0)]
        elif i!=0 and (base=='α' or i==6 and base=='a'):
            _alpha(i,parts)
        elif i in (2,3,5) and c=='Θ':
            _theta(parts)
        else:
            continue
        _save(font,name,parts)
    _styled_stems(font,i)
    if i==6:
        # Match the wide curled Neraida i under a tilde or breve.
        for c in 'ĩĭ':
            n=font.getBestCmap()[ord(c)]
            base,accent=font['glyf'][n].components
            base.x=26
            accent.x=314
            font['hmtx'][n]=(307,17)
    for name in font.getGlyphOrder():
        g=font['glyf'][name]
        if g.isComposite():
            g.recalcBounds(font['glyf'])
            font['hmtx'][name]=(font['hmtx'][name][0],g.xMin)
    font['OS/2'].recalcAvgCharWidth(font)
