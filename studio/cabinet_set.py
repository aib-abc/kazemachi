"""Practical foreground set for the matching still camera. Distinct visibility
from the flight world. The skiff is built to scale, including the hidden hull."""
from surface import *
from cabinet import get
from coast import formation,isle,scrub

def skiff(sc=1):
    g=Shape('杉木小艇 · 搭接船壳与船首柱')
    eye=get(sc)['pose']
    g.local([eye[0],eye[1],0.],-radians(eye[3]+.23))
    rng=np.random.default_rng(93184)
    A,B=-3.68,3.536
    def width(y):
        s=(y-A)/(B-A)
        return .028+.962*np.maximum(.0,np.sin(pi*s))**.813*(1.047-.213*s)
    def gun(y):
        return .513+.242*np.abs(y/3.68)**2+.094*(y/3.61)
    def shell(y,z,sign,offset=0.):
        low=-.423+.333*(np.abs(y/3.68)**3)
        top=gun(y)
        w=width(y)*(.041+.959*np.maximum(np.sin(.485*pi*z),0.)**.936)*(1.-.064*z**3)
        h=low+(top-low)*z
        return np.stack([sign*(w+offset),y,h],axis=-1)
    # Eleven individually fitted planks on each side with projecting seams.
    patina=rgb('#486059');bronze=rgb('#b98549')
    for sign in [-1.,1.]:
        for j in range(11):
            X=coords(146,6)
            y=blend(A,B,X[...,0])
            z=(j+X[...,1]*1.014)/11.
            t=blend(.006,-.001,X[...,1])
            color=V([1.12,.974,.787])*rng.uniform(.83,1.13)
            if j<3:color*=V([.451,.619,.591])
            outer=shell(y,z,sign,t)
            inner=shell(y,z,sign,-.029)
            uv=np.stack([(y-X[0,0,0])*2.87+.378*j,X[...,1]*.306+.145*j],axis=-1)
            g.patch(outer,WOOD,color,uv)
            g.patch(inner,WOOD,color*V([.662,.754,.717]),uv)
            g.patch(np.stack([outer[0],inner[0]]),WOOD,color*.6)
            g.patch(np.stack([outer[-1],inner[-1]]),WOOD,color*.8)
        y=np.linspace(A,B,205)
        top=shell(y,np.ones_like(y),sign)
        # Two ash top strakes, a narrow bronze rubbing strip and the inner rail.
        for delta,z,radius,col in ((.016,-.048,.026,[.78,.72,.614]),(-.039,-.023,.043,[.786,.702,.574]),(-.006,.012,.0476,[1.31,1.122,.93])):
            g.tube(top+[delta*sign,0,z],radius,WOOD,col,sides=13,uvlen=8.063,squash=.581,rough=.059)
        g.tube(top+[.041*sign,0,-.061],.0051,GOLD,bronze*.763,sides=8)
        for k in range(26):
            q=-3.39+.269*k
            pt=shell(q,1.,sign)
            cap=pt+[-.006*sign,0,.0397]
            g.ellipse(cap,[.008,.008,.0034],GOLD,bronze*rng.uniform(.65,1.1),5)
            g.ellipse(cap+[0,.001,.0038],[.004,.004,.002],IRON,patina,4)
        for j in range(5):
            q=-3.16+1.39*j
            p=V([sign*(width(q)-.058),q,gun(q)-.03])
            if j in (1,2,3):
                curve=np.linspace(0.,pi,26)
                loop=np.column_stack([np.zeros_like(curve),np.cos(curve)*.061,np.sin(curve)*.122])
                g.tube(loop+p,.012,IRON,patina,sides=10)
    # Timber floors, breasthooks and knees. Actual thwarts inside the hull.
    for j in range(19):
        y=-3.06+j*.34
        v=np.linspace(.065,.967,26)
        rib=shell(y+np.zeros_like(v),v,1.,-.046)
        rib=np.concatenate([rib[::-1]*[-1.,1.,1.],rib])
        g.tube(rib,.033,WOOD,[.842,.713,.571],sides=9,uvlen=3.2,squash=.836)
    for j in [-2,-1,0,1,2]:
        y0=2.621-abs(j)*.174
        g.box([j*.143,-.05,-.108],[.139,2*y0,.032],WOOD,[.803,.683,.546],uvscale=1.73)
    for y in [-2.21,-.83,.89,2.184]:
        w=width(y)*.889
        g.box([0,y,.321],[2*w,.275,.066],WOOD,[1.119,.97,.797],uvscale=.685)
        for sign in [-1.,1.]:
            for side in [-1.,1.]:g.ellipse([sign*(w-.061),y+.082*side,.355],[.012,.012,.003],IRON,patina,6)
    for sign in [-1.,1.]:
        # Joggled stem, banded in brass, blackened where it dips into the salt.
        q=B if sign>0 else A
        zmax=1.169 if sign>0 else .922
        stem=spline([[0,q-.44*sign,-.27],[0,q-.19*sign,-.08],[0,q,.354],[0,q+.019*sign,.711],[0,q+.027*sign,zmax-.08],[0,q+.053*sign,zmax]],65)
        g.tube(stem,np.linspace(.069,.043,len(stem)),WOOD,[.856,.762,.621],sides=15,uvlen=1.441,squash=.89,rough=.043)
        g.ellipse(stem[-1],[.0425,.041,.0232],WOOD,[.842,.728,.609],10,noise=.04,seed=7.)
        for y in [.08,.45,.692,zmax-.086]:
            tip=stem[np.argmin(abs(stem[:,2]-y))]
            r=.046+.018*(1.-y)
            g.tube([tip-[0,0,.008],tip+[0,0,.008]],r+.003,GOLD,bronze*.72,sides=23,squash=.91)
    # A triangular bow apron built of eight segments with pegged timber ends.
    for k in range(8):
        y=np.linspace(B-.079*k-.0773,B-.079*k,7)
        x=np.linspace(-1.,1.,9)
        xx,yy=np.meshgrid(x,y)
        w=width(yy)*.901
        p=np.stack([xx*w,yy,gun(yy)-.057-.027*xx*xx],axis=2)
        col=[.944,.831,.67] if k%2 else [1.04,.91,.773]
        g.patch(p,WOOD,col,uv=np.stack([p[:,:,0]*2.56,p[:,:,1]*2.62],axis=2))
        g.patch(np.stack([p[0],p[0]-[0,0,.035]]),WOOD,[.541,.421,.319])
        for s in [-1.,1.]:
            g.ellipse([s*w[2,0]*.79,y[3],gun(y[3])-.072],[.0057,.0057,.0028],GOLD,bronze,6)
    # A working lashing. Three distinct fibres wind around each turn.
    for j in range(3):
        t=np.linspace(0.,TAU*5.73,527)
        a=8.*t+TAU*j/3
        w=.063+.0027*np.cos(a)
        p=np.stack([w*np.cos(t),B+.028+w*np.sin(t),.771+.00177*t+.0027*np.sin(a)],axis=1)
        g.tube(p,.0036,ROPE,[.601,.457,.294],sides=7,uvlen=6.6)
    return g

def abutments():
    g=Shape('拱门 · 崖脚与层岩')
    leaves=Shape('拱门 · 石楠与附岩灌丛')
    rng=np.random.default_rng(180634)
    # Left abutment lies against the porous vertebrae, the right is a thinner
    # spur. Their small coves and boulders intersect the animated surface.
    for x,y,rx,ry,h in [(-43.2,4.6,13.96,21.42,37.65),(-38.2,6.5,10.92,14.01,21.84),
                         (27.32,2.37,14.69,18.69,39.76),(28.14,-6.8,12.89,16.11,17.04)]:
        crag=formation(g,[x,y],rx,ry,h,rng,level=3,grass=False,count=9)
        scrub(leaves,crag,rng,11,False,.438)
    for j in range(12):
        v=j/11.
        for s in [-1.,1.]:
            y=-11.96+14.*v
            x=((-31.2 if s<0 else 14.92)+1.63*sin(y*.47)+s*rng.uniform(.13,1.88))
            radius=rng.uniform(.79,2.23)
            isle(g,[x,y],radius,radius*1.93,rng.uniform(.56,4.03),j*.842,32,17,CHALK,False,.82,.14)
    return g,leaves
def props(sc):
    if sc==5:
        from vaulted import cavern,shores
        yield from cavern()
        yield from shores()
    if sc in (3,4):
        yield from threshold(sc)
        yield from upper_rooms(sc)
        yield from high_linen(sc)
        from balconies import arcade,blossom_wall
        yield from arcade(sc)
        yield from blossom_wall(sc)
    if sc==2:
        yield from low_tide()
        yield from outlook()
        from outer_bay import shapes
        yield from shapes()
        yield from rigged_dories()
        from second_horizon import more
        yield from more()
    if sc==1:
        from bone_arch import portal
        yield portal(),'bone'
        yield skiff(),'prop'
        for g,kind in zip(abutments(),['rock','plant']):yield g,kind


def low_tide():
    """The lower, sanded-in fossil posture in painting two. The twenty
    articulated rib pairs and the neck follow the sweep into the shingle spit."""
    from ivory import tooth
    rng=np.random.default_rng(21752)
    g=Shape('浅脊 · 椎节与风蚀肋片')
    line=PchipInterpolator([-37,0,52,105,169,208,228,248,265],[-1.2,-8.3,-15.4,-18.7,-16.3,-13.5,-9.6,11.1,45.4])
    def spine(y):
        i=np.array(y)/254.
        return np.stack([line(y)+.93*np.sin(y*.073),y,1.27+1.41*np.sin(i*2.96)+.76*i],axis=-1)
    x=np.linspace(-37.,267.,357)
    p=spine(x)
    g.tube(p,2.27+1.37*np.sin((x+37)*.0103),BONE,.931,sides=23,rough=.086,uvlen=32.,squash=1.09)
    for ix,y in enumerate(np.linspace(-28.,257.,26)):
        center=spine(y)
        axis=unit(spine(y+.66)-spine(y-.66))
        right=unit(np.cross(axis,UP))
        basis=np.stack([right,axis,UP],axis=1)
        z=3.21+.75*math.sin((y+18.)*.012)
        g.ellipse(center,[1.24*z,6.27,z*1.21],BONE,.996,N=9,rmat=basis,seed=ix*.39,noise=.112)
        g.ellipse(center-axis*3.7,[1.345*z,2.05,z*1.12],BONE,.942,N=8,rmat=basis,seed=ix*.533,noise=.073)
        tooth(g,center+UP*z*.61,center+UP*z*1.35-axis*1.91,center+UP*(z*1.32+rng.uniform(.4,3.19))-axis*rng.uniform(2.8,6.61),z*.62,sides=17,rings=13,seed=ix*.727)
        for sign in [-1,1]:
            p=center+sign*right*z*.5
            tooth(g,p,p+right*sign*z*.713+UP*z*.942,p+right*sign*z*1.391+UP*z*1.03-axis*1.243,z*.44,seed=ix*sign*.763)
    for i in range(20):
        y=i*11.51+2.36
        k=i/19.
        a=spine(y)
        axis=unit(spine(y+.521)-spine(y-.521))
        side=unit(np.cross(axis,UP))
        for sign in [-1,1]:
            f=np.linspace(0.,1.,52)
            arc=f*1.516
            reach=(23.6+5.02*sin(k*pi))*(1.07 if sign>0 else .787)*rng.uniform(.875,1.12)
            if y>193.:reach*=1.-.336*smooth(193.,237.,y)
            off=sign*(reach*(.922*f+.078*np.sin(arc))+.19*np.sin(f*11.27))
            skew=-4.99*f-.54*np.cos(f*5.7)+.72*np.sin(f*pi*.61+i*1.34)
            height=(2.17+.45*np.cos(1.361*i))*np.sin(f*pi*1.247)+.631*np.sin(10.*f+sign*.34)-1.66*f**2.21
            path=a+off[:,None]*side+skew[:,None]*axis+height[:,None]*UP
            thickness=3.41+.42*sin(k*pi)
            rad=np.interp(f,[0,.08,.22,.44,.68,.85,.956,1.],[1.39,1.23,.933,.842,.827,.575,.35,.06])*thickness
            rad=rad*(1.+.04*np.sin(i+7.*f)+.052*np.cos(19.61*f+i*.464))
            salt=V([1.03,1.,.981])*rng.uniform(.89,1.092)
            g.tube(path,rad,BONE,salt,sides=26,uvlen=3.97,up=UP,squash=.682,rough=.117,twist=.36*sign,phase=.626*i)
            # A ridge and a pitted groove connect the articular head to the taper.
            for s in [1.,-1.]:
                q=path[5:49]+axis*(s*.814)*rad[5:49,None]+UP*.27*rad[5:49,None]
                g.tube(q,rad[5:49]*np.linspace(.361,.079,44),BONE,salt*.936,11,uvlen=3.62,up=UP,squash=.615,rough=.139)
            start=path[8]+UP*1.08
            tooth(g,start,start+side*sign*1.88+UP*2.4,start+side*sign*3.2+UP*2.56-axis*1.61,1.46,sides=15,rings=13,seed=.16*i)
    # The vertebral arch at the base of the skull.
    for j,q in enumerate(spine(np.linspace(232.,265.,9))):
        g.ellipse(q+[0,0,1.01],[5.,4.53,4.26],BONE,1.02,N=9,noise=.14,seed=.14*j)
        tooth(g,q,q+UP*8.+EAST*1.81,q+UP*10.-EAST*2.74,3.46,sides=15,c0=.88,seed=j)
    yield g,'bone'
    # Use the same excavated skull and horns with the neck at rest.
    cfg=json.loads(Path('work/area2/world.json').read_text(encoding='utf8'))
    for j in (2,3):
        v,f=load_geo(2,cfg['groups'][j])
        g=Shape('浅脊 · '+cfg['groups'][j]['name'])
        scale=V([.912,.913,.783])
        rot=rotation(-.033)
        v[:,:3]=((v[:,:3]-V([22.,278.,0.]))*scale)@rot.T+V([65.2,266.2,-1.46])
        v[:,3:6]=unit((v[:,3:6]/scale)@rot.T)
        g.chunks.append(v);g.faces.append(f);g.n=len(v);g.tris=len(f)
        yield g,'bone'
    # A pale, low shingle shelf catches the sun at the inside of the bend.
    g=Shape('白沙湾 · 海蚀砾滩与潮池')
    for n,(xc,yc,xr,yr,h) in enumerate([(-4.,269.,61.,35.,2.09),(-12.4,242.,39.,29.4,1.84),(17.,261.,36.,23.,1.53)]):
        isle(g,[xc,yc],xr,yr,h,1.184+n,126,51,CHALK,False,.71,.091,soil=V([1.19,1.16,1.14]))
    for j in range(168):
        radius=rng.uniform(.24,1.74)
        phi=rng.uniform(.1,2.41)
        x=(-4+58.*cos(phi))*.861
        y=258.-31.*sin(phi)+rng.uniform(-6.1,6.1)
        g.ellipse([x,y,rng.uniform(-.673,.731)],[radius,.788*radius,.91*radius],CHALK,rng.uniform(.77,1.13),5,noise=.23,seed=j*.149)
    yield g,'rock'


OFFSHORE=[(320.93,803.87,14.82,1.23),(248.16,526.96,18.9,1.326),
        (227.8,675.82,12.71,1.028),(307.65,622.64,16.81,.922),(335.83,989.16,16.26,1.806),(80.31,561.02,13.23,1.973)]

def outlook():
    from crowns import canopy,belvedere
    from ships import craft,outfitting
    from town import tower
    rng=np.random.default_rng(786514)
    g=Shape('码头上的瞭望塔 · 阴面')
    x,y,alt,yaw=-28.481,-54.673,45.42,-.316
    tower(g,[x,y],-.247,alt+1.217+.247,yaw,542)
    g.local([x,y,alt],yaw)
    canopy(g,rng,False)
    belvedere(g,rng,True)
    yield g,'tower'
    # Modest triangular sails at the horizon. All retain their actual rigging.
    for k,(x,y,length,course) in enumerate(OFFSHORE):
        g=Shape('远帆 · '+str(1+k))
        g.local([x,y,-.012],course)
        craft(g,length,1,69+k,1)
        outfitting(g,length,1,69+k)
        yield g,'prop'


def threshold(sc):
    """The upper landing from which the two street paintings are seen.
    Individual blocks, pegged shutters, stepped voussoirs and cast-iron catches."""
    a=Shape('花影廊 · 石槛与木百叶' if sc==3 else '白阶 · 暗廊与遮檐')
    eye=get(sc)['pose']
    a.local(eye[:3],-radians(eye[3]))
    rng=np.random.default_rng(191+sc)
    d=2.412 if sc==3 else 2.311
    bottom=-1.669 if sc==3 else -1.712
    left,right=(-.519,.738) if sc==3 else (-.576,.592)
    col=V([.854,.755,.636]) if sc==3 else V([1.04,.928,.793])
    metal=rgb('40352e')
    a.box([0,d-1.412,bottom-.196],[3.71,2.824,.503],STONE,.624,uvscale=3.713)
    for j in range(6):
        for k in range(8):
            p=V([-.244+(k-3)*.475+.233*(j%2),d-(j+.5)*.317,bottom+rng.uniform(-.014,.013)])
            a.box(p,[rng.uniform(.457,.467),.308,.179],STONE,col*rng.uniform(.76,1.211),radians(rng.uniform(-.382,.382)),uvscale=2.61)
    # The shaded shutter face is at the near edge of the arcade.
    for sign,edge in [(-1.,left),(1.,right)]:
        height=3.93
        shade=.622 if (sc==3 and sign<0) else .814
        a.box([edge+sign*.531,d-1.184,bottom+height*.51],[.746,2.594,height],WEAR,col*.842,uvscale=3.17)
        for j in range(15):
            t=bottom+.091+.269*j
            a.box([edge+sign*.327,d-.241,t],[.455,.698,.266],STONE,col*rng.uniform(.711,.986)*shade,uvscale=1.624)
        a.box([edge+sign*.087,d-.481,bottom+height*.504],[.178,.261,height],WOOD,[shade*.77,shade*.717,shade*.686],uvscale=.734)
        for k in range(4):
            a.box([edge+sign*(.01+k*.008),d-.521+k*.041,bottom+height*.5],[.026,.023,height-.06],WOOD,shade*(.877+.14*k),uvscale=.846)
        for j in range(8):
            shade0=.682+.11*math.cos(j*1.166+sc)
            a.box([edge+sign*(.118+.01*j),d-.612-j*.136,.211],[.042,.131,3.233],WOOD,V([.941,.876,.757])*shade0,uvscale=1.33)
        for y in [d-.632,d-1.514]:
            a.box([edge+sign*.039,y,.126],[.068,.117,3.354],WOOD,shade,uvscale=1.081)
        for j in range(18):
            a.box([edge+sign*.077,d-1.039,.281+.079*j],[.057,.817,.053],WOOD,col*rng.uniform(.544,.799),around(NORTH,sign*.513),uvscale=.722)
        for z0 in [bottom+.522,bottom+1.312,bottom+2.817]:
            a.box([edge+sign*.091,d-.74,z0],[.061,.512,.084],IRON,metal)
            a.tube([[edge,d-.51,z0-.127],[edge,d-.51,z0+.13]],.025,IRON,metal,sides=14)
            for j in range(5):
                a.ellipse([edge+.051*sign,d-.576-.086*j,z0],[.017,.014,.014],IRON,metal*1.31,N=6)
        a.box([edge+sign*.196,d-1.04,1.221],[.072,2.123,.083],WOOD,shade)
        for y in [d-.361,d-1.272]:
            a.beam([edge+sign*.326,y,.505],[edge+.1*sign,y,1.223],.073,.111,WOOD,shade)
    a.box([0,d-.274,1.821],[3.67,.598,.342],WOOD,.624,uvscale=1.193)
    a.box([0,d-1.143,2.023],[3.71,2.531,.215],STONE,.831,uvscale=3.98)
    for k in range(-6,7):
        a.box([.277*k,d-1.219,1.831],[.117,2.852,.133],WOOD,.682,uvscale=1.98)
    # A braced pair of corbels supports the landing above the stairs.
    for s in [-1.,1.]:
        a.beam([s*1.36,d-2.174,bottom-2.472],[s*1.36,d-.118,bottom-.191],.242,.29,WOOD,.821)
        for h in np.arange(.216,4.97,.313):
            a.box([s*1.39,-.196,bottom-h],[.651,.881,.308],STONE,rng.uniform(.812,1.067),uvscale=2.58)
    yield a,'prop'

def upper_rooms(sc):
    from town import balcony,house,tiles
    eye=get(sc)['pose']
    rng=np.random.default_rng(35624+sc)
    for sign in [-1,1]:
        g=Shape('上层耳房 · '+('西翼' if sign<0 else '东翼'))
        # The projections cantilever from the main buildings above street level.
        wall=(-1.747 if sign<0 else 1.857) if sc==3 else (-1.796 if sign<0 else 1.613)
        length=4.216 if sc==3 else 3.864
        front=4.747 if (sc==3 and sign<0) else 4.022
        far=front+length
        zbase=(.441 if sign<0 else -.132) if sc==3 else (-.061 if sign<0 else -.431)
        ztop=5.826 if (sc==3 or sign==1) else 4.102
        dz=ztop-zbase
        tone=V([1.03,.924,.817])*rng.uniform(.96,1.06)
        n=rotation(sign*(-math.pi/2.))
        p=V(eye[:3])+[wall,(front+far)*.5,zbase]
        g.local(p,n)
        # A bearing wall carries the projecting rooms down to the terrace.
        # Recess it behind the arcade so the steps remain open beneath.
        set_in=(.168 if sign<0 else .486) if sc==3 else (.482 if sign<0 else .261)
        g.box([0.,(set_in+4.131)*.5,-4.91],[length-.14,4.131-set_in,9.89],WEAR,tone*.912,uvscale=3.084)
        for u in [-length*.463,length*.463]:
            for row in range(17):
                h=-6.193+row*.376
                g.box([u,set_in,h],[.294,.336,.37],STONE,tone*rng.uniform(.874,.997),uvscale=1.422)
        g.box([0,1.616,dz*.5],[length,3.24,dz],WEAR,tone,uvscale=3.16)
        for h in [-.028,.103,dz*.512,dz-.101]:
            g.box([0.,1.612,h],[length+.142,3.383,.123],STONE,tone*.886,uvscale=2.16)
        for edge in [-1.,1.]:
            for row in range(int(dz/.414)):
                g.box([edge*(length/2-.132),.132,.201+row*.414],[.313,.327,.405],STONE,tone*rng.uniform(.819,1.022),uvscale=1.631)
        for j in [0,1]:
            x=.195 if j==0 else -.293
            z=j*dz*.5+.169
            g.box([x,-.022,z+1.185],[1.047,.092,1.975],WINDOW,'293236')
            for k in [-1,1]:
                g.box([x+k*.629,-.092,z+1.185],[.166,.239,2.138],STONE,1.02,uvscale=2.448)
                g.box([x+k*.879,-.157,z+1.218],[.434,.111,1.932],WOOD,'75857b',uvscale=1.79)
                for l in range(17):
                    g.box([x+k*.891,-.214,z+.351+.101*l],[.389,.041,.069],WOOD,[.486,.694,.621],around(EAST,.394),uvscale=.81)
            g.box([x,-.109,z+2.233],[1.681,.29,.178],STONE,.965,uvscale=2.32)
            for k in range(-2,3):g.box([x+k*.23,-.082,z+1.356],[.027,.032,1.61],IRON,'3b3d3f')
            for k in range(4):g.box([x,-.092,z+.59+k*.392],[1.06,.032,.027],IRON,'474343')
            if j==0 and ((sc==3 and sign>0) or (sc==4 and sign<0)):
                balcony(g,x,0.,z,1.689,.622,rng,2,False)
        g.local(p+n@V([0,1.613,dz]),n)
        tiles(g,length,3.26,.007,.783,V([1.02,.911,.755]),2,rng)
        for u in [-1.62,-.861,0.,.861,1.62]:
            g.box([u,.126,-dz-.144],[.196,3.776,.236],WOOD,.812)
            g.beam([u,.433,-dz-1.321],[u,-1.371,-dz-.097],.147,.193,WOOD,.687)
        if sc==4 or sign>0:
            # Sun shades with side brackets and a carved bargeboard.
            low=(.41 if sign>0 else .814) if sc==4 else .443
            adv=.836 if sc==4 else .562
            g.local(p+n@V([0.,.0,low]),n)
            for j in np.linspace(-1.41,1.41,5):
                g.beam([j,-.063,-.342],[j,-adv*.814,.019],.072,.129,WOOD,.659)
                g.box([j,-adv*.51,.057],[.086,adv+.073,.115],WOOD,.748)
            g.box([0,-adv,.056],[3.419,.08,.137],WOOD,.734,uvscale=1.46)
            for j in np.arange(-1.674,1.7,.148):
                g.tube([[j,-adv-.089,.122],[j,-.031,.443]],[.083,.077],TILES,rng.uniform(.745,1.),sides=15,up=EAST,squash=.862,rough=.038)
                g.tube([[j,-adv-.089,.122],[j,-adv-.104,.118]],[.069,.068],TILES,.481,sides=13,up=EAST,squash=.861)
            g.face([[-1.742,-adv-.068,.102],[1.742,-adv-.068,.102],[1.742,0,.408],[-1.742,0,.408]],TILES,.661)
        yield g,'prop'
def high_linen(sc):
    eye=get(sc)['pose']
    g=Shape('海风 · 廊上亚麻织物')
    g.local(eye[:3])
    para=5.989 if sc==3 else 5.57
    base=3.313 if sc==3 else 3.064
    s=V([-2.08,para+.68,base+.174]);t=V([2.01,para,base-.042])
    def wire(f):return blend(s,t,f)-UP*.111*np.sin(f*pi)
    g.tube(wire(np.linspace(0.,1.,92)[:,None]),.011,ROPE,'785848',sides=8)
    slots=[(.611,.803,.72),(.812,.921,.956)] if sc==3 else [(.025,.451,1.106),(.531,.938,.784)]
    for j,(a,b,drop) in enumerate(slots):
        grid=coords(69,46)
        u,v=grid[...,0],grid[...,1]
        anchor=wire((a+(b-a)*u)[...,None])
        phase=(u*3.038+v*.527+.653*j)*TAU
        billow=.138*np.sin(3.92*u+1.029*j)*v+.053*np.cos(6.8*u+.952*j)*v
        p=anchor+UP*(-v*drop+billow+.019*np.sin(1.072*phase)*v+.022)[...,None]
        p+=NORTH*(v*(.78+.11*np.sin(phase)+.043*np.cos(phase*2.37))+.183*np.sin(v*pi))[...,None]
        p+=EAST*(v**1.39*(.223+.077*np.cos(phase*.896)))[...,None]
        ink=(.977+.036*np.cos(phase*2.))*np.where(v>.951,.91,1.)
        g.patch(p,CLOTH,ink[...,None],grid,smooth_norm=.28)
        for xx in [a+.01,b-.01]:
            p=wire(xx)
            g.box(p,[.033,.055,.182],WOOD,.899,around(NORTH,-.132))
            g.box(p+NORTH*.01,[.041,.062,.025],IRON,'69594e')
    yield g,'prop'


def landward():
    """Tall abutment for the view from a rowing boat. Curve each vertebra
    around an elliptical span and rotate its local cross section with the arch."""
    with np.load('work/area1/part000.npz') as raw:
        v=raw['v'];f=raw['f']
    q=v[:,:3].astype('f8')
    x,y,z=q.T
    # The elliptical centreline and an orthonormal basis along it. Transport
    # each bony flange, keeping its own thickness rather than flattening it.
    phi=np.arctan2(x/54.,(z-1.12)/49.3)
    st,ct=np.sin(phi),np.cos(phi)
    rx=30.34+1.06*st
    dis=x-54.*st
    dz=z-1.12-49.3*ct
    diff=np.arctan2(49.3*st,rx*ct)-np.arctan2(49.3*st,54.*ct)
    c=np.cos(diff);s=np.sin(diff)
    v[:,0]=rx*st+c*dis+s*dz
    v[:,1]=y+5.34*st
    v[:,2]=1.12+49.3*ct-s*dis+c*dz
    nx,ny,nz=v[:,3:6].copy().T
    v[:,3]=c*nx+s*nz;v[:,5]=-s*nx+c*nz
    g=Shape('骨拱 · 舟上所见的高跨')
    g.chunks=[v];g.faces=[f];g.n=len(v);g.tris=len(f)
    return g


def rigged_dories():
    """The moored lateen boats in the original view. Shrouds, cleats,
    reefed bunt and hoisting blocks are anchored to the selected boat poses."""
    from cabinet import folder,frame as exposure,shifted
    from ships import sailpose
    cfg=json.loads((folder(2).parent/'world.json').read_text(encoding='utf8'))
    vessels=shifted(2,cfg,False)[0]['moorings']
    t=(exposure(2)-1.)/60.
    rng=np.random.default_rng(117893)
    for i in [0,2,8,15,16,17]:
        v=vessels[i]
        assert v[4]==3.
        p,r=sailpose(v,t)
        g=Shape('索具 · 收帆小艇 %02d'%(i+1))
        g.local(p,r)
        scale=v[3]/11.
        def rope(pts,size,m=ROPE,hue='493527',sides=7,**opts):
            g.tube(V(pts)*scale,V(size)*scale,m,hue,sides,**opts)
        def beam(h):
            return V([.39-.097*min(1.,(h-.77)/10.57)-.083*max(0.,(h-11.34)/2.66),0.,h])
        # Doubling piece lashed to the spar and a small lateen yard.
        rope([beam(z) for z in [.855,5.74,11.34,14.]],[.141,.119,.092,.057],WOOD,.57,sides=13,up=EAST)
        ty=14.27+(2.12 if i==15 else rng.uniform(-.14,1.07))
        top=beam(ty)+[.089,0,0]
        rope([beam(10.56)+[.108,0.,0.],top],[.081,.043],WOOD,.826,10)
        for h in (1.523,1.608,1.691,8.961,10.828,10.925,13.312):
            rope([beam(h),beam(h+.074)],.146 if h<2. else .129,IRON,'403229',12)
        for k in (-1,1):
            start=V([-.312,1.778*k,1.098])
            end=beam(10.81)
            outs=[]
            for sx in [-.725,.032,.789]:
                eye=start+sx*EAST
                g.ellipse(eye*scale,[.117*scale,.093*scale,.179*scale],WOOD,.988,N=5)
                rope([eye+UP*.061,end],.033,ROPE,'382922')
                rope([eye,eye-UP*.45],.034,IRON,'573526')
                outs.append(eye)
            for t0 in np.arange(.068,.84,.042):
                rope([blend(outs[0],end,t0),blend(outs[2],end,t0)],.012,ROPE,'786446',sides=5)
            rope([V([-.783,1.622*k,1.14]),top],.021,ROPE,'4d3323')
        end=V([-4.809,.865,2.154])
        rope([end,beam(12.928)],.036)
        rope([[6.83,0.,1.715],top],.034)
        # Coiled, lashed canvas on the boom.
        path=lambda u:blend(V([.232,.015,2.067]),end,u)
        ts=np.linspace(0,1.,34)
        rope([path(z) for z in ts],.217+.026*np.sin(43.*ts)+.031*np.sin(12*ts+.37),SAIL,[1.086,1.031,.953],sides=15,rough=.067)
        for t0 in np.arange(.062,.983,.121):
            rope([path(t0),path(t0+.014)],.276,ROPE,'966036',sides=15)
        for k in (1.743,11.614):
            p0=beam(k)+NORTH*.197
            rope([p0+UP*.141,p0-UP*.139],[.085,.11],WOOD,.914,sides=9)
            rope([p0,p0+EAST*.151+UP*.23,beam(k+.211)],.031)
        rope([beam(1.743)+NORTH*.192,beam(11.614)+NORTH*.192],.019)
        yield g,'prop'

