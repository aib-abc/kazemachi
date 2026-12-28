from clearance import *
import campana as bell
ts=np.linspace(36.0,43.,841)
eye=np.array([view(1,t)[0] for t in ts])
rot=np.array([bell.pendulum(t) for t in ts])
for i,(v,f) in enumerate(bell.ironwork()):
    local=np.einsum('ni,nij->nj',eye-bell.AXLE,rot[:,i])
    dis=sample(local,cKDTree(local),v[f,:3],2.31)
    j=np.argmin(dis)
    print('Bell / clapper:',i,'nearest to camera: %.3f m at %.3f s'%(dis[j],ts[j]),'shape',v.shape, f.shape)
