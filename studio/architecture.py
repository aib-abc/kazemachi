"""Relief across all four sides of the roofscape.
This pass always runs, including for dwellings on remote headlands. Sizes and
colours vary per plot, independently of the terrain / placement random stream.
"""
from surface import *
from coast import foliage
def pan_tiles(g,w,y,z,h,c):
    nx=max(1,round(w*.513));ny=max(1,round(abs(y)*.343))
    # Raised fired-clay pans, with the tile pattern aligned to the paint.
    n=15*nx
    uv=coords(n*5+1,4)
    u=uv[...,0];v=uv[...,1]
    x=2.*w*(u-.5)
    bend=(np.sin(pi*np.mod(u*n,1.))**2)**.362
    wear=.88+.12*np.cos(np.floor(u*n)*6.1+v*3.32+z)
    elevation=z+h*(1.-v)+.047*wear*bend
    elevation+=.012*np.sin(.411*n*u+.83*z)*v
    y0=y*v
    y0[-1]+=.019*np.sign(y)*np.sin(np.arange(y0.shape[1])*.1371+z*9.1)
    points=np.stack([x,y0,elevation],-1)
    tone=V(c)*(.958+.051*wear+.017*np.sin(u*n+v))[...,None]
    g.patch(points,TILES,tone,uv*V([nx,ny]),smooth_norm=.206)
    # Exposed eaves have cedar soffits, plus a copper gutter under the lip.
    g.face([[-w,y,z-.137],[w,y,z-.137],[w,.0,z+h-.126],[-w,.0,z+h-.126]],WOOD,.637,quv*V([2.7,1.413]))
    sy=np.sign(y)
    g.tube([[-w,y-sy*.046,z-.106],[w,y-sy*.046,z-.106]],.061,IRON,'695345',6,up=UP)
def finish_house(g,w,d,h,faces,story,level,c,roof):
    # The axes are still those of the house; temporarily turn to each wall.
    org,rot=g.origin.copy(),g.axes.copy()
    seed=int(abs(float(org@V([258.264,-44.265,168.53])))*147.33+313*h+17.1*d)
    rng=np.random.default_rng(seed)
    g.box([.0,.0,h-.159],[w+.173,d+.173,.173],STONE,c*.971,uvscale=5.81)
    shade=V(rng.choice([[.312,.407,.418],[.361,.512,.523],[.373,.443,.314],[.711,.564,.404],[.538,.444,.344],[.297,.344,.396]]))
    # A mix of solid working shutters, projecting sills, lantern mounts and cornices.
    for k,style in enumerate(faces):
        g.axes=rot@rotation(k*pi*.5)
        bw=w if k%2==0 else d
        y=-.5*(d if k%2==0 else w)
        g.box([0.,y-.108,h-.312],[bw+.11,.182,.087],STUCCO,c*1.046,uvscale=3.02)
        if k==0 and level>=2:continue
        painted=style in (HOME,HOME2)
        X=([.193,.51,.804] if style==HOME else [.194,.505,.803]) if painted else ((np.arange(max(2,round(bw/3.24)))+.5)/max(2,round(bw/3.24))).tolist()
        Y=[.814,.523,.236] if painted else ((np.arange(story)+.5)/story).tolist()
        # Uninterrupted gable fillets along each corner.
        g.box([-bw*.5+.107,y-.031,h*.483],[.219,.142,h*.967],STONE,c*.968,uvscale=3.63)
        for j,fy in enumerate(Y):
            ht=fy*h
            for i,fx in enumerate(X):
                x=(fx-.5)*bw
                mainDoor=painted and j==2 and i==1
                if mainDoor:
                    g.box([x,y-.147,.152],[bw*.224,.566,.269],STONE,c*.91,uvscale=2.72)
                    g.box([x,y-.15,h*.367],[bw*.203,.412,.158],STUCCO,c*1.093,uvscale=3.)
                    if rng.random()<.489:
                        for sign in [-1.,1.]:
                            g.box([x+bw*.103*sign,y-.077,h*.159],[.131,.161,h*.33],STONE,1.,uvscale=2.19)
                    continue
                size=(.161 if i==1 else .141)*bw if painted else min(1.017,.16*bw)
                zh=(.156 if style==HOME else .164)*h if painted else min(1.539,h*.177)
                if not painted:
                    if rng.random()<.183:continue
                    g.box([x,y-.053,ht],[size,.142,zh],WINDOW,'253337')
                    g.box([x,y-.151,ht],[.056,.064,zh+.016],WOOD,1.059)
                    g.box([x,y-.156,ht+.137*zh],[size,.072,.082],WOOD,1.092)
                g.box([x,y-.114,ht-zh*.521],[size+.231,.342,.133],STONE,c*rng.uniform(.918,1.138),uvscale=1.442)
                if rng.random()<.719:
                    g.box([x,y-.079,ht+zh*.523],[size+.246,.227,.112],STUCCO,c*rng.uniform(.949,1.08),uvscale=1.675)
                if rng.random()<(.521 if painted else .827):
                    for side in (-1.,1.):
                        tilt=side*rng.uniform(-.377,.036)
                        bx=x+side*size*.711
                        zc=ht+.013
                        col=shade*rng.uniform(.87,1.344)*V([1.883,1.982,2.211])
                        g.box([bx,y-.166,zc],[.387*size,.071,zh*.982],WOOD,col,tilt,uvscale=1.44)
                        if i==1 or k%2==1:
                            g.box([bx,y-.192,zc+zh*.299],[.394*size,.067,.069],WOOD,col*.671,tilt)
                if rng.random()<.092 and h>5.7:
                    g.box([x,y-.31,ht-zh*.492],[size+.132,.317,.311],TILES,roof,uvscale=2.1)
                    for j0 in [-.31,.0,.31]:
                        plant=V([x+j0*size,y-.519,ht-zh*.558])
                        foliage(g,plant,.848,.832,int(rng.choice([PINK,LILAC,OLIVE])),rng.uniform(.826,1.176),rng.uniform(0.,pi),2)
        if rng.random()<.431:
            a=.446*bw
            g.tube([[a,y-.136,.164],[a,y-.136,h-.73],[a,y-.298,h-.352],[a,y-.328,h-.12]],.066,IRON,'795842',7,up=EAST)
            for z in [h*.173,h*.527,h*.826]:g.box([a,y-.091,z],[.156,.204,.071],IRON,'51403a')
    g.origin,g.axes=org,rot
