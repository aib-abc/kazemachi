"""Terraced medieval town, openings, tiled roofs, awnings, clotheslines, stairs.
+Y on the inside of the principal facade of an individual house.
"""
from coast import *
from architecture import pan_tiles,finish_house
def tiles(g,W,D,z,h,c,level,rng):
    # Two slopes, clay copings and under-eaves. Original barrel tiles run downslope.
    ext=.224 if level<2 else .364
    w=W*.5+ext;d=D*.5+ext
    for side in (1,-1):
        y=d*side
        poly=[[-w,y,z],[w,y,z],[w,0.,z+h],[-w,0.,z+h]]
        pan_tiles(g,w,y,z,h,c)
        g.face([[-w,y,z-.172],[w,y,z-.172],[w,y,z],[-w,y,z]],WOOD,.69)
        for s in (1,-1):
            g.face([[s*w,y,z-.123],[s*w,0.,z+h-.124],[s*w,0.,z+h],[s*w,y,z]],TILES,c,quv*V([2.,.137]))
        if level>0:
            g.box([0,y*.983,z-.241],[w*2,.205,.133],WOOD,.772)
            if level>=2:
                for x in np.linspace(-w*.92,w*.92,round(w*2.07)):
                    g.beam([x,y*.88,z-.71],[x,y*1.018,z-.166],.134,.087,WOOD,.947)
                for x in np.arange(-w+.092,w,.25):
                    g.tube([[x,y*1.014,z+.017],[x,y*.978,z+.023+h*.021]],[.122,.116],TILES,c*rng.uniform(.741,1.219),6,up=UP,squash=.712)
    g.tube([[-w,0.,z+h+.02],[w,0.,z+h+.02]],[.187,.187],TILES,c*1.03,9,uvlen=max(1.,w*.43),squash=.77)
    for side in [-1,1]:
        x=side*W*.5
        g.face([[x,-D*.5,z-.135],[x,D*.5,z-.135],[x,0.,z+h]],STUCCO,.939)
    if rng.random()<.71:
        x=rng.uniform(-w*.78,w*.7)
        y=rng.uniform(-d*.764,d*.764)
        v=z+h*(1.-abs(y/d))
        g.box([x,y,v+.397],[.56,.54,1.521],STONE,.879)
        g.box([x,y,v+1.07],[.681,.68,.18],STUCCO,.923)
        if level:
            g.box([x,y,v+1.225],[.424,.381,.254],IRON,'3e3029')
            g.box([x,y,v+1.413],[.744,.703,.121],TILES,c)
def joinery(g,x,y,z,w,h,c,kind=0,detail=1):
    co=tint(c)
    g.box([x,y-.03,z],[w,.087,h],WINDOW,'243339')
    for side in (-1,1):
        g.box([x+side*w*.517,y-.075,z],[.098,.187,h+.174],STONE,1.062)
        if not kind:
            a=radians(side*-12)
            xx=x+side*w*.82
            g.box([xx,y-.177,z],[w*.497,.069,h*.983],WOOD,co,a)
            for q in [-.371,.371]:g.box([xx,y-.199,z+h*q],[w*.488,.074,.079],WOOD,co*.844,a)
            if detail>1:
                for q in np.linspace(-.37,.36,7):g.box([xx,y-.232,z+h*q],[w*.439,.044,h*.075],WOOD,co*1.089,a)
    for k in (-1,1):
        g.box([x,y-.089,z+k*h*.55],[w+.357,.35,.134],STONE,1.17)
    if kind:
        g.box([x,y-.102,z],[w*.962,.078,h],WOOD,co)
        g.box([x,y-.161,z],[.037,.064,h],IRON,'392422')
        g.ellipse([x+w*.095,y-.243,z-.03],[.049,.059,.049],GOLD,'d2a053',N=4)
        for k in [-.375,.375]:g.box([x,y-.161,z+k*h],[w,.037,.082],IRON,'392422')
    else:
        g.box([x,y-.079,z],[.051,.073,h],WOOD,.973)
        g.box([x,y-.079,z+.24*h],[w,.071,.043],WOOD,.893)
def balcony(g,x,y,z,w,d,rng,detail=1,flowers=False):
    g.box([x,y-.5*d,z],[w,d,.177],STONE,1.042)
    metal='453931'
    for q in [-1,1]:
        a=x+q*(w*.5-.104)
        g.beam([a,y,z-.737],[a,y-.949*d,z-.092],.113,.163,WOOD,.684)
        g.box([a,y-.51*d,z+.927],[.05,d,.052],IRON,metal)
        g.box([a,y-.93*d,z+.505],[.06,.06,.994],IRON,metal)
    for f in np.linspace(-.443,.443,int(w*4.2)):
        g.box([x+f*w,y-.926*d,z+.508],[.028,.031,.879],IRON,metal)
    for q in [.257,.883]:g.box([x,y-.926*d,z+q],[w,.051,.046],IRON,metal)
    g.box([x,y-.926*d,z+.965],[w,.071,.076],WOOD,.74)
    if flowers:
        g.box([x+.15*w,y-.9*d,z+.717],[w*.56,.29,.43],TILES,.8)
        for q in np.linspace(-.13,.343,3):
            foliage(g,[x+q*w,y-1.08*d,z+.553],1.09,.96,rng.choice([PINK,LILAC]),1.05,rng.uniform(0.,pi),3)
def house(g,p,w,d,z,rot,rng,level=0,story=3,plan=0,front=True):
    old=g.origin,g.axes
    g.local(p,rot)
    # Slight warm / cool changes carry over from the painted material palette.
    c=V(rng.choice([(1.01,1.017,.993),(.96,.899,.807),(.835,.813,.735),(.944,.993,1.014),(.93,.764,.609),(1.064,1.014,.941),(.86,.823,.779)]))
    c=c*rng.uniform(.83,1.088)
    roof=V([rng.uniform(.761,1.103),rng.uniform(.731,1.024),rng.uniform(.754,1.062)])
    roof*=rng.uniform(.757,1.107)
    yy=-.5*d
    y=yy
    num=max(2,int(w/3.5))
    wallm=STUCCO if rng.random()<.666 else STONE
    alc='719391' if rng.random()<.47 else '87937a'
    shade=rgb(alc)*V([1.23,1.583,1.98])
    # Build the four walls without a superposed backplate.
    wallStyles=[]
    faces=cube*V([w,d,z+.15])+V([0.,0.,(z-.15)*.5])
    for k in range(4):
        m=HOME if rng.random()<.46 else HOME2
        bw=w if k in (0,2) else d
        if level>=2 and k==0:
            wallStyles.append(wallm)
            g.face(faces[k],wallm,c,quv*V([max(1.,bw/6.1),max(1.,z/5.4)]))
            continue
        if level==0 or k==0 or rng.random()<.694:
            wallStyles.append(m)
            g.face(faces[k],m,c,quv*V([max(1,round(bw/10.)),1.]))
        else:
            wallStyles.append(wallm)
            g.face(faces[k],wallm,c,quv*V([max(1.,bw/5.),max(1.,z/4.8)]))
    dz=z/story
    tiles(g,w,d,z,rng.uniform(.273,.413)*d*.5,roof,level,rng)
    if level:
        g.box([0.,0.,.1],[w+.13,d+.13,.394],STONE,c*.744)
        if level>=2:
            for j in range(story):
                for i in range(num):
                    x0=-w*.5+(i+.5)*w/num
                    door=int(i==num//2 and j==0)
                    if door or rng.random()>.128:
                        ht=2.23 if door else rng.uniform(1.229,1.573)
                        ww=min(w/num*.48,1.367) if door else min(w/num*.441,1.016)
                        z0=j*dz+(1.17 if door else dz*.54)
                        joinery(g,x0,y,z0,ww,ht,shade*rng.uniform(.602,1.164),door,2 if level==3 else 1)
            for side in [-1,1]:
                for j in range(int(z/.84)):
                    g.box([side*(w*.5-.171),y-.061,.428+j*.841],[.428 if j%2 else .657,.162,.808],STONE,c*rng.uniform(.84,1.08))
                # High dark rain pipe.
            g.tube([[-w*.45,y-.161,.24],[-w*.45,y-.161,z-.72],[-w*.45,y-.17,z-.39]],.055,IRON,'605445',6,up=EAST)
        if rng.random()<(.812 if level>=2 else .279):
            bz=(story-1 if rng.random()<.411 else 1)*dz+.089
            balcony(g,rng.uniform(-.16,.19)*w,y,bz,min(w*.447,3.44),.902,rng,level,rng.random()<.528)
        if level>1 and rng.random()<.356:
            # Porch under a narrow broken terracotta lean-to roof.
            xw=w*.21
            v=V([[-xw,y-1.026,2.732],[xw,y-1.026,2.732],[xw,y,3.126],[-xw,y,3.126]])
            g.face(v,TILES,roof,quv*V([1.,.33]))
            for side in (-1,1):g.beam([side*xw*.871,y,2.216],[side*xw*.871,y-.928,2.727],.121,m=WOOD)
            g.beam([-xw,y-1.,2.672],[xw,y-1.,2.672],.1,m=WOOD)
    finish_house(g,w,d,z,wallStyles,story,level,c,roof)
    g.origin,g.axes=old
def arch_trim(g,start,side,rad,z,depth,thick,m=STONE,n=20,colour=1.):
    # An arch built of actual voussoirs, open underneath.
    start=V(start);side=unit(side)
    normal=np.cross(side,UP)
    for k in range(n):
        p=k*pi/n;q=(k+1)*pi/n
        edge=[]
        for a in (p,q):
            d=cos(a)*side+sin(a)*UP
            edge.extend([start+UP*z+rad*d,start+UP*z+(rad+thick)*d])
        a,b,c,d=edge
        f=depth*normal*.5
        shade=(.91+.089*sin(k*1.734))*V(colour)
        g.face([a+f,b+f,d+f,c+f],m,shade,quv*.36)
        g.face([a-f,b-f,d-f,c-f],m,shade,quv*.36)
        g.face([a+f,a-f,c-f,c+f],m,shade*.904,quv*.36)
        g.face([b+f,b-f,d-f,d+f],m,shade,quv*.36)
def tower(g,center,zbase=31.,height=35.,yaw=0.,seed=887):
    old=g.origin,g.axes
    g.local([center[0],center[1],zbase],yaw)
    rng=np.random.default_rng(seed)
    # Freestanding belfry. A 5.8 m wide aperture crosses the tower along each axis.
    b=height-13.7
    w=5.46
    g.box([0,0,b*.5-1.14],[2*w,2*w,b+2.28],STONE,1.023,uvscale=5.1)
    for k in [0.,b*.392,b-.64,b]:
        g.box([0,0,k],[2*w+.38,2*w+.38,.37 if k>0 else 1.321],STUCCO,1.072)
    for sx in [-1,1]:
        for sy in [-1,1]:
            x,y=sx*4.202,sy*4.202
            g.box([x,y,b+5.638],[2.52,2.52,11.276],STONE,1.05,uvscale=4.781)
            for a in [b+.309,b+7.141,b+10.71]:
                g.box([x,y,a],[2.779,2.779,.297],STUCCO,1.1)
            for h in np.arange(.21,b,.984):
                g.box([sx*(w-.293),sy*(w-.293),h],[.812,.812,.937],STONE,rng.uniform(.91,1.167),uvscale=1.38)
    for a in [0.,pi*.5,pi,pi*1.5]:
        right=V([cos(a),sin(a),0]);front=V([sin(a),-cos(a),0])
        arch_trim(g,front*4.2,right,2.937,b+7.1,2.507,1.334,STONE,22,1.02)
        arch_trim(g,front*5.481,right,2.915,b+7.1,.161,.47,STUCCO,27,1.079)
        for side in [-1,1]:
            g.box(front*4.2+right*side*2.36+UP*(b+10.07),[1.512,2.516,2.44],STONE,1.,a)
            g.box(front*4.2+right*side*2.758+UP*(b+8.99),[.714,2.516,1.78],STONE,1.,a)
            for loc in [4.2,12.2]:
                if loc>b-2:continue
                g.box(front*(w+.035)+right*2.979*side+UP*loc,[.263,.101,1.46],WINDOW,'201e1b',a)
                g.box(front*(w+.131)+right*2.979*side+UP*(loc-.728),[.557,.35,.131],STONE,1.116,a)
        g.box(front*4.2+UP*(b+11.126),[8.366,2.521,.815],STONE,1.014,a)
    for j in range(4):
        ww=11.32+.33*j
        g.box([0,0,b+11.49+j*.24],[ww,ww,.27],STUCCO,1.08)
    g.box([0,0,b+12.429],[11.095,11.095,.107],SLATE,.721)
    for i in [-1,1]:
        for j in range(4):
            g.box([i*4.11,-3.43+j*2.29,b+10.65],[.31,.29,.73],WOOD,.722)
    if height==36.4 and abs(center[0])<.1 and abs(center[1]-223.)<.1:
        from campana import structure
        p=structure(g)
        g.origin,g.axes=old
        return p
    # Brass bell hangs on the west side of the opening. The flight corridor remains clear.
    origin=V([-3.18,0.,b+5.87])
    g.tube(origin+np.array([[0.,0.,i] for i in [0.,.19,.27,.41,.89,1.45,1.841,2.09,2.42,2.55]]),[1.203,1.235,1.154,.98,.798,.708,.661,.604,.345,.129],GOLD,'cdae6a',31,up=EAST)
    g.ellipse(origin+UP*.139,[.21,.21,.33],GOLD,'493929',N=7)
    g.box([-3.18,0,b+8.62],[.671,6.18,.521],WOOD,.9)
    g.origin,g.axes=old
    return V([center[0],center[1],zbase+b+4.58])
def town_walls(g,center,w,d,z,top,stone=STONE,c=1.):
    h=top-z
    g.box(V(center)+UP*(z+h*.5),[w,d,h],stone,c,uvscale=6.9)
    g.box(V(center)+UP*top,[w+.207,d+.231,.357],STUCCO,c*1.052)
