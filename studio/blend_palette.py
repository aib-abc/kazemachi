"""Self-contained Blender palette. Foliage carries real alpha, architecture keeps
the original repeat coordinates, and each sky uses two complementary panoramas."""
import bpy,os,math,numpy as np
from pathlib import Path
from functools import lru_cache
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
LABELS=['彩绘','石灰粉墙','石砌墙','赤陶瓦','白崖','象牙骨','雪松木','滨海立面 I','滨海立面 II','熟铁','黄铜','三角梅','紫花藤','橄榄','柏树','山地灌丛','晾布','亚麻帆','玄武岩','蓝玻璃','麻绳','灯芯','翼膜','海鸥','碎浪','鳞甲','花瓣','风化粉墙','碎石','板岩','湿岩','腹甲','龙角','旅人','飞沫','雾珠']
# Atlas, column, row, sRGB wash, percentage over the vertex pigment
TEXT={
1:('town',0,1,(1.019,1.052,1.1),1.),
27:('town',0,1,(1.019,1.052,1.1),1.),
2:('surfaces',1,0,(1.014,1.055,1.097),1.),
3:('surfaces',0,0,(1.353,1.291,1.254),1.),
4:('strata',0,0,(1.092,1.081,1.111),.923),
5:('strata',1,1,(1.064,1.037,1.036),.96),
6:('town',1,1,(1.173,1.183,1.247),1.),
7:('town',0,0,(1.061,1.069,1.114),1.),
8:('town',1,0,(1.061,1.069,1.114),1.),
15:('strata',0,1,(1.04,1.019,1.21),.99),
18:('strata',1,0,(1.33,1.287,1.301),.888),
22:('aurea',1,0,(1.12,1.52,1.8),.655),
25:('aurea',0,0,(1.66,2.1,2.83),.364),
28:('strata',0,0,(.67,.783,.836),.954),
30:('strata',1,0,(1.13,1.106,1.03),.916),
31:('aurea',0,1,(1.18,1.41,1.72),.673),
32:('aurea',1,1,(1.27,1.36,1.67),.694)}
for j in range(11,15):TEXT[j]=('leaves',0,0,(1.,.996,.975) if j!=13 else (.87,.952,.874),1.)
def lin(c):
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
@lru_cache(None)
def bitmap(k):
    im=bpy.data.images.load(str(ROOT/'tex'/(k+'.png')),check_existing=True)
    im.name='涂层 · '+k
    im.pack()
    return im
class Tree:
    def __init__(self,tree):
        self.t=tree
    def node(self,kind,label,x,y,w=162):
        u=self.t.nodes.new(kind)
        u.location=(x,y);u.width=w
        if label:u.label=label
        return u
    def feed(self,x,out):
        if isinstance(x,bpy.types.NodeSocket):self.t.links.new(x,out)
        else:out.default_value=x
    def smath(self,op,x,y,a,b=None,name=''):
        m=self.node('ShaderNodeMath',name,x,y)
        m.operation=op
        self.feed(a,m.inputs[0])
        if b is not None:self.feed(b,m.inputs[1])
        return m.outputs[0]
    def vec(self,op,x,y,a,b=None,name=''):
        n=self.node('ShaderNodeVectorMath',name,x,y)
        n.operation=op
        self.feed(a,n.inputs[0])
        if b is not None:self.feed(b,n.inputs[1])
        return n.outputs[1 if op in ('DOT_PRODUCT','DISTANCE','LENGTH') else 0]
    def mix(self,a,b,w,x,y,blend='MIX',name=''):
        m=self.node('ShaderNodeMixRGB',name,x,y)
        m.blend_type=blend
        for j,v in enumerate([w,a,b]):self.feed(v,m.inputs[j])
        return m.outputs[0]
    def tex(self,k,uv,x,y):
        n=self.node('ShaderNodeTexImage',k,x,y,228)
        n.image=bitmap(k);n.interpolation='Linear';n.extension='EXTEND'
        self.feed(uv,n.inputs['Vector'])
        self.t.nodes.active=n
        return n
    def mist(self,bsdf,x,y,sea=False):
        t=self.node('ShaderNodeCameraData','空气透视 · 米',x,y-468)
        k=self.smath('MULTIPLY',x+205,y-437,t.outputs['View Distance'],-.00048 if sea else -.000484)
        m=self.smath('EXPONENT',x+424,y-437,k)
        b=self.node('ShaderNodeEmission','远岬 · 雾蓝',x+415,y-186)
        b.inputs[0].default_value=(*lin((.539,.703,.861)),1.)
        f=self.node('ShaderNodeMixShader','海上薄雾',x+664,y)
        self.feed(m,f.inputs[0]);self.feed(b.outputs[0],f.inputs[1]);self.feed(bsdf,f.inputs[2])
        o=self.node('ShaderNodeOutputMaterial','',x+912,y)
        self.feed(f.outputs[0],o.inputs['Surface'])
def material(label):
    m=bpy.data.materials.new(label);m.use_nodes=True
    m.node_tree.nodes.clear()
    if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m,Tree(m.node_tree)
@lru_cache(None)
def pigment(j):
    m,g=material('%02d   %s'%(j,LABELS[j]))
    p=g.node('ShaderNodeBsdfPrincipled','日光材质',380,220,224)
    p.inputs['Roughness'].default_value={9:.419,10:.31,19:.183,22:.42,25:.446,30:.361,31:.51,32:.49}.get(j,.775)
    p.inputs['Metallic'].default_value={9:.24,10:.712,19:.417,22:.13,25:.324,30:.114,31:.32,32:.179}.get(j,0.)
    p.inputs['Specular IOR Level'].default_value=.363 if j not in (10,19,30) else .52
    v=g.node('ShaderNodeVertexColor','顶点颜料',-620,492)
    v.layer_name='Pigment'
    base=v.outputs['Color']
    if j in TEXT:
        k,u,w,tint,wet=TEXT[j]
        uv=g.node('ShaderNodeUVMap','画布坐标',-1510,121)
        uv.uv_map='Canvas'
        foliage=11<=j<=14
        if foliage:
            a=uv.outputs[0];scale=(1.,-1.,0.);shift=(0.,1.,0.)
        else:
            a=g.vec('FRACTION',-1317,120,uv.outputs[0])
            scale=(.486,-.486,0.)
            shift=(u*.5+.007,.993-.5*w,.0)
        a=g.vec('MULTIPLY',-1112,120,a,scale)
        a=g.vec('ADD',-908,120,a,shift)
        tex=g.tex(k,a,-691,135)
        src=g.vec('MULTIPLY',-402,63,tex.outputs[0],lin(tint),'釉色')
        base=g.mix(base,src,wet,-133,320,'MULTIPLY','石灰与颜料')
        if foliage:
            alpha=g.smath('GREATER_THAN',-353,-179,tex.outputs['Alpha'],.451,'叶缘')
            g.feed(alpha,p.inputs['Alpha'])
        else:
            b=g.node('ShaderNodeBump','画笔肌理',34,-133)
            b.inputs['Strength'].default_value=.247 if j in (4,5,18,25,30) else .18
            b.inputs['Distance'].default_value=.087 if j in (4,5,15,18,28,30) else .026
            g.feed(tex.outputs[0],b.inputs['Height']);g.feed(b.outputs[0],p.inputs['Normal'])
    g.feed(base,p.inputs['Base Color'])
    if j in (11,12,13,14,16,17,19,21,22,26):
        g.feed(base,p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value=.106 if j!=21 else 1.43
    g.mist(p.outputs[0],650,217)
    if j in (11,12):m.diffuse_color=(.56,.102,.38,1.)
    if j in (13,14,15):m.diffuse_color=(.05,.19,.074,1.)
    return m
def panorama(sc,cfg):
    m,g=material('天幕 · 双半球拼接')
    m.diffuse_color=(.126,.339,.705,1.)
    u=g.node('ShaderNodeUVMap','向海半球',-903,302);u.uv_map='Open'
    v=g.node('ShaderNodeUVMap','向陆半球',-903,42);v.uv_map='Inland'
    left=g.tex(cfg.get('studySky',['','vault','nimbus','spire','nimbus','spire'][sc]),u.outputs[0],-653,492)
    right=g.tex(['','nimbus','spire','nimbus','vault','vault'][sc],v.outputs[0],-653,125)
    shade=g.node('ShaderNodeAttribute','地平线和穹顶羽化',-658,-288)
    shade.attribute_name='Feather'
    mask=g.node('ShaderNodeSeparateXYZ','交界',-434,-268);g.feed(shade.outputs['Vector'],mask.inputs[0])
    merged=g.mix(left.outputs[0],right.outputs[0],mask.outputs[0],-212,249)
    color=g.mix(merged,(*lin((.174,.367,.654)),1.),mask.outputs[1],27,249)
    color=g.mix(color,(*lin((.738,.827,.916)),1.),mask.outputs[2],261,249)
    s=g.node('ShaderNodeEmission','卷积云',478,253)
    g.feed(color,s.inputs[0]);s.inputs[1].default_value=1.09
    out=g.node('ShaderNodeOutputMaterial','',719,254)
    g.feed(s.outputs[0],out.inputs[0])
    return m
def bluewater():
    m,g=material('爱琴蓝 · 五列涌浪')
    m.diffuse_color=(.018,.279,.354,1.)
    xyz=g.node('ShaderNodeNewGeometry','水面坐标',-923,254)
    p=xyz.outputs['Position']
    tex=g.node('ShaderNodeTexNoise','细浪',-681,348)
    tex.inputs['Scale'].default_value=3.843;tex.inputs['Detail'].default_value=4.1
    tex.inputs['Roughness'].default_value=.64;tex.inputs['Distortion'].default_value=.38
    g.feed(p,tex.inputs[0])
    matter=g.node('ShaderNodeTexNoise','暗礁',-681,-208)
    matter.inputs['Scale'].default_value=.054;matter.inputs['Detail'].default_value=5.1;matter.inputs['Distortion'].default_value=.273
    g.feed(p,matter.inputs[0])
    b=g.node('ShaderNodeBump','粼光',-382,310)
    b.inputs['Strength'].default_value=.463;b.inputs['Distance'].default_value=.086
    g.feed(tex.outputs[0],b.inputs['Height'])
    c=g.node('ShaderNodeValToRGB','浅滩',-369,-146,294)
    a=c.color_ramp;a.elements[0].position=.244;a.elements[0].color=(.003,.035,.096,1.)
    a.elements[1].position=.732;a.elements[1].color=(.097,.678,.64,1.)
    a.elements.new(.471).color=(.009,.198,.26,1.)
    a.elements.new(.593).color=(.025,.392,.416,1.)
    g.feed(matter.outputs[0],c.inputs['Fac'])
    far=g.node('ShaderNodeCameraData','距离',-351,-436)
    f=g.node('ShaderNodeMapRange','浅海至外洋',-76,-435)
    g.feed(far.outputs['View Distance'],f.inputs[0])
    f.inputs[1].default_value=44.;f.inputs[2].default_value=243.
    color=g.mix(c.outputs[0],(.012,.093,.216,1.),f.outputs[0],161,18)
    bsdf=g.node('ShaderNodeBsdfPrincipled','澄海',440,294,232)
    g.feed(color,bsdf.inputs[0])
    bsdf.inputs['Roughness'].default_value=.137;bsdf.inputs['IOR'].default_value=1.333
    bsdf.inputs['Coat Weight'].default_value=.184
    bsdf.inputs['Metallic'].default_value=.173
    g.feed(b.outputs[0],bsdf.inputs['Normal'])
    g.mist(bsdf.outputs[0],710,304,True)
    return m
