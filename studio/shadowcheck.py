"""Read back moving light atlas and compare offsets to world-space positions."""
from render import *
ctx=make_context()
f=Frame(ctx,3,684,1216)
for t in [55,55.2]:
    p=f.rgb(t)
    print('bind',f.bind)
    for shader in [f.sea,f.ob,f.sdp]:
        for name in ['movingField','ortho','offset','sx','sy','sun','shadowMoving','t','rotation']:
            if name in shader:print(name,np.round(shader[name].value,4))
    src=np.frombuffer(f.textures['shadowMoving'].read(),np.float32).reshape(2560,2560)
    n,l,stats,centers=cv2.connectedComponentsWithStats((src<.999).astype('uint8'))
    frame=V(f.sea['movingField'].value)
    for j in np.argsort(-stats[:,4])[:14]:
        if j==0:continue
        q=centers[j]/2560-.5
        vec=frame[:3]+frame[3]*(q[0]*f.sunX+q[1]*f.sunY)
        a=vec-f.sun*vec[2]/f.sun[2]
        print('region',stats[j],np.round(a,2))
    print('boat',[(x.d['name'],x.pos.round(1)) for x in f.vessel[:6]])
    cv2.imwrite('check/shad%d.png'%int(t*10),p[:,:,::-1])
    print(ctx.error)
    f.moving_Shadow=lambda *a:(f.moving.use(),f.moving.clear(depth=1.))
    p=f.rgb(t);cv2.imwrite('check/noshad%d.png'%int(t*10),p[:,:,::-1])
    break
