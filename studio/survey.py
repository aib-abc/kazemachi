"""Navigation checks. Conservatively extrude each ship's hull, yardarms, sails
and spars along the whole tack. Test this swept region against the waterline
height field and the other moving boats before saving any displaced anchors."""
import cv2,moderngl as gl
from trajectory import route
from render import make_context
from surface import *
from ships import sailpose
def map_floor(ctx,cfg,ctr,extent,n,top=False):
    vs="""#version 430
    in vec3 p; out float elev;
    uniform vec3 region;
    void main(){
        elev=p.z;
        gl_Position=vec4((p.xy-region.xy)*(2./region.z),clamp(p.z/450.,-.98,.98),1.);
    }"""
    fs="""#version 430
    uniform int solid;
    in float elev;
    out float z;
    void main(){
        if(elev<-.315 && solid!=2)discard;
        z=solid==1?0.:elev;
    }"""
    pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
    depth=ctx.depth_renderbuffer((n,n))
    target=ctx.texture((n,n),1,dtype='f2')
    fb=ctx.framebuffer([target],depth);fb.use()
    if top:fb.clear(-512,depth=0)
    else:fb.clear(512,depth=1)
    ctx.enable_only(gl.DEPTH_TEST)
    ctx.depth_func='>=' if top else '<='
    pr['region'].value=(*map(float,ctr),float(extent))
    for d in cfg['groups']:
        if d['kind'] in ('boat','plant','surf') or min(d['low'][2],d['high'][2])>180:continue
        if d['kind']=='far' and not ('海蚀崖' in d['name'] or '海天线' in d['name']):continue
        v,f=load_geo(cfg['scene'],d)
        pr['solid'].value=2 if top else int(d['kind'] in ('rock','pier','far','town','street') and '天然桥' not in d['name'])
        vb=ctx.buffer(np.ascontiguousarray(v[:,:3]));ib=ctx.buffer(f)
        vao=ctx.vertex_array(pr,[(vb,'3f','p')],ib)
        vao.render()
        vao.release();vb.release();ib.release()
        del v,f
    result=np.frombuffer(target.read(),np.float16).reshape(n,n).astype('f4')
    fb.release();depth.release();target.release();pr.release()
    if top:return result
    return cv2.erode(result,np.ones((5,5),np.uint8))
def hull(p,step=.315):
    x,y,yaw,L,kind,speed,seed=p
    lo,hi=-.55*L,L*(.54 if kind==0 else .67)
    w=({0:.36,2:.28}.get(kind,.235))*L
    xx,yy=np.mgrid[lo:hi+step:step,-w:w+step:step]
    u=xx/L;v=np.abs(yy/L)
    b=(.195 if kind==2 else .173)
    beam=b*np.clip(1.-(u*1.845)**2,0.,1.)**.72+.039
    if kind==0:beam=np.maximum(.35*(np.abs(u)<.222),beam)
    if kind==2:beam=np.maximum(beam,.259*(np.abs(u)<.366))
    mask=(v<beam)|((v<.057)&(kind!=0))
    h=.206+0.*xx
    if kind==2:h=np.where((np.abs(u)<.366)&(v<.255),.93,h)
    if kind in (1,3):
        h=np.where((np.abs(u-.013)<.094)&(v<.178),1.335,h)
        h=np.where(v<.159,np.maximum(h,1.256-np.abs((u-.033)*1.87)),h)
    return xx[mask],yy[mask],h[mask]*L+.57
def swept(p,s):
    x,y,yaw,L,kind,speed,seed=p
    xx,yy,h=hull(p,max(.24,s*1.06))
    t=np.linspace(0,60,max(6,1+int(abs(speed)*60/.46)))
    d=V([cos(yaw),sin(yaw)])
    a=yaw+.034*np.sin(.377*t+seed)
    u=np.cos(a[:,None]);v=np.sin(a[:,None])
    return (u*xx-v*yy+d[0]*speed*t[:,None]).astype('f4'),(v*xx+u*yy+d[1]*speed*t[:,None]).astype('f4'),h
def candidates(scale):
    yield V([0.,0.])
    for r in (1.3,2.4,3.6,5.3,7.5,10.,13.,16.,20.,24.,29.,35.,42.,49.,57.,66.,79.,99.,122.):
        for ang in np.linspace(0,TAU,16 if r<20 else 24,endpoint=False):
            yield V([sin(ang),cos(ang)])*r*scale
def run(ctx,sc,write=True):
    root=Path('work/area%d'%sc)
    cfg=json.loads((root/'world.json').read_text(encoding='utf8'))
    ships=[g for g in cfg['groups'] if g['kind']=='boat']
    n=4608
    ctr=V([0.,{1:0.,2:175.,3:221.,4:240.,5:466.}[sc]])
    extent=1111.
    step=extent/n
    chart=map_floor(ctx,cfg,ctr,extent,n)
    report=[]
    paths=[]
    tc=np.linspace(0.,60.,1201)
    eye=route(sc)(tc)[:,:3]
    if sc==5:
        from beasts import dragon_path
        dragon=np.array([dragon_path(t)[0] for t in tc])
    ts=np.linspace(0,60,121)[:,None]
    for j,g in enumerate(ships):
        p=g['params'].copy()
        x,y,yaw,L,style,speed,seed=p
        delta=V([cos(yaw),sin(yaw)])*speed
        qx,qy,qh=swept(p,step)
        at=V([x,y])
        cause=''
        for z,shift in enumerate(candidates(1.)):
            where=at+shift
            path=where+ts*delta
            if np.max(np.abs(path-ctr))>extent*.5-.78*L:continue
            if any(np.min(((path-a)**2).sum(1))<(.545*(other+L)+1.11)**2 for a,other in paths):
                if not z:cause='traffic'
                continue
            if z:
                c=where+tc[:,None]*delta
                if np.any((((eye[:,:2]-c)**2).sum(1)<(.694*L+2.1)**2)&(eye[:,2]<1.34*L+2.3)):continue
                if sc==5 and np.any((((dragon[:,:2]-c)**2).sum(1)<(.73*L+14.)**2)&(dragon[:,2]<1.34*L+14.)):continue
            hullpi=((path-ctr+extent*.5)/step).astype(np.int32)
            if np.any(chart[hullpi[:,1],hullpi[:,0]]<.18*L+.4):
                if not z:cause='landfall'
                continue
            ii=((qx+(where[0]-ctr[0]+extent*.5))/step).astype(np.int32)
            jj=((qy+(where[1]-ctr[1]+extent*.5))/step).astype(np.int32)
            if np.any(chart[jj,ii]<qh):
                if not z:cause='coast / clearance'
                continue
            break
        else:raise ValueError((j,p))
        if z:
            report.append(dict(id=j+1,name=g['name'],reason=cause,old=p[:2],new=where.tolist(),offset=round(float(len3(shift)[0]),3)))
            print('%02d %s: (%.2f,%.2f) -> (%.2f,%.2f) %s'%(j+1,g['name'],x,y,*where,cause))
        paths.append((path,L))
        p[:2]=where.tolist()
        g['params']=p
        cfg['moorings'][j]=p
    if write and report:
        (root/'navigation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
        (root/'world.json').write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    print('Scene',sc,'verified',len(ships),'ships,',len(report),'changes',flush=True)
if __name__=='__main__':
    ctx=make_context()
    for i in sys.argv[1:]:
        if i.isdigit():run(ctx,int(i),'--dry' not in sys.argv)
    ctx.release()
