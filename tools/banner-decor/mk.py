# Builds the banner decor SVGs used by the footer and hero: crowd.svg (crowd with signs) and laurel-star.svg.
# Usage: python3 -I tools/banner-decor/mk.py assets/decor   (star-tile.svg is hand-written, keep it)
import math, random, sys
out=sys.argv[1]; random.seed(11)
W,H=2800,350
def person(x,neck,s,arm=None,sign=None,hair=False):
    g=[];cut=[]
    hr=16.5*s; hy=neck-hr-3*s; sh=31*s
    body=(f"M{x-sh-2*s:.1f},{H} L{x-sh:.1f},{neck+30*s:.1f} C{x-sh:.1f},{neck+8*s:.1f} {x-sh+6*s:.1f},{neck+3*s:.1f} {x-9*s:.1f},{neck:.1f} "
          f"L{x+9*s:.1f},{neck:.1f} C{x+sh-6*s:.1f},{neck+3*s:.1f} {x+sh:.1f},{neck+8*s:.1f} {x+sh:.1f},{neck+30*s:.1f} L{x+sh+2*s:.1f},{H}Z")
    g.append(f'<path d="{body}"/>')
    if hair:
        g.append(f'<path d="M{x-hr-1*s:.1f},{hy:.1f} A{hr+1*s:.1f} {hr+1*s:.1f} 0 0 1 {x+hr+1*s:.1f},{hy:.1f} L{x+hr+3*s:.1f},{neck+12*s:.1f} L{x-hr-3*s:.1f},{neck+12*s:.1f}Z"/>')
    else:
        g.append(f'<ellipse cx="{x:.1f}" cy="{hy:.1f}" rx="{hr*.9:.1f}" ry="{hr*1.08:.1f}"/>')
        g.append(f'<rect x="{x-6*s:.1f}" y="{hy+hr*.6:.1f}" width="{12*s:.1f}" height="{neck-hy:.1f}"/>')
    if arm:
        d=arm; sx=x+d*(sh-9*s); sy=neck+12*s
        ex=x+d*(sh+12*s); ey=neck-26*s
        fx=x+d*(sh+4*s); fy=neck-78*s
        g.append(f'<path d="M{sx:.1f},{sy:.1f} L{ex:.1f},{ey:.1f} L{fx:.1f},{fy:.1f}" stroke="#000" stroke-width="{14*s:.1f}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        g.append(f'<rect x="{fx-9*s:.1f}" y="{fy-16*s:.1f}" width="{18*s:.1f}" height="{18*s:.1f}" rx="{6*s:.1f}"/>')
        if sign:
            tx=fx; top=fy-58*s
            g.append(f'<path d="M{tx:.1f},{fy:.1f} L{tx:.1f},{top:.1f}" stroke="#000" stroke-width="{5*s:.1f}" fill="none"/>')
            w,h=84*s,58*s; rx=tx-w/2; ry=top-h
            g.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{3*s:.1f}"/>')
            cx,cy=tx,ry+h/2; k=s
            if sign=='book':
                p=(f'M{cx:.1f},{cy-12*k:.1f} Q{cx-12*k:.1f},{cy-17*k:.1f} {cx-24*k:.1f},{cy-12*k:.1f} L{cx-24*k:.1f},{cy+13*k:.1f} Q{cx-12*k:.1f},{cy+8*k:.1f} {cx:.1f},{cy+13*k:.1f} Q{cx+12*k:.1f},{cy+8*k:.1f} {cx+24*k:.1f},{cy+13*k:.1f} L{cx+24*k:.1f},{cy-12*k:.1f} Q{cx+12*k:.1f},{cy-17*k:.1f} {cx:.1f},{cy-12*k:.1f}Z M{cx:.1f},{cy-12*k:.1f}L{cx:.1f},{cy+13*k:.1f}')
            elif sign=='pen':
                p=(f'M{cx-18*k:.1f},{cy+16*k:.1f} L{cx-12*k:.1f},{cy+4*k:.1f} L{cx+10*k:.1f},{cy-18*k:.1f} L{cx+16*k:.1f},{cy-12*k:.1f} L{cx-6*k:.1f},{cy+10*k:.1f}Z')
            else:
                p=(f'M{cx-7*k:.1f},{cy-1*k:.1f} L{cx+7*k:.1f},{cy-1*k:.1f} L{cx+3*k:.1f},{cy+19*k:.1f} L{cx-3*k:.1f},{cy+19*k:.1f}Z M{cx:.1f},{cy-5*k:.1f} Q{cx-10*k:.1f},{cy-11*k:.1f} {cx-2*k:.1f},{cy-22*k:.1f} Q{cx-1*k:.1f},{cy-14*k:.1f} {cx+5*k:.1f},{cy-16*k:.1f} Q{cx+9*k:.1f},{cy-10*k:.1f} {cx:.1f},{cy-5*k:.1f}Z')
            cut.append(f'<path d="{p}" fill="none" stroke="#000" stroke-width="{2.8*k:.1f}" stroke-linejoin="round"/>')
    return g,cut
back=[];front=[];cuts=[]
x=8
while x<W+20:
    s=random.uniform(.68,.78); g,c=person(x,H-150*s-random.uniform(0,14),s,random.choice([None,None,None,1,-1]),hair=random.random()<.35)
    back+=g; x+=random.uniform(40,54)
base=[(60,1,1,None,0),(185,1.04,-1,'book',1),(320,1,None,None,0),(450,1.08,1,None,0),(585,1,-1,'pen',1),(715,1.1,1,None,0),
       (850,1,None,None,1),(985,1.05,-1,'torch',0),(1115,.98,1,None,1),(1245,1.04,None,None,0),(1365,1,-1,None,0)]
alt=[(60,1.02,None,None,1),(190,1,1,'pen',0),(325,1.06,-1,None,0),(455,1,None,None,1),(590,1.08,1,'torch',0),(720,1,None,None,0),
       (850,1.04,-1,None,1),(985,1,1,'book',0),(1115,1.06,None,None,0),(1245,1,-1,None,1),(1365,1.03,1,None,0)]
specs=base+[(x+1400,s_,a,g,h) for (x,s_,a,g,h) in alt]
for xx,s,a,sg,hair in specs:
    g,c=person(xx,H-118*s,s,a,sg,hair=bool(hair)); front+=g; cuts+=c
svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">'
     f'<defs><mask id="m"><rect width="{W}" height="{H}" fill="#fff"/>{"".join(cuts).replace("#000","#000")}</mask></defs>'
     f'<g fill="#000" opacity=".42">{"".join(back)}</g>'
     f'<g fill="#000" mask="url(#m)">{"".join(front)}</g></svg>')
open(out+'/crowd.svg','w').write(svg)

# laurel star
S=400; c=S/2
pts=[(c+142*math.sin(math.radians(a)), c-142*math.cos(math.radians(a))+16) for a in range(0,360,72)]
d='M'+' L'.join(f'{pts[i][0]:.1f},{pts[i][1]:.1f}' for i in [0,2,4,1,3])+'Z'
L=[]; R=170; cy0=c+8
for side in (-1,1):
    th0,th1=math.radians(28),math.radians(150)
    # stem arc
    a0x,a0y=c+side*R*math.sin(th0),cy0+R*math.cos(th0); a1x,a1y=c+side*R*math.sin(th1),cy0+R*math.cos(th1)
    L.append(f'<path d="M{a0x:.1f},{a0y:.1f} A{R} {R} 0 0 {0 if side==1 else 1} {a1x:.1f},{a1y:.1f}" fill="none" stroke="#000" stroke-width="4" stroke-linecap="round"/>')
    n=10
    for k in range(n):
        th=th0+(th1-th0)*(k+.5)/n
        px,py=c+side*R*math.sin(th),cy0+R*math.cos(th)
        tx,ty=side*math.cos(th),-math.sin(th)   # tangent (upward along branch)
        nx,ny=side*math.sin(th),math.cos(th)    # outward normal
        sz=1.0-k*.03
        for o in (1,-1):
            ang=math.atan2(ty+o*0.75*ny, tx+o*0.75*nx)
            ln=24*sz; lx,ly=px+math.cos(ang)*ln*.75, py+math.sin(ang)*ln*.75
            L.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{ln:.1f}" ry="{ln*.36:.1f}" transform="rotate({math.degrees(ang):.1f} {lx:.1f} {ly:.1f})"/>')
    tipx,tipy=c+side*R*math.sin(th1),cy0+R*math.cos(th1)
    L.append(f'<ellipse cx="{tipx-side*6:.1f}" cy="{tipy-16:.1f}" rx="8" ry="20" transform="rotate({side*-30} {tipx-side*6:.1f} {tipy-16:.1f})"/>')
star=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><path d="{d}" fill="none" stroke="#000" stroke-width="12" stroke-linejoin="miter" stroke-miterlimit="10"/>'
      f'<g fill="#000">{"".join(L)}</g></svg>')
open(out+'/laurel-star.svg','w').write(star)
