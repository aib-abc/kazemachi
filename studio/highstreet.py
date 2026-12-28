"""The upper town. Transplant whole houses to buildable hillside terraces.
The main stair corridors keep their original joinery and attached street props.
Every house keeps its original mesh and materials. Steps, foundation courses,
planters and gardens are separate geometry. All survey distances are in metres.
"""
from surface import *
from scipy.ndimage import minimum_filter,maximum_filter
from scipy.spatial import cKDTree
from coast import foliage,tree,petalshelf
from recess import Terrain,coastKeys,sites
from trajectory import route
floorKeys=[[],[7],[7],[16],[27]]
class Plot:
    def __init__(self,d,i):
        self.id=i
        self.h=d
        self.org=V(d['p'])
        self.p=self.org.copy()
        self.sz=V([d['w'],d['d']])
        self.size=self.sz.copy()
        self.yaw=d['a']
        self.rt=rotation(self.yaw)[:2,:2]
        self.win=d['h']
        self.shift='lane'
    def clearance(self,b):
        axes=np.column_stack([self.rt,b.rt])
        distance=abs((self.p[:2]-b.p[:2])@axes)
        need=(np.abs(self.rt.T@axes).T@(self.size+.5)+np.abs(b.rt.T@axes).T@(b.size+.5))*.5
        return float(np.max(distance-need))
    def select(self,n=13,margin=.33):
        return ((coords(n,n)-.5)*(self.size+2.*margin))@self.rt.T+self.p[:2]
    def record(self):
        return dict(key=self.h['key'],begin=self.h['begin'],id=self.id,old=self.org.tolist(),
                    xy_h=self.p.tolist(),size=self.size.tolist(),rz=self.yaw,result=self.shift)
def stock(sc):
    out=[]
    for j,(x,y,z,h,a,*_) in enumerate(sites(sc)):
        p=Plot(dict(p=[x,y,z],w=11.27,d=11.27,h=h,a=a),-10-j)
        p.shift='tower'
        out.append(p)
    # Include the two carved principal stair corridors and their adjoining bridges.
    return out
def isAvenue(sc,key):
    k=int(key[-3:])
    return (sc==3 and k<6) or (sc==4 and (k<6 or 11<=k<17))
class Atlas:
    def __init__(self,sc,root):
        self.sc=sc
        self.rocks=Terrain(root,[coastKeys[sc]])
        self.pier=Terrain(root,floorKeys[sc])
        self.path=route(sc)(np.arange(0.,60.001,.08))[:,:3]
        self.near=cKDTree(self.path)
        xy=[None,(-233.,243.,97.,437.),(-264.,-31.,-113.,342.),(-192.,193.,-258.,125.),(-197.,229.,-259.,131.)][sc]
        self.region=xy
        x0,x1,y0,y1=xy
        x=np.arange(x0,x1,.837);y=np.arange(y0,y1,.837)
        m=np.stack(np.meshgrid(x,y),-1)
        h=self.rocks.at(m)
        diff=maximum_filter(h,17)-minimum_filter(h,17)
        # Work on plateaux. Cliffs stay visible beneath the village.
        keep=(diff<7.7)&(h>12.1)&(h<121.)
        if sc==1:keep&=(m[...,1]>151.)|(np.abs(m[...,0])>138.)
        if sc==2:keep&=(m[...,0]<-113.)|(m[...,1]>265.)
        if sc in (3,4):
            keep&=(m[...,0]<-63.)|(m[...,0]>(61. if sc==3 else 89.))|(m[...,1]<-161.)
        yy,xx=np.nonzero(keep)
        sel=((xx+3*yy)%4==0)&(yy%2==0)
        yy=yy[sel];xx=xx[sel]
        p=m[yy,xx]
        self.sites=np.column_stack([p,h[yy,xx]])
        self.rough=diff[yy,xx]
        self.pilot=self.near.query(self.sites+UP*5.41)[0]
        # Mark thick woodland rather than placing gables through a cypress.
        treeKeys={1:4,2:10,3:19,4:30}
        plants=np.load(root/('part%03d.npz'%treeKeys[sc]))['v']
        wood=plants[plants[:,11]==WOOD,:3]
        self.trees=cKDTree(wood) if len(wood) else None
        self.treeD=self.trees.query(self.sites+UP*3.)[0] if self.trees is not None else np.zeros(len(p))+23.
        # Only the broad candidate search uses the grid. Every chosen site gets
        # a precise vertical intersection survey against the real triangles.
    def scan(self,p,n=15):
        return self.rocks.at(p.select(n,.423))
    def inside(self,p):
        h=self.path-p.p
        xy=h[:,:2]@p.rt
        return np.any((np.max(abs(xy)-p.size*.5,1)<5.)&(h[:,2]<p.win+8.73)&(h[:,2]>-5.97))
    def find(self,p,others,rng):
        op=V([q.p[:2] for q in others])
        clear=cKDTree(op).query(self.sites[:,:2])[0]
        near=self.sites[:,:2]-p.org[:2]
        d2=len3(near).ravel()
        base=d2+2.72*self.rough+1.229*np.maximum(.0,self.sites[:,2]-p.org[2])+.8*abs(self.sites[:,2]-p.org[2])
        base+=.729*np.maximum(0.,clear-17.)
        base+=np.maximum(.0,8.9-self.treeD)*2.945
        valid=(clear>10.63)&(self.pilot>25.)&(self.treeD>4.52)
        if not valid.any():raise RuntimeError('Upper hillside exhausted')
        shortlist=np.flatnonzero(valid)
        score=base[shortlist]-1.79*rng.random(len(shortlist))
        for k in shortlist[np.argsort(score)]:
            p.p=self.sites[k].copy()
            p.yaw=p.h['a']+rng.uniform(-.171,.171)
            p.rt=rotation(p.yaw)[:2,:2]
            p.size=p.sz.copy()
            other=np.nonzero(len3(op-p.p[:2]).ravel()<19.27)[0]
            if any(p.clearance(others[j])<1.22 for j in other):continue
            z=self.scan(p,23)
            relief=z.max()-z.min()
            if relief>7.364 or z.min()<6.6:continue
            high=z.max()
            quay=self.pier.at(p.select(10,.33))
            if np.max(quay)>high+.21:continue
            p.p[2]=high+.224
            if self.inside(p):continue
            p.shift='hillside'
            return
        raise RuntimeError('No terrace found for lot %d'%p.id)
def place(sc,root,atlas,rng):
    hs=json.loads((root/'setback.json').read_text(encoding='utf8'))
    lots=[Plot(d,k) for k,d in enumerate(hs)]
    hold=stock(sc);delay=[]
    def prio(p):
        if isAvenue(sc,p.h['key']):return -1.e9+p.id
        return round(p.h['floor']*100)*100.+p.h['tower']*1000.+atlas.near.query(p.p+UP*p.win)[0]
    for p in sorted(lots,key=prio):
        if isAvenue(sc,p.h['key']):
            hold.append(p);continue
        found=False
        others=[k for k in hold if abs(k.p[0]-p.org[0])<19. and abs(k.p[1]-p.org[1])<19.]
        def free():
            for q in others:
                limit=-.24 if q.id>=0 else .109
                if p.clearance(q)<limit:return False
            return True
        heights=[1.,.936,.876,.818,.731]
        if p.h['through']<.64 and p.h['tower']<3.:
            for shrink in heights:
                p.size=p.sz*shrink
                if not free():continue
                if p.h['floor']>0 or p.h['depth']> -p.win-.46:
                    h=atlas.scan(p)
                    high=h.max()
                    if high>p.org[2]+3.17:continue
                    p.p[2]=max(p.org[2],high+.174)
                if shrink<1.:p.shift='inset'
                if p.p[2]>p.org[2]+.09:p.shift='step'
                found=True;break
        if found:hold.append(p)
        else:delay.append(p)
    print(sc,len(lots),'plots;',len(delay),'hillside',flush=True)
    for p in delay:
        atlas.find(p,hold,rng)
        hold.append(p)
    return lots
def blockbase(g,v,p,atlas,rng):
    if p.shift not in ('hillside','step'):return
    # The bottom of a retaining wall is below the most exposed corner.
    if p.shift=='step':low=p.org[2]-.428
    else:
        ground=atlas.rocks.at(p.select(17,.912))
        low=max(p.p[2]-11.42,float(ground.min())-.659)
    ht=p.p[2]-low
    w,d=p.size
    g.local(p.p,p.yaw);v.local(p.p,p.yaw)
    g.box(-UP*(ht*.5+.029),[w+1.421,d+1.417,ht],STONE,rng.uniform(.857,1.018),uvscale=4.137)
    g.box(-UP*.143,[w+1.738,d+1.749,.293],STUCCO,1.046,uvscale=4.93)
    for b in [-1.,1.]:
        for a in [-1.,1.]:
            u=EAST*b*(w*.5+.437)+NORTH*a*(d*.5+.451)
            g.box(u-UP*ht*.56,[.749,.723,ht*.963],STONE,.991,uvscale=3.21)
            g.box(u-UP*.324,[.808,.819,.181],STUCCO,1.075,uvscale=1.84)
        # Narrow planters on the two corners of each entrance balcony.
        anchor=EAST*b*(w*.5-.712)-NORTH*(d*.5+.403)
        g.box(anchor+UP*.241,[1.379,.59,.561],TILES,.928,uvscale=.918)
        g.box(anchor+UP*.552,[1.483,.668,.099],STONE,1.104,uvscale=1.198)
        for i in range(3):
            q=anchor+EAST*(.456*(i-1))+UP*.411-NORTH*.131
            foliage(v,q,1.03,1.073,OLIVE,.931,rng.uniform(.0,pi),2)
            foliage(v,q+UP*.239,.711,.853,rng.choice([LILAC,PINK]),1.029,rng.uniform(.0,pi),3)
    # Slender stairs or an iron-bound door in the buttressing tier on the downhill side.
    y=-(d*.5+.73)
    dz=atlas.rocks.at([[*(p.p[:2]+p.rt@[0.,y-1.87])]])[0] if p.shift=='hillside' else p.org[2]
    drop=p.p[2]-max(dz,low)
    if drop<1.93:
        n=max(1,round(drop/.19))
        for j in range(n):
            h=ht-(j+.391)*drop/n
            g.box([0.,y-.267*(j+.5),-ht+h*.5],[1.844,.294,h],STONE,1.131,uvscale=2.43)
    else:
        for k in range(8):
            g.box([-.714+(k+.5)*.18,y,-1.597],[.173,.182,2.397],WOOD,.812+.108*sin(k*5.71),uvscale=.978)
        for z in [-.78,-2.23]:
            g.box([0.,y-.112,z],[1.568,.068,.092],IRON,'42352d')
        g.box([0.,y-.062,-.342],[1.907,.339,.33],STONE,1.13)
    g.local();v.local()
def adapt(arr,p):
    a=arr[p.h['begin']:p.h['end']]
    if p.shift=='lane':return
    rot=rotation(p.h['a'])
    scale=V([*(p.size/p.sz),1.])
    new=rotation(p.yaw)
    a[:,:3]=((a[:,:3]-p.org)@rot*scale)@new.T+p.p
    a[:,3:6]=unit((a[:,3:6]@rot/scale)@new.T)
def supplement(sc):
    w=World(sc)
    file=w.root/'world.json'
    cfg=json.loads(file.read_text(encoding='utf8'))
    cfg['groups']=[x for x in cfg['groups'] if not x['key'].startswith('upland')]
    rng=np.random.default_rng(27729+sc*8461)
    atlas=Atlas(sc,w.root)
    lots=place(sc,w.root,atlas,rng)
    g=Shape('上城 · 石砌护坡与步道')
    v=Shape('上城 · 迎风花台')
    for p in lots:
        blockbase(g,v,p,atlas,rng)
    bykey=defaultdict(list)
    for x in lots:bykey[x.h['key']].append(x)
    for d in cfg['groups']:
        key=d['key'].replace('facade','part')
        if key not in bykey:continue
        if all(h.shift=='lane' for h in bykey[key]):continue
        a=np.load(w.root/(key+'.npz'))
        ver=a['v'];ids=a['f']
        for p in bykey[key]:
            adapt(ver,p)
        new=key.replace('part','facade')
        np.savez(w.root/(new+'.npz'),v=ver,f=ids)
        d.update(key=new,low=ver[:,:3].min(0).tolist(),high=ver[:,:3].max(0).tolist())
    w.groups=cfg['groups']
    w.save(g,'pier',key='upland00')
    w.save(v,'plant',key='upland01',collision=False)
    cfg['groups']=w.groups
    temp=file.with_suffix('.tmp.json')
    temp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    temp.replace(file)
    rec=[p.record() for p in lots]
    sample=lotgrid2(lots,22)
    against=atlas.rocks.at(sample)
    risk=(against>V([x.p[2]+x.win-.12 for x in lots])[:,None,None]).any((1,2))
    print(Counter(x.shift for x in lots),'conflicts',sum(risk),flush=True)
    for p in np.array(lots)[risk][:10]:
        print(' Unexpected conflict',p.id,p.p,p.shift,p.h['depth'])
    (w.root/'buildings.json').write_text(json.dumps(rec,ensure_ascii=False),encoding='utf8')
def lotgrid2(hs,n=13):return V([h.select(n,.308) for h in hs])
from collections import Counter,defaultdict
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or range(1,5)):supplement(sc)

