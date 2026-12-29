"""Display-size drawing corrections, applied to the post-compile TrueType outlines."""
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib.removeOverlaps import skPathFromGlyph, ttfGlyphFromSkPath
from fontTools.otlLib.builder import buildAnchor
import pathops as po

# Keep Plaka's clipped corners, align chipped edges to the same horizontal.
BLOCK = {
    'Δ':'M23 0L358 703H600L935 0Z M338 182H620L479 458Z',
    'a':'M23 97V243L150 345H527V379L493 411H53L190 547H646L755 446V0H540V52L472 0H132Z M524 182V216H290L262 190V166L291 140H480Z',
    'e':'M17 103V439L138 546H619L741 446V224H246V193L283 159H741V94L627 0H141Z M512 390L478 422H285L246 386V348H512Z',
    'τ':'M23 547H757V368H536V200L576 160H662V0H360L231 105V368H23Z',
    'ς':'M613 -145H408L23 62V405L171 547H548L680 417L560 296L478 365H331L283 318V212L613 36Z',
}

# Give the upper and lower apertures a real opening rather than pinholes.
S_BUBBLE = ('M16 181Q16 264 117 264Q161 264 228 219Q296 174 389 174'
            'Q511 174 511 208Q511 237 356 259Q57 301 57 458Q57 680 429 680'
            'Q787 680 787 512Q787 432 690 432Q657 432 595 469Q530 508 430 508'
            'Q311 508 311 475Q311 446 472 423Q777 379 777 223Q777 1 381 1Q16 1 16 181Z')

def refine(font):
    family = font['name'].getDebugName(6).split('-')[0]
    if family not in ('PlakaMassive','PitsiliaClub','TremoulaJelly','RimaTopsy'):
        return
    cmap, glyf, metrics = font.getBestCmap(), font['glyf'], font['hmtx']
    anchors = next(l.SubTable[0] for l in font['GPOS'].table.LookupList.Lookup if l.LookupType==4)
    def name(c):
        return cmap[ord(c)] if len(c)==1 else c
    def path(c):
        return skPathFromGlyph(name(c),font.getGlyphSet())
    def svg(d):
        p = po.Path()
        parse_path(d,p.getPen())
        return p
    def write(c,shape,advance=None):
        n = name(c)
        output = ttfGlyphFromSkPath(po.simplify(shape,clockwise=True))
        output.recalcBounds(glyf)
        glyf[n] = output
        metrics[n] = (advance or metrics[n][0],output.xMin)
        if n in anchors.BaseCoverage.glyphs:
            idx = anchors.BaseCoverage.glyphs.index(n)
            rec = anchors.BaseArray.BaseRecord[idx]
            mid = round((output.xMin+output.xMax)/2)
            rec.BaseAnchor = [buildAnchor(mid,output.yMax+48),buildAnchor(mid,output.yMin-28)]
    def edit(c,old,new):
        pen=SVGPathPen(font.getGlyphSet())
        font.getGlyphSet()[name(c)].draw(pen)
        d=pen.getCommands()
        if old in d:
            write(c,svg(d.replace(old,new,1)))
    def join(a,b):
        return po.op(a,b,po.PathOp.UNION)
    def fit(z,x0,y0,x1,y1):
        a,b,d,e=z.bounds
        sx,sy=(x1-x0)/(d-a),(y1-y0)/(e-b)
        return z.transform(sx,0,0,sy,x0-sx*a,y0-sy*b)
    def accents(base,letters,master):
        # Flattened accented drawings contain their own stem. Refit the
        # corrected outline under the original marks. Composites inherit it.
        for c in letters:
            if glyf[name(c)].isComposite():continue
            marks=po.Path()
            for part in path(c).contours:
                if part.bounds[1]>glyf[name(base)].yMax:
                    marks.addPath(part)
            write(c,join(master,marks))
        write(base,master)
    if family=='PlakaMassive':
        for c,d in BLOCK.items():
            variants={'a':'àáâãäåāăǎ','e':'èéêëēĕėěẽ'}.get(c,'')
            accents(c,variants,svg(d))
        for base,c,x in [('a','ą',605),('e','ę',550)]:
            foot=svg('M0 22H82Q15 -56 -6 -98Q49 -87 49 -139Q49 -190 -24 -190Q-97 -190 -97 -127Q-97 -84 0 22Z')
            b=path(base)
            write(c,join(b.transform(1,0,0,1,6 if c=='ę' else 0,0),foot.transform(1,0,0,1,x,0)))
    if family=='PitsiliaClub':
        edit('9','Q699 458 697 423Q698 420 699 416Q702 400 698 385Q696 373 690 362L686 348','Q704 421 686 348')
        for c in 'GĜĞĠĢǤǦ':
            if ord(c) not in cmap or glyf[name(c)].isComposite():continue
            # Lower the round top of the bar uniformly without clipping
            # the bulb above it or introducing a flat ledge.
            g=glyf[name(c)]
            for k,(x,y) in enumerate(g.coordinates):
                if x>340 and 290<y<=427:
                    g.coordinates[k]=(x,round(290+(y-290)*.75))
            g.recalcBounds(glyf)
        s=svg(S_BUBBLE)
        accents('S','ŚŜŠ',s)
        for c in 'ŞȘ':
            foot=po.op(path(c),svg('M0 25H800V-300H0Z'),po.PathOp.INTERSECTION)
            # Retain the draw of the cedilla or comma without its old stem.
            if c=='Ş':
                foot=po.op(foot,svg('M306 5H485V-300H306Z'),po.PathOp.INTERSECTION)
            write(c,join(s,foot))
    if family=='TremoulaJelly':
        z=path('Θ')
        outer=max(z.contours,key=lambda a:abs(a.area))
        holes=svg('M141 365Q173 371 198 378Q250 395 312 395Q375 395 435 375Q497 354 578 363Q575 475 529 538Q473 615 373 616Q271 615 206 536Q151 473 141 365Z M136 270Q205 264 280 288Q355 315 428 294Q512 266 565 277Q539 199 509 162Q444 85 340 86Q240 85 185 161Q145 214 136 270Z')
        write('Θ',po.op(outer,holes,po.PathOp.DIFFERENCE))
        edit('θ','Q585 395 578 332Q577 329 577 327Q579 323 579 318Q580 309 577 300Q575 294 571 288Q563 248 549 211',
             'Q584 403 579 348Q573 278 549 211')
        edit('9','Q618 538 617 484V483Q617 463 614 443L619 438Q627 431 631.5 421.0Q636 411 635.5 401.0Q635 391 629.5 381.5Q624 372 615 365Q602 354 587 345Q562 282 519 222',
             'Q617 541 617 484Q617 359 519 222')
    if family=='RimaTopsy':
        edit('6','Q73 237 77 275Q74 277 72 281Q68 286 68.0 292.5Q68 299 71 305Q76 315 83 325Q84 331 86 337','Q72 270 86 337')
        edit('ρ','M42 255Q41 262 43.0 268.0Q45 274 50 279Q52 281 55 283Q50 324 52 361','M54 259Q48 312 52 361')
        edit('ρ','L53 202Q47 229 42 255Z','Q61 176 54 259Z')
        edit('δ','Q278 371 263 395H258Q251 396 245.0 399.5Q239 403 235.0 407.5Q231 412 230.0 417.0Q229 422 225 429Q218 430 211 428Q202 426 193 427','Q261 429 193 427')
        edit('b','Q69 179 69 193Q60 231 59 273Q58 306 62 337L58 401','Q68 248 58 401')
    # Reuse the actual lowercase i and j drawing for accents and dotless
    # forms, including the character substituted before a combining mark.
    i,j = path('i'),path('j')
    stem,hook = list(i.contours)[0],list(j.contours)[0]
    wi,wj = metrics['i'][0],metrics['j'][0]
    for c in 'ìíîïĩīĭ':
        parts = [p for p in path(c).contours if p.bounds[1]>530]
        if not parts:raise ValueError(c)
        left=min(p.bounds[0] for p in parts)
        right=max(p.bounds[2] for p in parts)
        top=stem.bounds[3]+58
        advance=max(wi,round(right-left)+40)
        out=stem.transform(1,0,0,1,round((advance-wi)/2),0)
        dx=round((advance-right-left)/2)
        dy=round(top-min(p.bounds[1] for p in parts))
        for part in parts:
            out=join(out,part.transform(1,0,0,1,dx,dy))
        write(c,out,advance)
    tail = min(path('į').contours,key=lambda z:z.bounds[1])
    dx=round(wi*.5-tail.bounds[0]*.5-tail.bounds[2]*.5+10)
    dy=round(stem.bounds[1]+24-tail.bounds[3])
    tail=tail.transform(1,0,0,1,dx,dy)
    write('į',join(i,tail),wi)
    write('iogonek.dotless',join(stem,tail),wi)
    write('ı',stem,wi)
    write('ȷ',hook,wj)
    # Give thorn a single continuous stem instead of two overlapping ones.
    block=family=='PlakaMassive'
    for c in 'Þþ':
        w=metrics[name(c)][0]
        pad=metrics[name(c)][1]
        if block:
            shape=svg('M0 703H227V574H572L703 457V231L563 104H227V0H0Z M227 280H430L470 316V364L430 400H227Z')
        else:
            thickness={'PitsiliaClub':222,'TremoulaJelly':132,'RimaTopsy':101}[family]
            r=thickness//2
            bowl=640 if c=='þ' else 693
            shape=svg(f'M0 {r}V{703-r}Q0 703 {r} 703Q{thickness} 703 {thickness} {703-r}V565H350Q{bowl} 565 {bowl} 342Q{bowl} 119 350 119H{thickness}V{r}Q{thickness} 0 {r} 0Q0 0 0 {r}Z M{thickness} {119+r+13}H347Q{bowl-thickness} {119+r+13} {bowl-thickness} 342Q{bowl-thickness} {565-r-13} 347 {565-r-13}H{thickness}Z')
        write(c,fit(shape,pad,-176 if c=='þ' else 0,w-pad,703))
    if family in ('PlakaMassive','PitsiliaClub'):
        # The original encircled initials had merged into the outer stroke.
        for c,letter in [('©','C'),('®','R')]:
            w=metrics[name(c)][0]
            box=svg('M0 520L180 700H520L700 520V180L520 0H180L0 180Z M90 215L215 90H485L610 215V485L485 610H215L90 485Z') if block else svg('M350 700Q495 700 598 598Q700 495 700 350Q700 205 598 102Q495 0 350 0Q205 0 102 102Q0 205 0 350Q0 495 102 598Q205 700 350 700Z M350 619Q239 619 160 540Q81 461 81 350Q81 239 160 160Q239 81 350 81Q461 81 540 160Q619 239 619 350Q619 461 540 540Q461 619 350 619Z')
            write(c,fit(join(box,fit(path(letter),186,175,514,525)),16,0,w-16,700))
        for c in 'ßẞ':
            shape=svg('M0 0V557L151 703H484L614 575V435L497 341L644 235V112L514 0H265V147H401L427 183L248 338L407 496L365 538H240L195 493V0Z') if block else svg('M0 87V451Q0 703 306 703Q599 703 599 499Q599 395 516 353Q649 283 649 186Q649 0 351 0Q242 0 242 91Q242 161 339 161Q420 161 420 201Q420 224 334 269Q249 308 249 362Q249 403 314 444Q384 482 384 509Q384 542 312 542Q208 542 208 444V87Q208 0 104 0Q0 0 0 87Z')
            write(c,fit(shape,metrics[name(c)][1],0,metrics[name(c)][0]-16,703))
    font['OS/2'].recalcAvgCharWidth(font)
