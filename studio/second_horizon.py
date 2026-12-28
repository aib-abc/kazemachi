"""The low northern ridge above the second painted bay, and individual
spinous apophyses with broken and rounded tops. Source ground, tree roots,
buildings and seabird perches retain their terrain coordinates.
"""
from surface import *
from scipy.interpolate import PchipInterpolator

def archipelago():
    from hinterland import islands
    shapes=[]
    class Collect:
        sc=2
        def save(self,data,category,**kw):
            shapes.append((data,category))
    def limit(o,h,far):
        # Preserve the maritime skyline of the painting. Rebuild the stacks
        # and place the trees on the changed slope rather than scaling foliage.
        if abs(o[0])<200. and o[1]>795.:
            return 67.2 if far else 55.6
        return h
    islands(Collect(),255,((-82,5),(42,74),(119,145),(172,228)),1063.,profile=limit)
    assert len(shapes)==5
    yield from shapes

def apophyses():
    from bone_arch import lamina
    g=Shape('浅脊 · 断裂棘突与关节脊')
    rng=np.random.default_rng(48207)
    r=rng.uniform
    line=PchipInterpolator([-37,0,52,105,169,208,228,248,265],[-1.2,-8.3,-15.4,-18.7,-16.3,-13.5,-9.6,11.1,45.4])
    def centre(y):
        i=y/254.
        return V([float(line(y))+.93*sin(y*.073),y,1.27+1.41*sin(i*2.96)+.76*i])
    for j,y in enumerate(np.linspace(-28.,236.12,24)):
        p=centre(y)
        fore=unit(centre(y+.277)-centre(y-.277))
        side=unit(np.cross(fore,UP))
        s=3.21+.75*sin((y+18.)*.012)
        tone=V([.996,.977,.94])*r(.921,1.047)
        seed=j*.537+.71
        root=p-fore*s*r(-.21,.26)+side*s*r(-.16,.1)+UP*.654*s
        # The leading buttress is broad. Abrasion rounds the edge facing
        # the old channel; the lower fins descend into the rib junction.
        rise=s*r(1.84,2.77)*(1.-.371*smooth(160.,241.,y))
        if j%7 in (1,5):rise*=.721
        top=root+UP*rise+fore*s*r(.061,.881)+side*s*r(-.186,.262)
        arch=root+fore*s*r(-.47,.02)+UP*rise*.676
        lamina(g,root,arch,top,side,s*r(.91,1.241),s*r(.568,.873),tone,seed,rings=25,div=27,blunt=.188)
        for sign in [-1,1]:
            shelf=p+UP*.517*s+side*s*r(.397,.817)*sign+fore*s*r(-.217,.121)
            top0=root+side*s*r(.287,.641)*sign+fore*s*r(-.676,.442)+UP*rise*r(.429,.79)
            mid=shelf+UP*s*r(.685,1.267)+side*s*r(.16,.38)*sign-fore*.19*s
            lamina(g,shelf,mid,top0,side,s*r(.63,.889),s*r(.28,.497),tone*r(.921,1.06),seed+1.74*sign,rings=20,div=21)
            # Horizontal flared process over the base of each rib.
            x0=root+UP*.348*s+side*.247*s*sign+fore*s*r(-.24,.681)
            x1=x0+side*s*.934*sign+UP*s*r(.371,.61)+fore*s*.213
            x2=x0+side*s*r(.878,1.439)*sign+UP*s*r(.041,.767)+fore*s*r(.174,.813)
            lamina(g,x0,x1,x2,UP,s*.523,s*.217,tone*.99,seed+sign*.293,rings=17,div=18)
            for k in range(4):
                a0=r(.366,.71)
                x3=root+side*sign*s*r(.461,.72)+fore*s*r(-.74,.07)
                x4=root+side*sign*s*r(.512,.814)+fore*s*r(-.27,.18)+UP*rise*.282
                x5=root+side*sign*s*r(.19,.571)+fore*s*r(-.292,.441)+UP*rise*a0
                lamina(g,x3,x4,x5,fore,s*r(.053,.132),s*r(.076,.219),tone*r(.872,.971),seed+sign*.43+k,rings=13,div=9)
    return g
def more():
    yield from archipelago()
    yield apophyses(),'bone'
