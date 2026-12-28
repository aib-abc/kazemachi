"""Nine over-street bridges, eighteen landings. Ridge roofs, latches,
linen-dyed paint and ceramic flower troughs are in the same world as the stairs."""
from surface import *
from coast import foliage
from lanes import road,width,grade
from town import joinery,tiles
# y, clearance and the two meeting eaves relative to the stone bridge.
tables={
 3:[(-80.,8.24,3.6,.4),(-34.61,7.04,2.9,5.2),(3.67,7.94,6.3,.56)],
 4:[(-89.,7.16,2.,3.24),(-44.,8.11,-2.9,2.1),(-18.,6.939,-2.,1.3)],
 6:[(77.61,7.241,-1.5,-2.9),(48.96,7.332,2.3,4.5),(-1.1,8.346,-1.5,-2.1)]}
def stairhead(g,v,x,y,z,which,roof,reach,rng):
    # +y into the house, -y towards the bridge.
    yaw=-pi*.5*which
    p=V([x,y,z])
    g.local(p,yaw);v.local(p,yaw)
    tone=V([.998,rng.uniform(.892,.982),rng.uniform(.761,.947)])
    colour=V(rng.choice([[.436,.72,.728],[.752,.492,.36],[.698,.815,.776],[.714,.399,.227]]))
    porch=roof<2.71
    w=2.526
    d=3.47 if porch else 1.74
    edge=-reach
    top=2.71
    lo=min(-.286,roof-.561)
    g.box([0.,edge+d*.5,.5*(lo+top)],[w,d,top-lo],STUCCO,tone,uvscale=2.89)
    g.box([0.,edge+d*.5,-.168],[w+.259,d+.144,.293],STONE,.973,uvscale=3.31)
    for b in [-1.,1.]:
        for q in range(5):
            g.box([b*(w*.5-.081),edge-.036,(q+.5)*.52],[.231 if q%2 else .327,.188,.501],STONE,rng.uniform(.86,1.136),uvscale=1.28)
        # Timber landing posts collared in brass and paint.
        a=V([b*1.226,edge-.123,.0])
        g.box(a+UP*.628,[.112,.103,1.318],IRON,'34352e')
        g.box(a+UP*1.189,[.172,.167,.099],GOLD,'b7854b')
        g.ellipse(a+UP*1.313,[.081,.081,.121],GOLD,'d49c5a',N=5)
        if lo< -1.039:
            g.beam(a-UP*.331,a+NORTH*.694-UP*1.317,.172,.174,WOOD,.84)
    # Two cedar leaves with stone architraves, ironwork and ring handles.
    g.box([0.,edge-.096,.043],[1.721,.518,.133],STONE,1.123,uvscale=1.96)
    g.box([0.,edge-.053,1.141],[1.488,.152,2.098],WINDOW,'191d21')
    for b in [-1.,1.]:
        g.box([b*.784,edge-.157,1.198],[.171,.271,2.176],STONE,1.083,uvscale=1.673)
        g.box([b*.34,edge-.123,1.117],[.657,.122,2.067],WOOD,colour,uvscale=1.974)
        for k in range(3):
            g.box([b*(.121+.217*k),edge-.192,1.136],[.196,.076,1.968],WOOD,colour*rng.uniform(.84,1.197),uvscale=1.419)
        for h in [.343,1.822]:
            g.box([b*.43,edge-.245,h],[.549,.043,.067],IRON,'302821')
            for u in [.211,.615]:
                g.tube([V([b*u,edge-.26,h]),V([b*u,edge-.298,h])],.026,GOLD,'ad7847',6,up=UP)
        handle=V([b*.138,edge-.239,1.148])
        g.ellipse(handle,[.078,.061,.078],GOLD,'c69245',N=5)
        theta=np.linspace(.0,TAU,12)[:,None]
        g.tube(handle-UP*.096-NORTH*.043+(np.sin(theta)*EAST+np.cos(theta)*UP)*.09,.012,IRON,'574529',6,up=NORTH)
    g.box([0.,edge-.146,2.241],[1.851,.369,.211],STUCCO,1.113)
    g.box([0.,edge-.136,2.388],[2.063,.394,.094],STONE,1.033)
    if porch:
        g.local(p+rotation(yaw)@(NORTH*(edge+.5*d)),yaw+pi*.5)
        tiles(g,d+.052,w+.142,top,.634,V([.886,.823,.795])*rng.uniform(.837,1.196),2,rng)
        g.local(p,yaw)
        g.tube([[0.,edge-.139,2.852],[0.,edge-.251,2.852]],.166,WINDOW,'3f3534',12,up=UP)
        g.ellipse([0.,edge-.237,2.851],[.088,.023,.088],GOLD,'dfb572',N=5)
    else:
        for j in range(11):
            loc=(j-5)*.234
            g.beam([loc,edge+.147,2.768],[loc,edge-.473,2.573],.23,.104,TILES,rng.uniform(.848,1.126))
            g.tube([[loc-.112,edge+.127,2.831],[loc-.112,edge-.536,2.623]],.084,TILES,1.,7,up=UP)
        g.box([0.,edge-.412,2.51],[2.541,.112,.097],WOOD,.88)
    if lo< -2.118:
        joinery(g,0.,edge-.037,-1.114,.622,.971,colour,kind=0,detail=2)
    if roof<1.934 and porch:
        # A shutter high on the side of the roof room.
        for b in [-1.,1.]:
            g.local(p+rotation(yaw)@V([b*w*.5,edge+1.697,0.]),yaw+b*pi*.5)
            joinery(g,0.,-.019,1.562,.833,.91,colour,kind=0,detail=2)
    g.local();v.local()
def spanning(g,v,sc,code,y,top,el,er,rng):
    z=grade(y,sc)+top+1.2885
    x=road(code,y);w=width(code,y)+.129
    for b,h in [(-1.,el),(1.,er)]:
        r={(4,-44.,1.):1.171,(6,48.96,-1.):1.076,(3,-80.,1.):.911}.get((code,y,b),.749)
        stairhead(g,v,x+b*w,y,z,b,h,r,rng)
    # A warm limestone pavement, gutters and wall-mounted flower boxes.
    for j in range(11):
        loc=x+w*(j-5)*.164
        for k in [-.927,0.,.927]:
            g.box([loc,y+k,z+.016],[w*.164-.014,.916,.053],STONE,rng.uniform(.99,1.236),uvscale=1.772)
    for b in [-1.,1.]:
        o=V([x,y+1.247*b,z])
        g.box(o+UP*.37,[w*2.-1.,.058,.049],IRON,'382f25')
        for c in [-1.,1.]:
            a=o+EAST*c*w*.378
            g.box(a+UP*.651+NORTH*b*.147,[1.443,.363,.311],TILES,.928,uvscale=.947)
            g.box(a+UP*.823+NORTH*b*.147,[1.538,.407,.104],STUCCO,1.013)
            for f in [-.537,.0,.489]:
                pt=a+UP*.743+NORTH*b*.248+EAST*f
                foliage(v,pt,.731,.554,OLIVE,rng.uniform(.671,.913),rng.uniform(0.,pi),3)
                foliage(v,pt+NORTH*b*.049,.682,.677,PINK if sc==3 else LILAC,1.16,rng.uniform(0.,pi),3)
                if f>0.:
                    foliage(v,pt+NORTH*b*.218-UP*.48,.429,.746,OLIVE,.918,rng.uniform(.0,pi),3)
def landings(sc):
    w=World(sc);f=w.root/'world.json'
    cfg=json.loads(f.read_text(encoding='utf8'))
    w.groups=[d for d in cfg['groups'] if not d['key'].startswith('landing')]
    g=Shape('拱廊 · 门楼、石铺及五金');v=Shape('拱廊 · 陶盆和垂花')
    rng=np.random.default_rng(73327+sc*137)
    for code in ([3] if sc==3 else [4,6]):
        for args in tables[code]:spanning(g,v,sc,code,*args,rng)
    w.save(g,'town',key='landing00')
    w.save(v,'plant',key='landing01',collision=False)
    cfg['groups']=w.groups
    tmp=f.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(f)
if __name__=='__main__':
    for sc in [3,4]:landings(sc)
