"""Protect accents in italic text and give the crossed t its left bearing."""
from unicodedata import combining

def refine(font):
    face=font['name'].getDebugName(6)
    glyf=font['glyf']
    metrics=font['hmtx']
    cmap=font.getBestCmap()
    marks={n for u,n in cmap.items() if combining(chr(u))}
    shifted={}
    def edges(points):
        # Measure in the upright frame of the italic, including overhang.
        xs=[x-.2*y for x,y in points]
        return min(xs),max(xs)
    for cp,n in cmap.items():
        g=glyf[n]
        aw=metrics[n][0]
        if (cp==0x167 and g.numberOfContours>0 and g.xMin<10) or (face=='LemonakiSoft-Italic' and cp==0x17F):
            dx=17-g.xMin if cp==0x167 else 30
            g.coordinates.translate((dx,0))
            g.recalcBounds(glyf)
            metrics[n]=(aw+dx,g.xMin)
            shifted[n]=dx
        if face!='LemonakiSoft-Italic' or not g.isComposite() or not chr(cp).isalpha():
            continue
        base,*accents=g.components
        if accents and all(c.glyphName in marks for c in accents):
            def coordinates(c):
                return [(x+c.x,y+c.y) for x,y in glyf[c.glyphName].getCoordinates(glyf)[0]]
            left,right=edges(coordinates(base))
            ml,mr=edges([p for c in accents for p in coordinates(c)])
            # Side marks on Greek capitals stay to the left of the stem.
            if cp>=0x1F00 and chr(cp).isupper():
                delta=round(left-26-mr)
            else:
                delta=round((left+right-ml-mr)/2)
            for c in accents:c.x+=delta
        l,r=edges(g.getCoordinates(glyf)[0])
        dx=max(0,round(16-l))
        if dx:
            shifted[n]=dx
            for c in g.components:c.x+=dx
        g.recalcBounds(glyf)
        metrics[n]=(max(aw+dx,round(r+dx+16)),g.xMin)
    if shifted:
        for lookup in font['GPOS'].table.LookupList.Lookup:
            if lookup.LookupType!=4:continue
            for table in lookup.SubTable:
                for n,rec in zip(table.BaseCoverage.glyphs,table.BaseArray.BaseRecord):
                    if n in shifted:
                        for a in rec.BaseAnchor:
                            if a:a.XCoordinate+=shifted[n]
    font['OS/2'].recalcAvgCharWidth(font)
