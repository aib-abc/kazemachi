"""Aerial choreography in world metres. All groups use independent, banked,
forward flight. Their orbits are unaffected by the render camera."""
from surface import *
from beasts import gull
# Central time, location, course vector, head count, wing scale, active half-duration, spread.
FLOCKS={
1:[
(5.86,(21.8,-198.3,125.4),(-9.1,-7.4,-1.67),5,1.,8.,1.25),
(15.84,(-1.3,-41.2,10.3),(9.47,-1.11,.67),4,.982,4.08,1.09),
(35.56,(-3.9,200.1,51.6),(11.2,-2.36,1.46),3,.981,8.26,.927),
(53.52,(-8.3,166.8,46.2),(-10.51,-4.1,-.33),6,.941,6.4,1.36)],
2:[
(4.89,(-107.,-108.7,97.6),(11.87,-3.8,-1.3),4,.94,6.5,1.16),
(14.06,(22.1,-15.1,12.28),(-10.8,-2.17,.79),3,1.07,3.48,1.23),
(30.72,(76.5,202.5,26.7),(-8.11,5.77,1.03),6,.953,4.1,1.44),
(41.26,(54.9,347.5,38.9),(9.37,-2.11,.67),4,.981,6.31,1.11),
(55.99,(9.7,179.4,37.5),(-8.86,5.13,.73),5,.943,5.44,1.27)],
3:[
(5.17,(-13.3,-129.6,137.1),(9.93,.673,-2.242),4,.927,7.6,1.19),
(35.38,(1.6,147.9,8.7),(-10.38,-.46,-.21),3,.981,8.02,1.124),
(44.41,(26.3,181.4,20.1),(1.49,11.17,1.39),4,.89,6.23,1.16),
(56.51,(-52.2,204.6,117.3),(-9.54,-6.47,1.171),6,1.03,6.61,1.47)],
4:[
(6.43,(42.1,207.4,53.7),(11.74,.81,-1.26),5,1.,6.5,1.197),
(24.91,(-3.4,-42.,78.45),(3.61,-10.91,2.14),3,.91,6.16,1.016),
(45.23,(-8.1,119.6,12.2),(-10.1,-.873,.61),4,.941,5.83,1.47),
(54.52,(-28.5,250.4,38.1),(-3.69,9.004,.651),7,.949,9.23,1.77)],
5:[
(33.22,(-8.,297.,53.),(-8.17,8.4,1.8),7,.94,6.16,1.94)]}
@lru_cache(None)
def members(sc,index):
    tm,c,u,n,size,half,spread=FLOCKS[sc][index]
    rng=np.random.default_rng(sc*887+index*76)
    along=unit(u)
    side=unit(np.cross(along,UP))
    offsets=[]
    for i in range(n):
        col=-1 if i%2 else 1
        row=(i+1)//2
        q=row*rng.uniform(2.51,3.893)*col
        b=V(c)+spread*(side*q-along*(2.765*row+rng.uniform(-.703,.703)))+UP*rng.uniform(-1.37,1.337)
        offsets.append((b,V(u)*rng.uniform(.94,1.06),side,float(rng.uniform(0.,TAU)),size*rng.uniform(.84,1.101)))
    return offsets
def air_frame(t,tm,half,member):
    k=t-tm
    start,vel,side,seed,scale=member
    a=.559*k+seed
    h=.831*k+seed*2.
    phase=t*(13.67+.453*sin(7.*seed))+seed*3.5+sin(1.67*t+seed)
    flap=.5+.5*sin(1.75*t+2.31*seed+.65*sin(t*1.037))
    drive=.117+.883*float(smooth(.236,.947,flap))
    fade=float(smooth(.0,1.36,half-abs(k)))
    pos=start+vel*k+side*(1.289*sin(a)+.061*k*k)+UP*(.691*cos(h)+.044*k*k-.081*drive*sin(phase))
    along=unit(vel+side*(.721*cos(a)+.122*k)+UP*(-.574*sin(h)+.088*k))
    right=unit(np.cross(along,UP))
    top=np.cross(right,along)
    roll=.287*sin(a)+.134*sin(h*1.319)-.113
    ori=np.stack((along,cos(roll)*top+sin(roll)*right,cos(roll)*right-sin(roll)*top),1)
    return pos,ori,phase,drive,scale*fade
@lru_cache(256)
def wing(phase,power):
    from fliers import convert
    return convert(gull(0.,(V([0.,0.,0.]),I,phase*TAU/32.,1.,0.),power/5.))
def bird(phase,weight):
    u=(phase%TAU)*32./TAU
    w=weight*5.
    i=int(u)
    j=min(4,int(w))
    a,f=wing(i%32,j)
    b,_=wing((i+1)%32,j)
    c,_=wing(i%32,j+1)
    d,_=wing((i+1)%32,j+1)
    return blend(blend(a,b,u-i),blend(c,d,u-i),w-j),f
def formation(sc,j,t):
    tm,_,_,_,_,half,_=FLOCKS[sc][j]
    if abs(t-tm)>=half:return None
    verts=[]
    faces=[]
    for i,member in enumerate(members(sc,j)):
        p,r,ph,power,size=air_frame(t,tm,half,member)
        a,f=bird(ph,power)
        a[:,:3]=(a[:,:3]*size)@r.T+p;a[:,3:6]=a[:,3:6]@r.T
        verts.append(a);faces.append(f+len(a)*i)
    return np.vstack(verts),np.vstack(faces)
def crosses(sc,index,t):
    tm,_,_,n,_,half,_=FLOCKS[sc][index]
    return np.stack([air_frame(t,tm,half,m)[0] for m in members(sc,index)])
def airborne(parent,sc,t):
    for j in range(len(FLOCKS[sc])):
        a=formation(sc,j,t)
        if a is not None:parent.show('Gulls%02d'%j,a)
