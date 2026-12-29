"""Refine small outline artefacts after converting the UFO curves to TrueType."""
from array import array
from math import hypot, tan, radians
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, flagOnCurve, flagOverlapSimple

AXIS = tan(radians(.50))
SHARP = tan(radians(15))

def _close_tip(tip, edge, step):
    dx,dy = edge[0]-tip[0],edge[1]-tip[1]
    scale = step / hypot(dx,dy)
    return (round(tip[0]+scale*dx),round(tip[1]+scale*dy),1)

def _polish(points):
    # Remove tiny closed spurs where the rounded curves returned to their
    # starting point. Only work on adjacent parts of a single contour.
    for j in range(len(points)):
        if not points[j][2]: continue
        for k in range(j+1,min(j+9,len(points))):
            if points[j]==points[k] and len(points)-(k-j)>=3:
                x,y,_=points[j]
                if all(hypot(a-x,b-y)<=27 for a,b,_ in points[j:k]):
                    del points[j:k]
                    return True
    for i,b in enumerate(points):
        a,c=points[i-1],points[(i+1)%len(points)]
        if not b[2]: continue
        x,y=b[0]-a[0],b[1]-a[1]
        u,v=c[0]-b[0],c[1]-b[1]
        if a[2] and c[2] and len(points)>3:
            chord=hypot(u+x,v+y)
            # Collapse nearly straight joins within grid-rounding tolerance.
            if x*u+y*v>=0 and abs(x*v-y*u) <= min(2.2*chord,.101*(x*u+y*v)):
                points.pop(i)
                return True
        if a[2] and x*y and min(abs(x),abs(y))<AXIS*max(abs(x),abs(y)):
            axis=int(abs(y)<abs(x))
            pos=round((a[axis]+b[axis])/2)
            for j in (i-1,i):
                coord=list(points[j])
                coord[axis]=pos
                points[j]=tuple(coord)
            return True
        # A re-entrant angle sharper than 15 degrees can become a spike at
        # display sizes. Bevel the tip without moving the adjoining stems.
        if x*u+y*v<0 and 0 < abs(x*v-y*u) < -SHARP*(x*u+y*v):
            reach=min(hypot(x,y),hypot(u,v))
            if reach<7 and len(points)>3:
                if not a[2] and hypot(x,y)<7: points.pop((i-1)%len(points))
                elif not c[2] and hypot(u,v)<7: points.pop((i+1)%len(points))
                else:points.pop(i)
                return True
            for step in (5,6,7,8,10,12):
                step=min(step,reach*.68)
                left=_close_tip(b,a,step)
                right=_close_tip(b,c,step)
                if left!=right:
                    points[i:i+1]=[left,right]
                    return True
    return False

def refine(font):
    glyf=font['glyf']
    for name in font.getGlyphOrder():
        glyph=glyf[name]
        if glyph.numberOfContours < 1:continue
        contours=[]
        start=0
        changed=False
        for end in glyph.endPtsOfContours:
            points=[(*glyph.coordinates[n],glyph.flags[n]&flagOnCurve) for n in range(start,end+1)]
            start=end+1
            # Kerasaki n has a tiny closed sliver trapped in the shoulder.
            if name in ('n','ntilde','nacute','uni0146','ncaron') and (125,433,1) in points and len(points)==7 and (117,423,1) in points:
                changed=True
                continue
            # At the Rima ae shoulder two near-vertical curves share a
            # 3-unit hairline. Join above their tangency, leaving two
            # distinct stems, without a thread-like trough.
            if name=='ae' and (344,276,1) in points and (344,273,1) in points:
                j=points.index((344,276,1))
                points[j-2:j+3]=[(350,322,1),(352,322,1)]
                changed=True
            if len(points)>2:
                for _ in range(32):
                    if not _polish(points):break
                    changed=True
                else:raise ValueError('Unstable contour in '+name)
            contours.append(points)
        if changed:
            flat=[point for group in contours for point in group]
            glyph.coordinates=GlyphCoordinates((x,y) for x,y,_ in flat)
            glyph.flags=array('B',(on for x,y,on in flat))
            n=0
            glyph.numberOfContours=len(contours)
            glyph.endPtsOfContours=[]
            for group in contours:
                n+=len(group)
                glyph.endPtsOfContours.append(n-1)
            glyph.recalcBounds(glyf)
        if name in ('Theta','aogonek'):
            glyph.flags[0]&=~flagOverlapSimple
