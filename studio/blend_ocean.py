"""Native, driver-free Cycles water. The 16-bit contour is taken directly
from the shoreline rasterizer used by the camera renderer, in world metres."""
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector, Quaternion
from blend_palette import material

def ocean(sid,coast,source,key):
    m,g=material('海峡 · 潮线、焦散与白沫')
    m.diffuse_color=(.014,.286,.39,1.)
    def rng(label,x,y,a,lo,hi,l=0.,h=1.):
        n=g.node('ShaderNodeMapRange',label,x,y)
        n.clamp=True
        n.interpolation_type='SMOOTHSTEP'
        g.feed(a,n.inputs[0])
        for j,float0 in enumerate([lo,hi,l,h],1):n.inputs[j].default_value=float0
        return n.outputs[0]
    def grain(label,x,y,p,k,detail,rough,dist,anim=None):
        n=g.node('ShaderNodeTexNoise',label,x,y,175)
        if anim is not None:
            n.noise_dimensions='4D';g.feed(anim,n.inputs['W'])
        for slot,val in zip(['Scale','Detail','Roughness','Distortion'],[k,detail,rough,dist]):n.inputs[slot].default_value=val
        g.feed(p,n.inputs['Vector'])
        return n.outputs[0]
    def times(x,y,a,b,label=''):return g.smath('MULTIPLY',x,y,a,b,label)
    def plus(x,y,a,b,label=''):return g.smath('ADD',x,y,a,b,label)
    # Real coast field. Transparent sampling outside the tile would create a ring of surf.
    p=g.node('ShaderNodeNewGeometry','涌浪上的世界坐标',-2390,404).outputs['Position']
    camera=g.node('ShaderNodeCameraData','观察距离',-2370,-438).outputs['View Distance']
    xy=g.vec('MULTIPLY',-2090,-108,p,(1./coast[2],1./coast[2],.0),'海域比例')
    xy=g.vec('ADD',-1845,-108,xy,(.5-coast[0]/coast[2],.5-coast[1]/coast[2],0.),'米 → 潮线坐标')
    image=bpy.data.images.load(str(source/'tideline.png'),check_existing=True)
    image.name='潮线 · 岩面距离 · 64 m'
    image.colorspace_settings.name='Non-Color'
    image.pack()
    mask=g.node('ShaderNodeTexImage','岩面与海水交线　3072²',-1586,-108,231)
    mask.image=image;mask.extension='EXTEND';mask.interpolation='Linear'
    g.feed(xy,mask.inputs['Vector'])
    dist=times(-1309,-108,mask.outputs[0],64.,'距岸 · 米')
    shallows=rng('浅水带',-1049,-79,dist,.4,38.,1.,0.)
    offshore=rng('远海',-1360,-681,camera,218.,893.,.0,1.)
    sheet=rng('向海面消退',-1129,-717,camera,60.,235.,1.,0.)
    wave=g.node('ShaderNodeValue','秒　×　0.37',-2310,903)
    wave.name='SeaClock'
    key(g.t,'nodes["SeaClock"].outputs[0].default_value',0,[1.,3601.],[0.,22.2],'起伏')
    t=wave.outputs[0]
    # The fine capillary field rotates away from the direction of the passing swells.
    uv=g.vec('MULTIPLY',-2020,1045,p,(.966,2.12,1.),'掠过水面')
    fine=grain('细波　·　短波列',-1748,1320,uv,2.17,3.7,.642,.29,t)
    ribbon=grain('长波　·　小涌浪',-1748,852,p,.695,3.9,.697,.19,t)
    a0=times(-1519,1228,fine,.666)
    a1=times(-1519,977,ribbon,.334)
    peak=plus(-1243,1150,a0,a1,'交叉波')
    b=g.node('ShaderNodeBump','起伏的水面法线',-897,1140)
    b.inputs['Strength'].default_value=.64;b.inputs['Distance'].default_value=.133
    g.feed(peak,b.inputs['Height'])
    # Variegated shallow water with bright, narrow refraction lines.
    rock=grain('暗礁带',-1980,528,p,.047,5.16,.714,.334)
    prism=grain('水下光路',-1740,430,p,1.41,2.31,.451,.711,t)
    ca=g.smath('SUBTRACT',-1490,488,prism,.501)
    ca=g.smath('ABSOLUTE',-1268,486,ca)
    ca=rng('海底折光',-1030,489,ca,.004,.026,.74,0.)
    lines=times(-810,484,ca,sheet)
    lines=times(-578,507,lines,shallows,'浅滩光网')
    floorclr=g.node('ShaderNodeValToRGB','海盆深浅',-792,-205,257)
    a=floorclr.color_ramp
    a.elements[0].position=.174;a.elements[0].color=(.004,.061,.127,1.)
    a.elements[1].position=.79;a.elements[1].color=(.047,.41,.472,1.)
    a.elements.new(.473).color=(.006,.146,.244,1.)
    a.interpolation='EASE'
    g.feed(rock,floorclr.inputs[0])
    bg=g.mix(floorclr.outputs[0],(.035,.61,.624,1.),times(-752,133,shallows,.766),-464,127,'MIX','水下的白垩')
    bg=g.mix(bg,(.173,.411,.318,1.),lines,-166,131,'ADD','波光')
    bg=g.mix(bg,(.009,.097,.234,1.),offshore,79,138,'MIX','外海蓝')
    # The distance mask stays on the coast while phase and whitecaps continue to move.
    front=times(-815,-974,ribbon,3.27)
    front=plus(-597,-984,front,-.845)
    breaker=g.smath('SUBTRACT',-399,-914,dist,front,'涌前')
    lace=rng('浪沿',-167,-895,breaker,-.5,1.8,.95,0.)
    spots=rng('碎泡',-395,-1239,fine,.364,.669,.028,1.)
    foam=times(63,-878,lace,spots,'泡沫遮罩')
    rough=rng('亮斑',-222,1074,peak,.295,.687,.167,.075)
    rough=plus(48,973,rough,times(-193,831,offshore,.114))
    rough=plus(290,982,rough,times(37,745,foam,.38))
    shade=g.mix(bg,(.812,.93,.91,1.),foam,392,158,'MIX','浪头')
    bsdf=g.node('ShaderNodeBsdfPrincipled','海面　·　水层',748,881,249)
    g.feed(shade,bsdf.inputs[0])
    g.feed(rough,bsdf.inputs['Roughness'])
    bsdf.inputs['IOR'].default_value=1.333
    bsdf.inputs['Metallic'].default_value=.084
    bsdf.inputs['Coat Weight'].default_value=.186
    bsdf.inputs['Coat Roughness'].default_value=.125
    g.feed(b.outputs[0],bsdf.inputs['Normal'])
    g.feed(b.outputs[0],bsdf.inputs['Coat Normal'])
    g.feed(shade,bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value=.031 if sid==5 else .073
    g.mist(bsdf.outputs[0],1102,883,True)
    return m

def annotation(scene,cache,book):
    """An optional viewport layer. Its path has the actual 3,601 60 Hz camera poses,
    including the outgoing endpoint, with a separate labelled frustum at each cue."""
    with np.load(cache/'camera.npz') as take:cam=take['path'];vf=take['vfov']
    name=('画 ' if scene.name.startswith('入画版') else '')+'12   航迹与镜头标记'
    folder=bpy.data.collections.new(name)
    scene.collection.children.link(folder)
    folder.hide_render=True
    folder.color_tag='COLOR_03'
    def trace(label,color,weight):
        data=bpy.data.curves.new(label,'CURVE')
        data.dimensions='3D';data.resolution_u=1
        data.bevel_depth=weight;data.bevel_resolution=1
        ob=bpy.data.objects.new(label,data)
        folder.objects.link(ob)
        ob.color=color;ob.show_in_front=True;ob.hide_render=True
        mat=bpy.data.materials.new(label+' · 导航色')
        mat.diffuse_color=color
        data.materials.append(mat)
        return ob,data
    def spline(curve,points,loop=False):
        s=curve.splines.new('POLY')
        s.points.add(len(points)-1)
        v=np.ones((len(points),4),'f4')
        v[:,:3]=np.array(points,dtype='f4')
        s.points.foreach_set('co',v.ravel())
        s.use_cyclic_u=loop
    path,c=trace('航迹 · 每帧采样',(1.,.463,.037,1.),.115)
    spline(c,cam[:,1:4])
    path['间隔']='1 / 60 s'
    path['时间边界']='结束点覆盖下一秒边界，成片从 1 到 3600 帧。'
    for t,label in book['marks']:
        j=round(60*t)
        name='%05.2f  %s'%(t,label)
        icon,g=trace(name,(.131,.675,1.,1.),.028)
        icon['对应帧']=1+j
        icon['海拔 m']=float(cam[j,3])
        icon['竖向视场角']=float(vf[j])
        icon.location=cam[j,1:4]
        icon.rotation_mode='QUATERNION';icon.rotation_quaternion=Quaternion(cam[j,4:8])
        f=2.12
        b=f*np.tan(np.deg2rad(vf[j])*.5);a=b*9./16.
        p=[(-a,-b,-f),(a,-b,-f),(a,b,-f),(-a,b,-f)]
        spline(g,p,True)
        for q in p:spline(g,[(0.,0.,0.),q])
        spline(g,[(-a*.45,b,-f),(0.,b*1.24,-f),(a*.45,b,-f)])
    vl=scene.view_layers[0];vl.update()
    vl.layer_collection.children[folder.name].hide_viewport=True
