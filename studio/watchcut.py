import numpy as np, subprocess as sp, sys, glob
from pathlib import Path
def scan(fn):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','2','-i',str(fn),'-an','-vf','scale=216:384:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1']
 p=sp.Popen(cmd,stdout=sp.PIPE)
 diffs=[]; info=[]; last=None
 while True:
  data=p.stdout.read(216*384)
  if not data:break
  a=np.frombuffer(data,np.uint8).astype(np.float32)
  info.append((a.mean(),a.std()))
  if last is not None: diffs.append(np.abs(a-last).mean())
  last=a
 assert not p.wait()
 delta=np.array(diffs)
 levels=np.array(info)
 print(Path(fn).name,str(len(levels))+' frames. Y mean & SD range',levels.min(0).round(2),levels.max(0).round(2),'delta [min mean max]',np.round([delta.min(),delta.mean(),delta.max()],2),'max at',round((1+np.argmax(delta))/60,3),'dupes',np.count_nonzero(delta==0),flush=True)
 if len(levels)>90:
  np.savez('work/'+Path(fn).stem+'_levels',levels=levels,delta=delta)
  print('  max 1f changes in brightness',np.max(np.abs(np.diff(levels[:,0]))).round(1),'peak frames',[(round((i+1)/60,3),round(float(delta[i]),1)) for i in reversed(np.argsort(delta)[-6:])],flush=True)
if __name__=='__main__':
 for spec in sys.argv[1:]:
  for fn in sorted(glob.glob(spec)): scan(fn)
