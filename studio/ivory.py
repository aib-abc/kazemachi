"""The fossil architecture of the bay. All surfaces are closed or embedded,
including the unseen back and undersides of the spines and arcades."""
from surface import *
def tooth(g,a,b,c,w,d=None,sides=12,rings=11,organ=.047,seed=0,c0=1.,oval=.74):
    # A pointed, organically ridged process with a flared shoulder and a tapered tip.
    a,b,c=V(a),V(b),V(c)
    z=V([[0.],[.061],[.16],[.32],[.5],[.68],[.81],[.9],[.968],[.999]]) if rings==10 else np.linspace(0.,1.,rings)[:,None]
    pts=(1.-z)**2*a+2.*(1.-z)*z*b+z**2*c
    f=z.ravel()
    r=np.interp(f,[0,.12,.28,.56,.78,.91,.985,1.],[1.,.92,.68,.52,.332,.188,.064,.019])
    r*=1.+.053*np.cos(f*18.+seed)*np.sin(f*pi)
    shade=np.interp(f,[0,.15,.41,1.],[.66,.83,1.02,.951])
    g.tube(pts,w*r,BONE,V(c0)*shade[:,None,None],sides,uvlen=max(1.,np.linalg.norm(c-a)/(w*3.)),up=NORTH if abs(unit(c-a)@NORTH)<.91 else EAST,squash=oval,rough=organ,phase=seed)
def arc(g,rx,rz,z0=2.,thick=4.9,count=31,seed=51,spires=1.,reach=1.,offset=0.,detail=1.):
    rng=np.random.default_rng(seed)
    eroded=(rx>45.)
    # Analytic centre line; a circumferential seam and bolsters meet at each joint.
    def axes(a):
        x,y,z=rx*np.sin(a),offset*np.cos(2.51*a),z0+rz*np.cos(a)
        t=unit([rx*cos(a),-offset*2.51*sin(2.51*a),-rz*sin(a)])
        n=unit(np.cross(t,NORTH))
        b=np.cross(n,t)
        return V([x,y,z]),t,n,b
    along=int(count*max(5,10*detail)+1)
    across=1+int(max(22,46*detail))
    uv=coords(across,along)
    a=(uv[...,1]-.5)*3.45
    theta=uv[...,0]*TAU
    groove=a*count/3.45+.5
    if eroded:groove+=.11*np.sin(a*14.3+theta*2.116)+.091*wobbly(a*9.14,np.sin(theta)*2.51,1.73,2)
    v=groove%1.
    flares=.85+.135*np.cos(TAU*v)+.062*np.cos(2*TAU*v)
    # The ventral face is smooth enough for a clean, sweeping underside.
    relief=.65+.35*np.sin(theta)
    widths=thick*(1.+.159*np.sin(a*1.5)+.12*np.sin(a*2.71+2.))
    rad=widths*(.93*(1.-relief)+flares*relief)
    rad*=1.+.051*np.cos(theta*4.+np.sin(a*14.))+.044*wobbly(np.sin(theta)*2.+a*8.,np.cos(theta)*2.-a*6.,seed,3)
    x=rx*np.sin(a)+np.sin(a)*np.cos(theta)*rad
    y=offset*np.cos(2.51*a)+np.sin(theta)*rad*.906
    z=z0+rz*np.cos(a)+np.cos(a)*np.cos(theta)*rad
    p=np.stack([x,y,z],-1)
    faceuv=np.stack([uv[...,1]*rx*.372,uv[...,0]*3.],-1)
    az=.836+.159*abs(np.sin(v*pi))**.42
    g.patch(p,BONE,az[...,None],faceuv,smooth_norm=.31)
    for i in range(count):
        a=(i-(count-1)*.5)*3.45/count
        p,t,n,b=axes(a)
        if eroded:
            p,t,n,b=axes(a+rng.uniform(-.011,.011))
            p+=b*rng.uniform(-.58,.77)+n*rng.uniform(-.39,.71)
        w=thick*(1.+.159*sin(a*1.5)+.12*sin(a*2.71+2.))
        size=ry=rng.uniform(.63,1.251) if eroded else rng.uniform(.77,1.16)
        color=V([1.,.99,.972])*rng.uniform(.91,1.07)
        # Annulus with chisel-shaped margins between vertebrae.
        shoulder=p+n*w*.51+t*.28
        basis=np.column_stack([t,b,n])
        g.ellipse(shoulder,[w*.58,w*.94,w*.82],BONE,color,N=int(5+detail*3),rmat=basis,noise=.067,seed=i*.61)
        q=i*.89
        if eroded:
            skew=rng.uniform(-.337,.321)
            n,b=cos(skew)*n+sin(skew)*b,cos(skew)*b-sin(skew)*n
        # Distinct paired, curved dorsal spines.
        h=w*spires*ry*(2.43+.422*cos(a*1.32)+.33*sin(q))
        if spires>.06:
            j=shoulder+n*(w*.31)
            tooth(g,j-t*.21,j+n*h*.4-t*w*.61+b*w*.17,j+n*h*.931-t*w*(.31+.44*sin(q))+b*w*.36,w*.62,
                sides=int(7+detail*10),rings=int(6+detail*8),seed=q,c0=color,oval=.75)
            if (detail>.47 or i%2==0) and (not eroded or rng.random()>.27):
                j=shoulder+n*w*.15-b*w*.29
                tooth(g,j,j+n*h*.32-b*w*.39+t*w*.07,j+n*h*.631-b*w*.57+t*w*.52,w*.472,sides=int(7+detail*5),rings=10,seed=-q,c0=color,oval=.72)
        for sign in [-1,1]:
            # Lateral costal processes wrap around the saddles.
            j=p+n*w*.34+b*w*.46*sign
            end=p+n*w*(1.18+.44*rng.random())+b*w*reach*(1.19+.18*rng.random())*sign+t*w*(.72+.241*cos(q))
            if eroded:
                end+=n*w*rng.uniform(-.57,.349)+t*w*rng.uniform(-.33,.528)
            tooth(g,j,j+b*w*.58*sign+t*w*.12+n*w*.21,end,w*.61,
                sides=int(8+detail*5),rings=10,seed=q*sign,c0=color,oval=.52)
            if detail>.61 and (not eroded or rng.random()<.613):
                j=p-n*w*.068+b*w*.67*sign
                tooth(g,j,j+b*w*.54*sign, j+b*w*.524*sign+n*w*.63-t*w*.67,w*.397,sides=8,rings=8,seed=q,c0=color,oval=.68)
        if detail>.56:
            # Raised side flanges that merge into the underside of the next unit.
            for sign in [-1.,1.]:
                if eroded:
                    for k in range(rng.integers(2,6)):
                        a0=p+n*w*rng.uniform(-.379,.17)+b*w*sign*rng.uniform(.599,.863)
                        h=rng.uniform(.3,.892)
                        t0=t*rng.uniform(.461,.879)
                        pts=[]
                        for s in np.linspace(.0,1.,13):
                            pts.append(a0+(n*(s*h-.17*sin(s*2.87))+b*sign*(s*.147+.119*sin(pi*s))+t0*(s-.18))*w)
                        g.tube(pts,w*np.linspace(rng.uniform(.098,.243),.026,13),BONE,color*rng.uniform(.836,1.074),9,rough=.113,up=NORTH)
                else:
                    pts=[]
                    for f in np.linspace(.03,1.,8):
                        pts.append(p+n*w*(.013-.58*sin(f*pi))+b*w*sign*(.91-.28*sin(f*pi))+t*(1.-f)*w*.68)
                    g.tube(pts,w*np.linspace(.18,.068,8),BONE,color,7,rough=.079,up=NORTH)
def ribrow(g,spinelen=254.,num=20,seed=811):
    rng=np.random.default_rng(seed)
    def keel(t):
        return np.array([3.*np.sin(t*6.28)*np.sin(t*pi)+1.18*np.sin(13.*t),spinelen*t,3.12+4.01*np.sin(t*pi)**2+4.4*t])
    path=keel(np.linspace(0,1,num*12+1)).T
    g.tube(path,2.95+2.*np.sin(np.linspace(0,pi,len(path))),BONE,.929,26,uvlen=19.,up=UP,rough=.074)
    for i in range(num):
        t=(i+.5)/num
        p=keel(t);w=3.34+2.06*sin(t*pi)
        g.ellipse(p,[w*1.17,spinelen/num*.546,w*1.09],BONE,.926,N=9,noise=.083,seed=i*1.64)
        tooth(g,p+UP*w*.26,p+UP*w*1.73+NORTH*w,p+UP*(2.13*w+rng.uniform(.4,3.))+NORTH*w*1.239,w*.79,sides=15,c0=.984,seed=i)
        for sign in [-1,1]:
            length=31.+18.*sin(t*pi)+rng.uniform(-2.,3.)
            height=10.+10.3*sin(t*pi)+rng.uniform(-2.4,1.7)
            if sign==1 and i>=5 and i<=15:height*=.68
            if sign<0:height*=.56+.14*cos(i*.83)
            if sign<0:length*=.973+.052*sin(.931*i)
            radius=w*.63
            sweep=rng.uniform(-7.8,-4.6)
            f=np.linspace(0.,1.,41)
            a=f*1.77
            x=np.sin(a)*length*sign+p[0]+.22*np.sin(6.*a+.728*i)*np.sin(f*pi)
            y=p[1]+sweep*f**1.25+.83*np.sin(f*6)
            z=(p[2]+height*np.sin(f*pi*.913))*(1.-f**2.66)-f**6*3.54
            z+=1.3*np.sin(f*pi*1.77)+.21*np.sin(f*12.21+.711*i)*np.sin(f*pi)
            base=np.stack([x,y,z],1)
            r=radius*np.interp(f,[0,.11,.21,.43,.75,.91,1.],[1.49,1.25,.986,.856,.635,.416,.28])
            r*=1.+.046*np.sin(13.9*f+.487*i)+.033*np.cos(31.1*f+.211*i)
            r*=1.+.073*np.sin(7.1*f+i)*np.sin(f*pi)
            mineral=V([1.0,.989,.961])*rng.uniform(.891,1.048)
            col=(.936+.082*np.cos(f*11.262+i+.361)+.038*np.sin(f*37.+i*.171))[:,None,None]*mineral
            g.tube(base,r,BONE,col,28,6.,up=NORTH,squash=1.147,twist=.66*sign,rough=.105,phase=rng.random())
            # Trabecular ledges and an elongated costal groove following the curve.
            span=base[3:35]
            rad=r[3:35]
            root=span+NORTH*rad[:,None]*.964
            g.tube(root,rad*np.linspace(.291,.043,len(root)),BONE,mineral*.982,9,4.,up=NORTH,rough=.136,phase=i)
            root=span-NORTH*rad[:,None]*.938
            g.tube(root,rad*np.linspace(.234,.027,len(root)),BONE,mineral*.932,9,4.,up=NORTH,rough=.089,phase=i*.571)
            root=base[4]+NORTH*.56*w
            tooth(g,root-UP*.371*w,root+UP*.63*w-EAST*sign*.521*w,root+UP*w*.763-EAST*sign*.698*w-NORTH*.141*w,w*.461,sides=14,rings=12,c0=.934,oval=.67,seed=.639*i)
            if sign<0 and i in (2,4,8,13,17):
                a0=base[25]+UP*.127*radius
                tooth(g,a0,a0+V([-1.,.73,1.64])*radius,a0+V([-2.74,1.03,2.17])*radius,radius*.766,seed=i*.54,organ=.101)
            u=p+EAST*sign*w*.561
            tooth(g,u,u+EAST*sign*w*1.073+UP*w*.48,u+EAST*sign*w*1.363+UP*w*1.021+NORTH*.57*w,w*.531,sides=11,rings=11,seed=i,c0=1.)
