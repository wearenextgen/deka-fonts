"""Small-language forms and open counters for the Deka display drawings."""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, flagOnCurve
from array import array


def _contours(g):
    start = 0
    for end in g.endPtsOfContours:
        yield [(x, y, flag & flagOnCurve) for (x, y), flag in
               zip(g.coordinates[start:end+1], g.flags[start:end+1])]
        start = end + 1


def _redraw(g, contours, glyf):
    points = []
    g.endPtsOfContours = []
    for group in contours:
        points.extend(group)
        g.endPtsOfContours.append(len(points)-1)
    g.coordinates = GlyphCoordinates((x, y) for x, y, _ in points)
    g.flags = array('B', (flag for _, _, flag in points))
    g.numberOfContours = len(contours)
    g.recalcBounds(glyf)


def _greek(font, cmap):
    # Point runs are specific to these three source drawings.
    family = font['name'].getDebugName(6).split('-')[0]
    glyf = font['glyf']
    if family == 'OutpostPindos':
        # Continue both inside diagonals up to their common apex.
        g = glyf[cmap[ord('Λ')]]
        outer, eye = list(_contours(g))
        assert outer[18][:2] == (342, 314) and len(eye) == 4
        _redraw(g, [outer[:3] + outer[6:8] + outer[11:18] + [(312, 437, 1)] + outer[21:]], glyf)
    if family == 'PitsiliaClub':
        # Keep the original balloon curves. Give each foot a round end
        # and a visible gap at their closest approach.
        for ch in 'ΩΏ':
            g = glyf[cmap[ord(ch)]]
            outer, eye, *tonos = list(_contours(g))
            shift = outer[0][0] - 145
            assert len(outer) == 60 and len(eye) == 34
            def offset(points):
                return [(x+shift, y, on) for x, y, on in points]
            right = offset([(607,-15,1), (513,-15,0), (513,70,1),
                            (513,139,0), (536,187,0)])
            left = offset([(399,175,0), (410,123,0), (410,81,1),
                           (410,-15,0), (324,-15,1)])
            _redraw(g, [outer[:49] + right + eye[6:31] + left] + tonos, glyf)
    if family == 'RimaTopsy':
        # A detached brush stroke, with breathing room at both ends.
        g = glyf[cmap[ord('Θ')]]
        outer, eye = list(_contours(g))
        assert eye[8][:2] == (110,359) and eye[36][:2] == (113,303)
        ring = eye[:9] + [(110, 329, 0)] + eye[36:]
        bar = [(171,302,1), (142,302,0), (142,330,1), (142,355,0),
               (170,359,1)] + eye[13:32] + [(192,302,0)]
        _redraw(g, [outer, ring, bar], glyf)


def refine(font):
    cmap, glyf, metrics = font.getBestCmap(), font['glyf'], font['hmtx']
    _greek(font, cmap)
    def name(c):
        return cmap[ord(c)]
    def glyph(c):
        return glyf[name(c)]
    def compose(c, base, mark, x, y, extra=0):
        pen = TTGlyphPen(glyf)
        pen.addComponent(name(base), (1, 0, 0, 1, 0, 0))
        pen.addComponent(mark, (1, 0, 0, 1, round(x), round(y)))
        g = glyf[name(c)] = pen.glyph()
        g.recalcBounds(glyf)
        metrics[name(c)] = (metrics[name(base)][0] + round(extra), g.xMin)

    # Reuse the actual short sloping stroke drawn for each family's ď.
    # This is not a punctuation apostrophe or the above-letter wedge.
    stroke = max(_contours(glyph('ď')), key=lambda loop: min(x for x,_,_ in loop))
    xmin = min(x for x,_,_ in stroke)
    ymin = min(y for _,y,_ in stroke)
    pen = TTGlyphPen(None)
    mark = pen.glyph()
    _redraw(mark, [[(x-xmin, y-ymin, on) for x,y,on in stroke]], glyf)
    markname = 'caron.alt'
    glyf[markname] = mark
    metrics[markname] = (mark.xMax + 46, 0)
    slant = .2 if font['post'].italicAngle else 0
    for c, base in zip('Ľľďť', 'Lldt'):
        g = glyph(base)
        clearance = 40 if mark.xMax < 100 else 48
        y = g.yMax - mark.yMax + 16
        x = g.xMax + clearance
        if base == 'L':
            # Seat the mark beside the stem, over the foot's whitespace.
            stem = max(x0 for x0,y0 in g.coordinates if y0 > g.yMax*.60)
            x = min(x, stem + 66)
        extra = max(0, x + mark.xMax - g.xMax)
        compose(c, base, markname, x, y, extra)
    # Uppercase Ť takes the wedge above the crossbar.
    cap, wedge = glyph('T'), glyph('ˇ')
    compose('Ť', 'T', name('ˇ'), (cap.xMin + cap.xMax - wedge.xMin - wedge.xMax)/2
            + 90*slant, cap.yMax + 52 - wedge.yMin)

    # Latvian comma-below forms. The encoded cedilla decomposition in
    # Unicode does not imply drawing an attached cedilla here.
    comma = glyph('\u0326')
    for ch, base in zip('ĢĶķĻļŅņ','GKkLlNn'):
        b = glyph(base)
        x = (b.xMin + b.xMax - comma.xMin - comma.xMax)/2
        y = b.yMin - 45 - comma.yMax
        compose(ch, base, name('\u0326'), x - slant*(b.yMax/2+125), y)
