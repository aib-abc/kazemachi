"""Directional light on the offshore islands, town, ships, rigging and wings.

The outer shadow fields stay fixed in the direction of the sun, while the
innermost field follows the camera in exact texel increments. Projecting
ship and wing trajectories onto the light's basis bounds the animated field
for the entire shot. Fine penumbrae survive even in overhead establishing views.
"""
import math
import numpy as np
import render,landfall
from ships import sailpose

def envelope(frame):
    sc=frame.sc
    basis=np.asarray([frame.sunX,frame.sunY,frame.sun],dtype='f8')
    bounds=[]
    def include(p,r):
        q=basis@np.asarray(p,dtype='f8')
        bounds.extend([q-r,q+r])
    for d in frame.cfg['moorings']:
        for t in (0.,60.):include(sailpose(d,t)[0],max(12.,d[3]*1.72))
    companion=not getattr(frame,'original_route',False)
    if sc==1 and companion:
        for t in (0.,60.):include(landfall.skiff(t)[0],10.)
    if sc==2 and companion:
        for j in range(6):
            for t in (0.,60.):include(landfall.reach(j,t)[0],landfall.distant(j)[3]*1.73)
    if sc==5:
        from beasts import dragon_path
        follow=landfall.dragon if companion else dragon_path
        for t in np.linspace(15.,60.,181):include(follow(t)[0],24.)
    # Include all occupied streets and the main bell.
    for d in frame.cfg['groups']:
        if d['kind'] in ('street','tower','pier','bridge'):
            for p in (d['low'],d['high']):include(p,27.)
    lo=np.min(bounds,0);hi=np.max(bounds,0)
    origin=.5*(lo+hi)@basis
    side=(hi-lo+24.)*1.11
    dw=max(side[0],side[2]*.45)
    dh=side[1]
    W=64*math.ceil(dw/64.);H=64*math.ceil(dh/64.)
    return tuple(map(float,origin))+(float(W),),W/H,(W,H)
def start(frame,full):
    ctx=frame.ctx
    # Shadow-only programs can reuse the leaf cutout atlas.
    frame.textures['foliageMap'].use(frame.bind['foliageMap'])
    extended=(0.,90.,52.,(2532. if frame.sc!=5 else 3168.))
    horizon=(0.,0.,88.,6176.)
    wide,yFactor,(width,height)=envelope(frame)
    cap=8192 if full else 3072
    scale=min(8. if full else 4.,cap/max(width,height))
    wh=tuple(64*math.ceil(s*scale/64) for s in (width,height))
    frame.boatProjection=wide
    frame.boatScale=yFactor
    unit=render.clamp(ctx.depth_texture(wh))
    unit.compare_func='<='
    unit.filter=render.gl.LINEAR,render.gl.LINEAR
    frame.boatShadows=ctx.framebuffer(depth_attachment=unit)
    for name,tx in (('shadowBanks',render.Frame.depth(frame,extended,8192 if full else 3072)),
                    ('shadowIsles',render.Frame.depth(frame,horizon,8192 if full else 3072)),
                    ('shadowFleet',unit)):
        frame.bind[name]=max(frame.bind.values())+1
        frame.textures[name]=tx
    for prog in (frame.ob,frame.sea):
        render.uni(prog,cascadeBanks=extended,cascadeIsles=horizon,fleetField=wide,fleetScale=yFactor,
                   atlasStride=(1.118/wh[0],1.118/wh[1]),**frame.bind)
    assert max(frame.bind.values())<ctx.info['GL_MAX_TEXTURE_IMAGE_UNITS']
    print('Remote light',height,width,wh,len(frame.bind),'maps',ctx.error,flush=True)
def update(frame,t):
    frame.boatShadows.use()
    frame.boatShadows.clear(depth=1.)
    frame.ctx.enable_only(render.gl.DEPTH_TEST)
    render.uni(frame.sdp,ortho=frame.boatProjection,t=float(t),shadowAspect=frame.boatScale-1.)
    for ob in frame.vessel:ob.draw(frame.sdp,True)
    for ob in frame.actors:ob.draw(frame.sdp,True)
    render.uni(frame.sdp,shadowAspect=0.)
    frame.ctx.disable(render.gl.DEPTH_TEST)
