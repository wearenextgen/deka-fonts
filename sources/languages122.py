"""Generate Deka auxiliary Latin and Greek forms from each face's own masters."""
from unicodedata import normalize
from fontTools.ttLib.removeOverlaps import skPathFromGlyph, ttfGlyphFromSkPath
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.otlLib.builder import buildAnchor
from fontTools.ttLib.tables import otTables as ot
from fontTools.agl import UV2AGL
import pathops as po

# Auxiliary vowels are not a full polytonic Greek alphabet.
AUX = ('ĔĕĨĩĬĭŌōŎŏŖŗŜŝŢţŨũŬŭǍǎǓǔǦǧǨǩǮǯǾǿȞȟẼẽ'
       'ἀἁἂἃἄἅἆἇἐἑἒἓἔἕἠἡἢἣἤἥἦἧἰἱἲἳἴἵἶἷὀὁὂὃὄὅ'
       'ὐὑὒὓὔὕὖὗὠὡὢὣὤὥὦὧὰὲὴὶὸὺὼᾶῆῒῖῗῢῦῧῶ')


def refine(font):
    glyf = font['glyf']
    cmap = font.getBestCmap()
    hmtx = font['hmtx']
    face = font['name'].getDebugName(6)
    heavy = face.startswith(('StiliPress', 'PlakaMassive', 'MatineeKefi'))
    italic = 'Italic' in face
    gdef = font['GDEF'].table.GlyphClassDef.classDefs
    anchors = next(l.SubTable[0] for l in font['GPOS'].table.LookupList.Lookup if l.LookupType == 4)

    def name(c):
        return cmap[ord(c)]

    def glyph(c):
        return glyf[name(c)]

    def width(c):
        return hmtx[name(c)][0]

    def path(c):
        return skPathFromGlyph(name(c), font.getGlyphSet())

    def add(c, g, advance, mark=False):
        assert ord(c) not in cmap, c
        n = UV2AGL.get(ord(c), 'uni%04X' % ord(c))
        assert n not in glyf, n
        if isinstance(g, po.Path):
            g = ttfGlyphFromSkPath(po.simplify(g, clockwise=True))
        g.recalcBounds(glyf)
        glyf[n] = g
        hmtx[n] = (round(advance), g.xMin)
        for t in font['cmap'].tables:
            if t.isUnicode():
                t.cmap[ord(c)] = n
        gdef[n] = 3 if mark else 1
        mid = round((g.xMin + g.xMax) / 2)
        if mark:
            rec = ot.MarkRecord()
            rec.Class = 0
            rec.MarkAnchor = buildAnchor(mid, g.yMin)
            anchors.MarkCoverage.glyphs.append(n)
            anchors.MarkArray.MarkRecord.append(rec)
            anchors.MarkArray.MarkCount += 1
        else:
            rec = ot.BaseRecord()
            rec.BaseAnchor = [buildAnchor(mid, g.yMax + 48), buildAnchor(mid, g.yMin - 30)]
            anchors.BaseCoverage.glyphs.append(n)
            anchors.BaseArray.BaseRecord.append(rec)
            anchors.BaseArray.BaseCount += 1

    def composed(c, parts, advance):
        p = TTGlyphPen(glyf)
        for ch, x, y in parts:
            p.addComponent(name(ch), (1, 0, 0, 1, round(x), round(y)))
        add(c, p.glyph(), advance)

    def fit(z, w, h, x, y):
        a,b,d,e = z.bounds
        sx,sy = w/(d-a), h/(e-b)
        return z.transform(sx,0,0,sy,x-sx*a,y-sy*b)

    def stroke(p, thick):
        p.stroke(thick, po.LineCap.BUTT_CAP if heavy else po.LineCap.ROUND_CAP,
                 po.LineJoin.ROUND_JOIN, 3)
        p.convertConicsToQuads(0.25)
        return p

    def join(a,b):
        return po.op(a,b,po.PathOp.UNION)

    # Separate curved breathings from the straight strokes of the oxia.
    for c,q in [('̓','’'),('̔','‘'),('͂','̃')]:
        w,h = (221,96) if c=='͂' else (91,128)
        if c=='͂':
            z = fit(path(q),w,h,-180-w/2,680)
        else:
            arc = po.Path()
            arc.moveTo(0,0)
            arc.quadTo(90,36,55,96)
            arc.quadTo(37,126,0,124)
            z = fit(stroke(arc,53 if heavy else 39),w,h,-180-w/2,680)
            if c=='̔':
                z = z.transform(-1,0,0,1,-360,0)
        add(c,z,0,True)
    for lookup in font['GSUB'].table.LookupList.Lookup:
        if lookup.LookupType == 6:
            for t in lookup.SubTable:
                if t.Format == 3 and t.LookAheadCoverage and name('́') in t.LookAheadCoverage[0].glyphs:
                    t.LookAheadCoverage[0].glyphs.extend(name(q) for q in '̓̔͂')
    composed('ʻ',[('‘',0,0)],width('‘'))
    for c,left,right in [('Ĳ','I','J'),('ĳ','i','j'),('Ŀ','L','·'),('ŀ','l','·')]:
        dx = width(left)
        if c=='Ŀ':
            dx = round(width(left)*.68)
        composed(c,[(left,0,0),(right,dx,0)],max(width(left),dx+width(right)))

    for c,b in zip('ŦŧǤǥ','TtGg'):
        z = path(b)
        x,y,X,Y = z.bounds
        w = X-x
        pos = {'T':.46,'t':.325,'G':.30,'g':.22}[b]*Y
        start,end = ((x+w*.15,X-w*.15) if b=='T' else
                     (x-12,X+12) if b=='t' else (x+w*.64,X+65))
        p = po.Path()
        p.moveTo(start,pos);p.lineTo(end,pos)
        z = join(z,stroke(p,max(32,min(82,glyph('̄').yMax-glyph('̄').yMin))))
        add(c,z,max(width(b),z.bounds[2]+26))

    # Draw the extra letterforms with a stroke related to each face's stems.
    for c,model in zip('ŊŋſƷʒ','NnfZz'):
        m = glyph(model)
        w,h = m.xMax-m.xMin, m.yMax
        stems = {'DaphneRibbon':72, 'KerasakiDot':56, 'LemonakiSoft':88,
                 'MatineeKefi':195, 'NeraidaParade':60, 'OutpostPindos':155,
                 'PitsiliaClub':225, 'PlakaMassive':250, 'RimaTopsy':82,
                 'StiliPress':177, 'TramGlyfada':95, 'TremoulaJelly':139}
        thick = min(w*.47, {'LemonakiSoft-Bold':139,'LemonakiSoft-Light':54}.get(
                    face,stems[face.split('-')[0]]))
        p = po.Path()
        if c=='Ŋ':
            p.moveTo(0,0);p.lineTo(0,h);p.lineTo(w,0)
            p.moveTo(w,h);p.lineTo(w,-40);p.quadTo(w,-225,w*.49,-195)
        elif c=='ŋ':
            p.moveTo(0,0);p.lineTo(0,h)
            p.moveTo(0,h*.5);p.quadTo(0,h,w*.55,h);p.quadTo(w,h,w,h*.48)
            p.lineTo(w,-45);p.quadTo(w,-224,w*.46,-195)
        elif c=='ſ':
            p.moveTo(0,0);p.lineTo(0,h*.73);p.quadTo(0,h,w*.63,h);p.lineTo(w,h)
        else:
            bottom = -180 if c=='ʒ' else 0
            mid = (h+bottom)*.53
            p.moveTo(0,h);p.lineTo(w,h);p.lineTo(w*.22,mid)
            p.quadTo(w,mid+57,w,mid*.42);p.quadTo(w,bottom,w*.49,bottom)
            p.quadTo(w*.19,bottom,0,bottom+78)
        bottom = -182 if c in 'Ŋŋʒ' else 0
        z = fit(stroke(p,thick),w,h-bottom,m.xMin,bottom)
        if italic or face.startswith('MatineeKefi'):
            z = fit(z.transform(1,0,.2,1,-h*.1,0),w,h-bottom,m.xMin,bottom)
        add(c,z,width(model))

    caps = ''.join(c.upper() for c in AUX if len(c.upper())==1 and c.upper()!=c and ord(c.upper())>=0x1F00)
    for c in AUX+caps:
        b,*marks = normalize('NFD',c)
        if b=='i': b='ı'
        base = glyph(b)
        mid = (base.xMin+base.xMax)/2
        y = base.yMax+52
        parts = [(b,0,0)]
        if len(marks)==2 and marks[0] in '̓̔' and marks[1]!='͂':
            first,last = map(glyph,marks)
            gap = 25
            x = mid - (first.xMax-first.xMin+gap+last.xMax-last.xMin)/2
            for mk in marks:
                g = glyph(mk)
                parts.append((mk,x-g.xMin,y-g.yMin))
                x+=g.xMax-g.xMin+gap
        else:
            for mk in marks:
                if mk=='̧' and b in 'Rr': mk='̦'
                g = glyph(mk)
                x = mid-(g.xMin+g.xMax)/2
                if mk in '̧̦':
                    y = base.yMin-28-(g.yMax-g.yMin)
                parts.append((mk,x,y-g.yMin))
                y += g.yMax-g.yMin+27
        advance = width(b)
        if c in caps:
            left = min(glyph(mk).xMin+x for mk,x,y in parts[1:])
            right = max(glyph(mk).xMax+x for mk,x,y in parts[1:])
            top = max(glyph(mk).yMax+y for mk,x,y in parts[1:])
            shift = right-left+26
            parts = [(b,shift,0)] + [(mk,x-left+base.xMin,y-top+base.yMax) for mk,x,y in parts[1:]]
            advance += shift
        # Ensure high marks on narrow iota forms cannot hit adjacent accents.
        left = min(glyph(mk).xMin+x for mk,x,y in parts)
        right = max(glyph(mk).xMax+x for mk,x,y in parts)
        dx = max(0, 17-left)
        if dx:
            parts = [(mk,x+dx,y) for mk,x,y in parts]
        composed(c,parts,max(advance,right+17)+dx)
    font['OS/2'].recalcAvgCharWidth(font)
