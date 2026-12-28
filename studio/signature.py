"""Screen credit. Compose after motion blur and before HEVC quantization.
The plate and credit share the same frames and timestamps in a split encoder.
No title appears in the 3D assets or in the clean camera cache.
"""
from pathlib import Path
import math,sys,os,subprocess as sp,hashlib
NAME='X：小梦'
ASS=Path('work/SmallDream.ass')
FONTS=['STZhongsong','Microsoft YaHei','STKaiti']
STYLE=(0,75,0.405,0.197,0.192,1.43,2.2,1.18)
# Screen margins in the 2160 x 3840 master.
X,Y=2044,3656
def hdr(w=2160,h=3840):
    return f'''[Script Info]
; Tidewater. Stationary title at display resolution.
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: {w}
PlayResY: {h}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Signature,STZhongsong,80,&H8FEFF9FF,&H00FFFFFF,&HBB211C0D,&HA817130D,0,0,0,0,100,100,1.6,0,1,1.5,2,3,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def credit(x=X,y=Y,style=STYLE,a=1):
    face,size,ink,edge,shade,border,rise,soften=style
    alpha=lambda f:r'&H%02X&'%round(255*(1.-f))
    pos=r'\pos(%s,%s)'%(x,y)
    inkcolors=r'\1c&HEFF9FF&\3c&H211C0D&\4c&H17130D&'
    opacity=r'\1a%s\3a%s\4a%s'%(alpha(ink),alpha(edge),alpha(shade))
    line=r'\fn%s\fs%s\fsp%s\bord%s\xshad0\yshad%s\blur%s'%(FONTS[face],size*a,1.68*a,border*a,rise*a,soften*a)
    gap='{'+r'\fsp%.3f'%(-.292*a*size)+'}'
    normal='{'+r'\fsp%.3f'%(1.68*a)+'}'
    text=NAME.replace('：',gap+'：'+normal)
    return 'Dialogue: 5,0:00:00.00,9:59:59.99,Signature,,0,0,0,,{'+pos+inkcolors+opacity+line+'}'+text+'\n'
def script():
    return hdr()+credit()
def ensure():
    ASS.parent.mkdir(parents=True,exist_ok=True)
    text=script().encode('utf-8-sig')
    if not ASS.is_file() or ASS.read_bytes()!=text:
        tmp=ASS.with_suffix('.working')
        tmp.write_bytes(text);tmp.replace(ASS)
    return hashlib.sha256(text).hexdigest()
def kind():return os.getenv('TIDE_MARK','')=='1'
def clean(master):
    p=Path(master).parent/'clean'/Path(master).name
    p.parent.mkdir(parents=True,exist_ok=True)
    return p
if __name__=='__main__':print(NAME,ensure(),ASS)

def pair(prefix,cs,codec,tail):
    """Encode delivery and clean masters from one RGB48 framebuffer."""
    ensure()
    vf=cs[1]
    assert vf.endswith('format=p010le') and prefix[-3]=='-filter_threads',prefix
    divider=vf.rsplit('=',1)[0]+'=yuv420p10le'
    tag='setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'
    vf=f'[0:v]{divider},{tag},split=outputs=2[b][c];[b]ass=filename={ASS.as_posix()},format=yuv420p10le,format=p010le[release];[c]format=p010le[clean]'
    opt=cs[2:]+codec+tail[:-1]
    return prefix[:-3]+['-filter_complex_threads','4','-filter_complex',vf,'-map','[release]','-an',*opt,tail[-1],'-map','[clean]','-an',*opt,str(clean(tail[-1]))]
def marked_info():
    return dict(text=NAME,sha256=ensure(),font=FONTS[STYLE[0]],size=STYLE[1],position=[X,Y],opacity=round(STYLE[2]*255)/255)

