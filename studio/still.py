"""Render selected camera frames with the final image-formation pipeline."""
from film import *
def photos(sc,ts,width=2160,n=11,angle=130.,tag='Proof'):
    ctx=make_context()
    h=round(width*16/9)
    shutter=Shutter(ctx,sc,width,h,samples=n,angle=angle)
    f=Path('check')
    for t in ts:
        st=time.perf_counter()
        shot=np.frombuffer(shutter.render(t),np.uint16).reshape(h,width,3)
        name=tag+str(sc)+'_%04d'%round(t*100.)
        print(name,'time',round(time.perf_counter()-st,3),'seconds','mean',np.mean(shot[::3,::3])/655.35,ctx.error,flush=True)
        a8=(shot//256).astype('u1')[:,:,::-1]
        cv2.imwrite(str(f/(name+'.png')),a8,[cv2.IMWRITE_PNG_COMPRESSION,1])
        cv2.imwrite(str(f/(name+'.jpg')),cv2.resize(a8,(486,864),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,97])
    ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('sc',type=int)
    p.add_argument('ts',nargs='+',type=float)
    p.add_argument('-w',default=2160,type=int)
    p.add_argument('-n',default=11,type=int)
    p.add_argument('-a',default=130.,type=float)
    p.add_argument('--tag',default='Proof')
    a=p.parse_args()
    photos(a.sc,a.ts,a.w,a.n,a.a,a.tag)
