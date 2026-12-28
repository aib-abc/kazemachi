"""Limb articulation, digital pads, falciform unguals, and ventral armour."""
from surface import *
def fore_and_hind(m,spin,side,phase,power,roll):
    k=side
    hide=rgb('93432c')
    accent=rgb('ce8151')
    plate=rgb('bd7041')
    nail=rgb('e9b980')
    # Lift the hocks on the power stroke, lagging behind the pelvis.
    tuck=power*(.091*cos(phase+.53*k)+.024*sin(phase*2.2))+.052*roll*k
    hip=spin(-1.14,.03,.16*k)
    knee=spin(-.614,-.48+.62*tuck,.498*k)
    shank=spin(-1.16,-.668+tuck,.498*k)
    hock=spin(-1.567,-.588+1.43*tuck,.572*k)
    foot=spin(-1.922,-.738+1.61*tuck,.619*k)
    upper=np.array([hip,hip+V([.12,-.11,.175*k]),(hip+knee)*.5+V([.109,-.074,.086*k]),knee+V([.007,.074,-.012*k]),knee])
    m.tube(upper,[.197,.287,.239,.171,.117],hide,15,1,squash=.94,belly=plate,tilt=(1,0,0))
    m.ball(knee,[.145,.143,.121],accent,8,1)
    m.tube([knee,blend(knee,shank,.29),blend(knee,shank,.69),shank,blend(shank,hock,.74),hock],
        [.112,.168,.143,.113,.078,.093],plate,15,1,squash=1.12,belly=accent)
    m.ball(hock,[.106,.108,.091],hide,7,1)
    m.tube([hock,hock+V([-.147,.088,.045*k]),hock+V([-.266,.149,.082*k])],[.075,.047,.002],nail,9,7)
    m.tube([hock,blend(hock,foot,.34),blend(hock,foot,.814),foot],[.081,.068,.058,.084],hide,12,1,belly=accent)
    # Recurved talons with a metatarsal flexion independent of the claws.
    def toes(base,along,lateral,lift,scale,digits,angle):
        across=unit(lateral)
        for j in digits:
            ar=(.997-.084*abs(j))*(1.-.093*j)
            wide=j*.114
            forward=(along*.217*ar+across*wide)*scale
            p=base+scale*across*wide*.34
            q=p+.426*forward+.024*scale*lift
            r=p+.94*forward-.013*scale*lift
            s=r+forward*.397+lift*scale*(-.039+angle)
            m.tube([base,p+.212*forward,q,blend(q,r,.66),r,s],V([.064,.058,.047,.029,.039,.024])*scale,plate,9,1,belly=nail,tilt=lateral)
            m.ball(q,V([.047,.044,.04])*scale,accent,5,6)
            m.ball(r,V([.042,.039,.041])*scale,plate,5,6)
            m.tube([s-.018*scale*along,s+.038*scale*along-.024*scale*lift,
                    s+.078*scale*along-.063*scale*lift,s+.071*scale*along-.121*scale*lift,
                    s+.03*scale*along-.169*scale*lift],V([.031,.033,.024,.015,.001])*scale,nail,10,7,tilt=lateral)
    toes(foot,unit([-.96,-.28,0]),UP,V([-.28,.96,0]),1.,[-1,0,1],.02*sin(phase))
    # Folded forelimbs. The wrist turns towards the keel as the shoulders drop.
    shoulder=spin(.94,.03,.278*k)
    elbow=spin(.176,-.372+tuck*.33,.524*k)
    hand=spin(.524,-.641+tuck*.671,.369*k)
    m.tube([shoulder,blend(shoulder,elbow,.272)+V([0,0,.041*k]),blend(shoulder,elbow,.589),elbow],[.159,.189,.158,.115],hide,14,1,belly=plate)
    m.tube([elbow,blend(elbow,hand,.19),blend(elbow,hand,.67),hand],[.104,.108,.067,.058],plate,11,1,belly=accent)
    a=elbow+V([-.21,.014,.047*k])
    m.tube([elbow,blend(elbow,a,.64),a],[.082,.046,.002],accent,8,7,tilt=(0,0,1))
    m.ball(hand,[.074,.076,.097],plate,7,1)
    toes(hand,unit([.68,-.734,0]),UP,unit([.734,.68,0]),.751,[-1,0,1],.031)
    # Shingled scutes on the upper thigh and leading edge of the wing root.
    for start,end,vec in [(hip,knee,V([0.,-.051,.194*k])),(shoulder,elbow,V([0.,.014,.141*k]))]:
        for j in range(5):
            a=blend(start,end,.106+.156*j)+vec*(.876+.35*sin(pi*j*.22))
            m.tube([a+V([.064,.112,0]),a,a+V([-.139,-.047,.073*k])],[.063,.088,.002],accent*(.912+.052*j),8,1,.476,tilt=(0,0,1))
def carapace(m,spine,radius):
    # Continuous keel beneath a set of articulated, overlapping abdominal shields.
    a=np.linspace(-1.031,1.031,15)
    x=np.linspace(-2.91,2.941,32)
    for j,r in enumerate(x):
        along=np.linspace(-.145,.102,5)
        dr=along[:,None]+r-.066*np.cos(a)[None,:]
        h=radius(dr)
        base=spine(dr)
        keel=.014+.013*np.cos(a)[None,:]+.011*np.cos(along*16.)[:,None]
        offsets=np.stack([dr*0.,-(h*1.111+keel)*np.cos(a),h*np.sin(a)*1.013],2)
        rgb0=rgb('e8a963')*(.876+.083*sin(j*1.78))
        colour=np.array([.581,1.112,1.014,.923,.831])[:,None,None]*rgb0
        st=np.stack([np.broadcast_to((a/pi+.5)*.441,dr.shape),-dr*.479],-1)
        m.surface(base+offsets,colour,6,coord=np.concatenate([st,dr[:,:,None]],2))
    for sign in (-1.,1.):
        b=np.linspace(-6.41,-4.558,34)[:,None]
        s=np.linspace(0.,1.,6)[None,:]
        x=b+np.zeros_like(s)
        span=.026+.141*np.sin((x+6.41)/1.852*pi)**2
        h=radius(x)
        strip=spine(x)+np.stack([-.26*s*span,(.22+.29*s)*span,sign*(s*span+h*.91)],2)
        m.surface(strip,rgb('c07843')*(1.-.42*s[:,:,None]),1)
        m.tube(strip[:,-1],.011,rgb('f1b463'),6,7)
