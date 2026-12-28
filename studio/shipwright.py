"""Carved strakes, topmasts, reef points, capstan, lanterns and stern carving.
Everything is local to its own ship and follows the measured heave and roll.
Dimensions here are for the eleven-metre mould, like the original hull.
"""
from surface import *
from ships import craft,outfitting,sailpose
def carving(name,seed):
    g=Shape(name);brass='d8a557';bright='f4cf80';gun='453629';green='3b6a6b'
    rng=np.random.default_rng(int(seed*171+.5))
    def line(a,b,t=.013,m=ROPE,c='765439'):
        g.tube([a,b],t,m,c,6)
    def band(p,r,t,w=EAST,d=NORTH,m=GOLD,c=brass,n=19):
        th=np.linspace(.0,TAU,n)[:,None]
        g.tube(p+r*(w*np.cos(th)+d*np.sin(th)),t,m,c,6,up=unit(np.cross(w,d)))
    def lantern(p,s):
        # Six-paned, stepped copper housings with recessed yellow glass.
        g.tube([p+UP*x*s for x in [-.041,.0,.014,.089,.13,.149,.161,.174,.233,.264,.279,.293,.328,.334]],
               V([.017,.024,.021,.017,.025,.061,.068,.062,.036,.067,.074,.066,.022,.013])*s,GOLD,brass,9,up=NORTH)
        g.tube([p+UP*x*s for x in [.174,.266]],V([.057,.064])*s,LAMP,'f8c365',6,up=NORTH)
        for j in range(6):
            k=rotation(j*pi/3.)@EAST
            line(p+(UP*.158+k*.063)*s,p+(UP*.276+k*.07)*s,.005*s,IRON,gun)
        g.ellipse(p+UP*.34*s,[.023*s]*3,GOLD,bright,N=5)
    def width(u):return 2.145*(1.-u*u)**.79*(1.-.099*u)
    def rim(u):return 2.145*(.531+.14*u*u+.043*u**3+.27*smooth(-.39,-.91,u))
    # Raised brass mouldings and lap-strake wales.
    for sig in [-1.,1.]:
        def shell(u,z=0.,f=1.):
            return V([u*5.55,sig*width(u)*f,rim(u)+z])
        for z,wid,th,m,c in [(-.097,1.021,.027,GOLD,brass),(-.433,.987,.024,GOLD,'b48452'),(-.54,.947,.058,WOOD,.598)]:
            g.tube([shell(u,z,wid) for u in np.linspace(-.94,.931,49)],th,m,c,7)
        for i,u in enumerate(np.linspace(-.634,.667,14)):
            p=shell(u,-.27,1.008)
            g.ellipse(p,[.083,.021,.079],WINDOW,'263737',N=5)
            band(p+NORTH*.019*sig,.084,.011,EAST,UP,GOLD,brass,13)
        # Carved transom rail and leaf scrolls.
        for j in range(9):
            u=-.836+.024*j
            p=shell(u,-.303,1.009)
            g.ellipse(p,[.054,.061,.084],GOLD,brass,N=4)
        for j in range(21):
            u=-.958+.859*j/20
            if -.602<u<-.287:continue
            p=shell(u,.0,.979)
            line(p,p+UP*.403,.018,WOOD,.84)
            band(p+UP*.23,.056,.01,EAST,UP,IRON,gun,9)
        for x in [-1.,1.]:
            p=V([x*.334-3.983,sig*.891,2.103])
            lantern(p,.981 if x>0 else 1.371)
        for j in range(4):
            x=-4.477+.308*j
            g.box([x,sig*.885,1.793],[.198,.071,.268],WINDOW,'466375')
            for dx in [-.108,.0,.108]:
                g.box([x+dx,sig*.927,1.801],[.031,.033,.281],GOLD,brass)
            for dz in [-.136,.011,.147]:g.box([x,sig*.932,1.795+dz],[.247,.034,.023],GOLD,brass)
        line([-4.711,sig*.918,1.663],[-3.413,sig*.918,1.663],.036,GOLD,brass)
        # Anchor hanging below the forechain, with swept flukes and an iron stock.
        a=V([2.931,1.703*sig,1.273])
        bs=V([.066,.13*sig,-.61])
        A=unit([1.,-.516*sig,0.])
        line(a,a+bs,.028,IRON,'534a3e')
        g.tube([a+bs+A*.3+UP*.19,a+bs+A*.22,a+bs,a+bs-A*.22,a+bs-A*.3+UP*.19],.027,IRON,'524b42',7)
        line(a+bs*.214+A*.179,a+bs*.214-A*.179,.031,WOOD,.782)
        g.tube([a,a+V([-.04,.0,.311]),a+V([-.171,-.192*sig,.394])],.021,ROPE,'b49369',6)
        # Forecastle stores, treaded ladder and planks between the stern railings.
        for i in range(5):
            x=-3.654+.167*i
            g.box([x,sig*.952,1.936-.139*i],[.176,.339,.053],WOOD,1.216)
        a=V([4.12,.529*sig,1.321])
        lantern(a,1.084)
        line(a-UP*.177,a,.054,WOOD,1.126)
        line([4.211,.977*sig,1.537],[6.823,.061*sig,1.709],.019,GOLD,brass)
        for j in range(5):
            u=j*.172
            head=V([5.17+.983*u,.287*sig*(1.-u),1.65+.173*u])
            g.ellipse(head,[.071,.044,.069],GOLD,brass,N=5)
    # The figurehead is an ivory gull with a pair of carved bronze wings.
    o=V([5.618,0.,1.284])
    g.tube([o+EAST*x+UP*y for x,y in [(-.649,-.189),(-.343,-.186),(-.147,-.101),(.011,.034),(.138,.239),(.217,.321),(.343,.267)]],
           [.036,.068,.093,.087,.068,.071,.018],GOLD,bright,9,up=NORTH)
    for sig in [-1,1]:
        a=o+UP*.117
        for j in range(7):
            g.tube([a,a+NORTH*.238*sig-EAST*.137+UP*.127,a+NORTH*(.291+j*.028)*sig-EAST*(.469+j*.023)+UP*(.182+j*.047)],
                   [.046,.057,.004],GOLD,bright if j%2 else brass,6,up=EAST)
    # Capstan with six handspikes, a compass and a stack of stowed cable.
    p=V([3.769,-.027,1.216])
    g.tube([p+UP*z for z in [-.094,.093,.116,.236,.258,.286,.319,.379]],[.176,.159,.141,.129,.121,.178,.172,.014],WOOD,1.07,14,up=EAST)
    for j in range(3):
        d=rotation(j*pi/3+.317)@EAST
        line(p+UP*.286-d*.421,p+UP*.286+d*.421,.024,WOOD,.91)
    for j in range(3):band(p+UP*(.122+.046*j),.151,.024,m=ROPE,c='e6c592')
    for j in range(6):
        p=V([-2.323+j*.163,0.,1.822])
        g.box(p,[.132,.649,.056],WOOD,.932)
    for sx in [-1.,1.]:
        line([-2.508,sx*.368,1.876],[-1.361,sx*.368,1.876],.033,GOLD,'c19552')
    # Per-mast pulleys, trestletrees, crows' nests, ladders and footropes.
    for k,(x,h) in enumerate([(-3.23,6.27),(-.48,9.051),(2.61,7.4)]):
        p=V([x-.14,.0,h*.804])
        for delta in [.053,.277]:band(p+UP*delta,.384,.021,m=WOOD,c=1.126)
        for j in range(12):
            pt=p+.384*V([cos(j*pi/6),sin(j*pi/6),0.])
            line(pt,pt+UP*.277,.013,IRON,gun)
        for b in [-1.,1.]:
            for zz,wd in [(.936,1.446),(.693,2.051),(.44,2.391)]:
                end=V([x-.081,wd*b,h*zz])
                # Bronze-rimmed blocks at all eighteen yard arms.
                band(end-NORTH*b*.113,.053,.013,EAST,UP,GOLD,brass,11)
                g.tube([end+b*NORTH*a for a in [-.081,.017,.073]],[.051,.059,.013],GOLD,brass,7)
                g.tube([end-UP*.049,end-NORTH*b*.41*wd-UP*.211,V([x-.081,.0,h*zz-.043])],.012,ROPE,'483d36',5,up=EAST)
                if zz>.65:
                    for j in range(6):
                        a=V([x-.08,wd*b*(.12+.121*j),h*zz])
                        band(a,.06,.011,EAST,UP,ROPE,'ceb284',9)
                else:
                    for j in range(8):
                        a=V([x-.057,wd*b*(.096+.099*j),h*zz-.061])
                        band(a,.119,.015,EAST,UP,ROPE,'836643',11)
                line(end-NORTH*b*.138,[x-.661,b*1.562,1.461],.011,ROPE,'5c4d46')
            # Six belaying pins on a hardwood rack.
            p=V([x-.261,b*1.518,1.473 if k!=0 else 1.721])
            g.box(p,[.689,.16,.093],WOOD,.751)
            for q in range(6):
                a=p+.111*(q-2.5)*EAST
                line(a-UP*.057,a+UP*.123,.026,GOLD,brass)
    return g.finish()
def refit(sc):
    w=World(sc);cfg=w.root/'world.json'
    data=json.loads(cfg.read_text(encoding='utf8'))
    for d in data['groups']:
        if d['kind']!='boat' or d['params'][4]!=2:continue
        p=d['params'];L=p[3];seed=p[6];key=d['key']
        # Rebuild from the original design and append only the outfit layer.
        hull=Shape(d['name']);craft(hull,L,2,seed,1);outfitting(hull,L,2,seed)
        stock=hull.n
        more=carving(d['name'],seed)
        hull.copy(more,scale=L/11.)
        v,f=hull.finish()
        old=np.load(w.root/(key+'.npz'))['v']
        assert np.allclose(old[:stock,:3],v[:stock,:3],atol=.00007)
        np.savez(w.root/(key+'.npz'),v=v,f=f)
        d.update(count=len(v),triangles=len(f),low=v[:,:3].min(0).tolist(),high=v[:,:3].max(0).tolist())
        print(sc,d['name'],stock,'=>',len(v),'vertices',len(f),'faces',flush=True)
    tmp=cfg.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(cfg)
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or [1,5]):refit(sc)
